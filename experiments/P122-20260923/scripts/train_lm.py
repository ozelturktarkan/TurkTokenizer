
from common import *
import argparse,random,math,time,collections
import torch
from lm_model import LMConfig,build_model,lm_losses

def batches_for_epoch(rows,seed,epoch,size):
 rng=random.Random(seed*10007+epoch)
 buckets=collections.defaultdict(list)
 for i,row in enumerate(rows):buckets[(len(row["x"])+15)//16].append(i)
 batches=[]
 for key in sorted(buckets):
  indices=buckets[key];rng.shuffle(indices)
  batches.extend(indices[i:i+size] for i in range(0,len(indices),size))
 rng.shuffle(batches)
 return batches

def model_hash(model):
 h=hashlib.sha256()
 for n,p in model.state_dict().items():
  h.update(n.encode());h.update(p.detach().cpu().contiguous().numpy().tobytes())
 return h.hexdigest()

def main(arm,seed):
 assert arm in ("plain","morph","surface","shuffle")
 outpath=BASE/f"results/train-{arm}-{seed}.json"
 ckpt=BASE/f"models/{arm}-{seed}.pt"
 if outpath.exists() or ckpt.exists():raise FileExistsError("Training result already exists")
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 torch.backends.cudnn.benchmark=False
 assert torch.cuda.is_available(),"CUDA required for declared pilot; no silent CPU fallback"
 config=LMConfig(**read(BASE/"data/model-config.json"))
 protocol=read(BASE/"controls/protocol.json");tc=protocol["training_config"]
 rows=read(BASE/"data/train-packed.json");events=read(BASE/"data/train-events.json")
 n=len(events);k=config.aux_labels
 morph=torch.zeros((n,k),dtype=torch.float32)
 surface=torch.zeros_like(morph)
 for i,event in enumerate(events):
  morph[i,event["morph"]]=1;surface[i,event["surface"]]=1
 perm=list(range(n));random.Random(seed+606120).shuffle(perm)
 assert sorted(perm)==list(range(n))
 labels=surface if arm=="surface" else morph[perm] if arm=="shuffle" else morph
 if arm=="shuffle":assert torch.equal(labels.sum(0),morph.sum(0))
 label_hash=hashlib.sha256(labels.numpy().tobytes()).hexdigest()
 model=build_model(config,seed)
 initial_sha=model_hash(model);counts=model.parameter_counts()
 model=model.to("cuda");model.train()
 groups=[dict(params=[p for p in model.parameters() if p.ndim>=2],weight_decay=tc["weight_decay"]),dict(params=[p for p in model.parameters() if p.ndim<2],weight_decay=0.)]
 optimizer=torch.optim.AdamW(groups,lr=tc["learning_rate"],betas=tuple(tc["betas"]))
 schedules=[batches_for_epoch(rows,seed,e,tc["batch_size"]) for e in range(tc["epochs"])]
 order_sha=hashlib.sha256(json.dumps(schedules,separators=(",",":")).encode()).hexdigest()
 steps=sum(map(len,schedules));warm=max(1,int(steps*tc["warmup_fraction"]));step=0
 torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize();started=time.perf_counter()
 history=[];total_tokens=0;aux_rows_seen=0
 for epoch,batches in enumerate(schedules):
  ce_sum=aux_sum=ce_count=aux_count=0.;epoch_started=time.perf_counter()
  for indices in batches:
   logical=[rows[i] for i in indices]
   logical_tokens=sum(len(r["y"]) for r in logical)
   logical_aux=sum(len(r["aux"]) for r in logical)*k
   longest=max(len(r["x"]) for r in logical)
   padded=min(256,((longest+7)//8)*8)
   micro_size=max(1,tc["microbatch_token_positions"]//padded)
   step+=1
   if step<=warm:factor=step/warm
   else:factor=tc["min_lr_fraction"]+(1-tc["min_lr_fraction"])*.5*(1+math.cos(math.pi*(step-warm)/max(1,steps-warm)))
   for g in optimizer.param_groups:g["lr"]=tc["learning_rate"]*factor
   optimizer.zero_grad(set_to_none=True)
   seen_targets=seen_aux=0
   for micro_start in range(0,len(logical),micro_size):
    batch=logical[micro_start:micro_start+micro_size]
    t=min(256,((max(len(r["x"]) for r in batch)+7)//8)*8);b=len(batch)
    assert b*t<=tc["microbatch_token_positions"]
    x=torch.full((b,t),config.pad_id,dtype=torch.long);y=torch.full((b,t),-100,dtype=torch.long)
    aux=torch.zeros((b,t,k),dtype=torch.float32);mask=torch.zeros((b,t),dtype=torch.bool)
    for bi,r in enumerate(batch):
     size=len(r["x"]);x[bi,:size]=torch.tensor(r["x"]);y[bi,:size]=torch.tensor(r["y"])
     for position,event_id in r["aux"]:
      assert position<size
      aux[bi,position]=labels[event_id];mask[bi,position]=True
    x=x.to("cuda");y=y.to("cuda");aux=aux.to("cuda");mask=mask.to("cuda")
    output=model(x,return_aux=True)
    losses=lm_losses(output["logits"],y,output["aux_logits"],aux,mask,0.)
    total=losses["ce_sum"]/logical_tokens
    total=total+(0. if arm=="plain" else tc["aux_weight"])*losses["aux_sum"]/max(1,logical_aux)
    if not torch.isfinite(total):raise FloatingPointError((arm,seed,epoch,step))
    total.backward()
    c=losses["ce_count"].item();ac=losses["aux_count"].item()
    ce_sum+=losses["ce_sum"].item();ce_count+=c;seen_targets+=int(c)
    aux_sum+=losses["aux_sum"].item();aux_count+=ac;seen_aux+=int(ac)
    aux_rows_seen+=int(losses["aux_rows"].item())
    del output,losses,total,x,y,aux,mask
   assert seen_targets==logical_tokens and seen_aux==logical_aux
   grad=torch.nn.utils.clip_grad_norm_(model.parameters(),tc["grad_clip"])
   if not torch.isfinite(grad):raise FloatingPointError("nonfinite gradient")
   optimizer.step()
  torch.cuda.synchronize()
  expected=sum(len(r["y"]) for r in rows);assert int(ce_count)==expected
  total_tokens+=int(ce_count)
  h=dict(epoch=epoch+1,steps=len(batches),ce_sum=ce_sum,ce_tokens=int(ce_count),ce_mean=ce_sum/ce_count,aux_mean=aux_sum/max(1,aux_count),seconds=time.perf_counter()-epoch_started)
  history.append(h);log(f"TRAIN {arm} seed={seed} epoch={epoch+1}/{tc['epochs']} CE={h['ce_mean']:.5f} sec={h['seconds']:.1f}")
 elapsed=time.perf_counter()-started
 ckpt.parent.mkdir(exist_ok=True)
 final_sha=model_hash(model)
 saved=dict(config=config.as_dict(),model={n:p.detach().cpu() for n,p in model.state_dict().items()},seed=seed,arm=arm,protocol_sha256=sha(BASE/"controls/protocol.json"),training_only=True)
 with ckpt.open("xb") as f:torch.save(saved,f)
 write(outpath,dict(status="PASS",arm=arm,seed=seed,config=config.as_dict(),parameters=counts,initial_state_sha256=initial_sha,final_state_sha256=final_sha,order_sha256=order_sha,auxiliary_labels_sha256=label_hash,aux_labels_marginal=labels.sum(0).tolist(),steps=steps,total_target_tokens=total_tokens,auxiliary_supervised_rows=0 if arm=="plain" else aux_rows_seen,auxiliary_computed_rows=aux_rows_seen,epochs=history,training_seconds=elapsed,peak_cuda_allocated_bytes=torch.cuda.max_memory_allocated(),peak_cuda_reserved_bytes=torch.cuda.max_memory_reserved(),checkpoint_sha256=sha(ckpt),checkpoint=str(ckpt),torch_version=torch.__version__,device=torch.cuda.get_device_name(),eval_seen_during_training=False,teacher_seen_as_input=False,precision="float32_no_tf32"))
 log(f"TRAIN FINISHED {arm} seed={seed}")
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--arm",required=True);p.add_argument("--seed",required=True,type=int);a=p.parse_args();main(a.arm,a.seed)

