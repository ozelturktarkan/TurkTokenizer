from common import *
import argparse,random,math,signal,time
STOP=False
def request_stop(*args):
 global STOP
 STOP=True
def training_order(n):
 rng_seed=config()["model"]["training_seed"];plan=[]
 for epoch in range(3):
  order=list(range(n));random.Random(rng_seed+epoch*100003).shuffle(order)
  plan.extend([order[i:i+16] for i in range(0,n,16)])
 return plan
def lr_factor(step):
 # step is 1-based, fixed five-step warmup; final step exactly 0.1.
 return step/5 if step<=5 else .1+.9*.5*(1+math.cos(math.pi*(step-5)/(96-5)))
def atomic_torch(path,payload):
 import torch
 tmp=path.with_name(path.name+".tmp")
 with tmp.open("wb") as f:torch.save(payload,f);f.flush();os.fsync(f.fileno())
 os.replace(tmp,path)
def complete_train(arm):
 p=BASE/f"results/train-{arm}.json"
 if not p.exists():return False
 r=read(p);assert r["status"]=="COMPLETE" and r["identity"]==identity()
 assert r["steps"]==96 and sha(BASE/f"models/{arm}.pt")==r["checkpoint_sha256"]
 return True
def train(arm):
 ensure_training_request()
 import torch
 from torch.nn import functional as F
 from model import build,batch
 assert arm in ARMS
 if complete_train(arm):log("REUSE "+arm);return
 signal.signal(signal.SIGINT,request_stop)
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 verify_data();data=rows("train");model=build();model.train()
 params=[p for p in model.parameters() if p.requires_grad]
 optimizer=torch.optim.AdamW(params,lr=.0002,weight_decay=.01)
 initial=tensor_hash(model.snapshot().items());frozen=model.frozen_hash();ident=identity()
 plan=training_order(len(data));assert len(plan)==96 and all(len(x)==16 for x in plan)
 order_hash=digest(plan);start=0;elapsed=0.;history=[];ckpt=BASE/f"models/{arm}.pt"
 if ckpt.exists():
  z=torch.load(ckpt,map_location="cpu",weights_only=False)
  assert z["arm"]==arm and z["identity"]==ident and z["initial_sha256"]==initial
  assert z["order_sha256"]==order_hash and z["frozen_sha256"]==frozen
  model.restore(z["state"]);optimizer.load_state_dict(z["optimizer"])
  torch.set_rng_state(z["rng"]);torch.cuda.set_rng_state_all(z["cuda_rng"])
  start=z["step"];elapsed=z["elapsed"];history=z["history"]
 torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize();began=time.perf_counter()
 def checkpoint(step):
  torch.cuda.synchronize()
  atomic_torch(ckpt,dict(arm=arm,identity=ident,step=step,state=model.snapshot(),optimizer=optimizer.state_dict(),
   rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state_all(),initial_sha256=initial,
   frozen_sha256=frozen,order_sha256=order_hash,elapsed=elapsed+time.perf_counter()-began,history=history))
 if start<96 and (STOP or (BASE/"STOP").exists()):raise KeyboardInterrupt()
 for step in range(start,96):
  optimizer.zero_grad(set_to_none=True)
  for group in optimizer.param_groups:group["lr"]=.0002*lr_factor(step+1)
  indexes=plan[step];loss_sum=0.;correct=0
  for offset in range(0,16,2):
   rr=[data[i] for i in indexes[offset:offset+2]];b=batch(rr,arm,"cuda")
   logits=model(b);loss=F.cross_entropy(logits,b["labels"],reduction="sum")/16
   assert torch.isfinite(loss),"Nonfinite loss"
   loss.backward();loss_sum+=float(loss.detach());correct+=int(logits.argmax(-1).eq(b["labels"]).sum())
  norm=torch.nn.utils.clip_grad_norm_(params,1.);assert torch.isfinite(norm),"Nonfinite gradients"
  optimizer.step()
  history.append(dict(step=step+1,loss=loss_sum,correct=correct,rows=16,lr=optimizer.param_groups[0]["lr"],gradient_norm=float(norm)))
  if (step+1)%8==0 or step==95:
   torch.cuda.synchronize();spent=time.perf_counter()-began
   state("TRAIN",arm=arm,step=step+1,total=96,training_started=True)
   log(f"{arm} {step+1}/96 loss={loss_sum:.6f} remaining~{(96-step-1)*spent/max(1,step+1-start)/60:.1f} min")
  if (step+1)%32==0 or STOP or (BASE/"STOP").exists():checkpoint(step+1)
  if STOP or (BASE/"STOP").exists():raise KeyboardInterrupt()
 assert model.frozen_hash()==frozen and all(p.grad is None for p in model.parameters() if not p.requires_grad)
 z=torch.load(ckpt,map_location="cpu",weights_only=False)
 save(BASE/f"results/train-{arm}.json",dict(status="COMPLETE",arm=arm,identity=ident,steps=96,examples=1536,
  checkpoint_sha256=sha(ckpt),initial_sha256=initial,final_sha256=tensor_hash(model.snapshot().items()),
  frozen_sha256=frozen,frozen_unchanged=True,order_sha256=order_hash,parameters=model.counts(),
  training_seconds=z["elapsed"],peak_cuda_allocated=torch.cuda.max_memory_allocated(),evaluation_seen=False,history=history))
def evaluate(arm):
 ensure_training_request()
 assert all(complete_train(a) for a in ARMS),"All four trainings must finish before assessment"
 import torch
 from torch.nn import functional as F
 from model import build,batch
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 out=BASE/f"results/eval-{arm}.json"
 if out.exists():
  r=read(out);assert r["status"]=="COMPLETE" and r["identity"]==identity();return
 verify_data();data=rows("assessment");model=build()
 z=torch.load(BASE/f"models/{arm}.pt",map_location="cpu",weights_only=False)
 assert z["identity"]==identity() and z["step"]==96;model.restore(z["state"]);model.eval()
 pred=[];latencies=[];torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize();began=time.perf_counter()
 with torch.inference_mode():
  for i in range(0,len(data),2):
   if (BASE/"STOP").exists():raise KeyboardInterrupt()
   rr=data[i:i+2];b=batch(rr,arm,"cuda");torch.cuda.synchronize();tick=time.perf_counter()
   logits=model(b);assert torch.isfinite(logits).all(),"Nonfinite assessment logits"
   torch.cuda.synchronize();duration=time.perf_counter()-tick;latencies.append(duration)
   probs=logits.softmax(-1).cpu().tolist();nll=F.cross_entropy(logits,b["labels"],reduction="none").cpu().tolist()
   for r,p,n in zip(rr,probs,nll):
    chosen=max(range(4),key=p.__getitem__)
    pred.append({k:r[k] for k in ("id","family_id","role","category","order","owner_present","target")}|
      dict(prediction=chosen,correct=chosen==r["target"],probabilities=p,nll=n,
       active_tokens=len(r["ids"][arm]),padded_tokens=b["ids"].shape[1],model_batch_seconds_per_row=duration/len(rr),
       recorded_preparation_seconds=(r["native_and_evidence_seconds"] if arm!="P" else 0)+r["serialization_tokenization_seconds"][arm]))
   if i%64==0:log(f"EVAL {arm} {i}/{len(data)}")
 save(out,dict(status="COMPLETE",arm=arm,identity=identity(),checkpoint_sha256=sha(BASE/f"models/{arm}.pt"),
  seconds=time.perf_counter()-began,peak_cuda_allocated=torch.cuda.max_memory_allocated(),
  microbatch_seconds=latencies,predictions=pred))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("mode",choices=["train","eval"]);p.add_argument("arm",choices=ARMS);a=p.parse_args()
 try:(train if a.mode=="train" else evaluate)(a.arm)
 except KeyboardInterrupt:log("PAUSED");raise SystemExit(130)
