from common import *
import random,math,time,argparse,gc
import numpy as np
import torch
from pretrained_model import load_pretrained

def state_hash(state):
 h=hashlib.sha256()
 for n,p in sorted(state.items()):h.update(n.encode());h.update(p.contiguous().numpy().tobytes())
 return h.hexdigest()

def batches(rows,seed,batch_size):
 order=list(range(len(rows)));random.Random(seed+123000).shuffle(order)
 return [order[i:i+batch_size]for i in range(0,len(order),batch_size)]

def run(arm,seed,smoke=False):
 tc=read(BASE/'controls/protocol.json')['training_config'];k=read(BASE/'data/teacher-schema.json')['dimension']
 tag=f'{arm}-{seed}'+('-smoke'if smoke else '')
 out=BASE/f'results/train-{tag}.json';assert not out.exists()
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 rows=read(BASE/'data/train-packed.json')
 labels=np.load(BASE/'data/event-labels.npz')
 label=labels['surface']if arm=='surface'else labels['morph']
 perm=np.arange(len(label),dtype=np.int64)
 if arm=='shuffle':random.Random(seed+606123).shuffle(perm)
 label_hash=hashlib.sha256(label.tobytes()+perm.tobytes()).hexdigest()
 if smoke:
  rows=rows[:64] # Fixed TRAIN-only feasibility sample, never main-checkpoint initialization.
 plan=batches(rows,seed,tc['logical_chunks_per_batch'])
 order_sha=hashlib.sha256(json.dumps(plan,separators=(',',':')).encode()).hexdigest()
 model=load_pretrained(MODEL,seed,aux_labels=k,gradient_checkpointing=True)
 initial=state_hash(model.trainable_state_dict());counts=model.parameter_counts();model.train()
 params=[p for p in model.parameters()if p.requires_grad]
 optimizer=torch.optim.AdamW(params,lr=tc['learning_rate'],weight_decay=tc['weight_decay'],betas=tuple(tc['betas']))
 # Frozen parameters have no gradients; a bounded full hash verifies their tensors at both ends.
 def frozen_hash():
  h=hashlib.sha256()
  for n,p in model.named_parameters():
   if not p.requires_grad:
    h.update(n.encode());h.update(p.detach().contiguous().view(torch.uint8).cpu().numpy().tobytes())
  return h.hexdigest()
 frozen_before=frozen_hash();torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize();started=time.perf_counter()
 warm=max(1,int(len(plan)*tc['warmup_fraction']));history=[];total_tokens=total_aux=0
 for step,indices in enumerate(plan,1):
  logical=[rows[i]for i in indices];den=sum(len(r['y'])for r in logical);aden=sum(len(r['aux'])for r in logical)*k
  factor=step/warm if step<=warm else .1+.9*.5*(1+math.cos(math.pi*(step-warm)/max(1,len(plan)-warm)))
  for g in optimizer.param_groups:g['lr']=tc['learning_rate']*factor
  optimizer.zero_grad(set_to_none=True);ce_sum=aux_sum=0.;seen=aseen=0
  for micro_start in range(0,len(logical),tc['microbatch_chunks']):
   micro=logical[micro_start:micro_start+tc['microbatch_chunks']];b=len(micro);t=max(len(r['x'])for r in micro)
   x_cpu=np.full((b,t),151643,dtype=np.int64);y_cpu=np.full((b,t),-100,dtype=np.int64)
   attn_cpu=np.zeros((b,t),dtype=bool);aux_cpu=np.zeros((b,t,k),dtype=np.float32);mask_cpu=np.zeros((b,t),dtype=bool)
   for bi,r in enumerate(micro):
    size=len(r['x']);x_cpu[bi,:size]=r['x'];y_cpu[bi,:size]=r['y'];attn_cpu[bi,:size]=True
    if r['aux']:
     positions,event_ids=np.asarray(r['aux'],dtype=np.int64).T
     mask_cpu[bi,positions]=True;aux_cpu[bi,positions]=label[perm[event_ids]]
   x=torch.from_numpy(x_cpu).to('cuda');y=torch.from_numpy(y_cpu).to('cuda');attn=torch.from_numpy(attn_cpu).to('cuda')
   mask=torch.from_numpy(mask_cpu).to('cuda');aux=torch.from_numpy(aux_cpu).to('cuda')
   hidden=model.hidden_states(x,attn)
   terms=model.loss_terms(hidden,y,aux,mask,ce_chunk_size=tc['ce_chunk_size'],checkpoint_ce=True)
   loss=terms['ce_sum']/den+(0. if arm=='plain'else tc['aux_weight'])*terms['aux_sum']/max(1,aden)
   if not torch.isfinite(loss):raise FloatingPointError('nonfinite loss')
   loss.backward()
   ce_sum+=terms['ce_sum'].item();aux_sum+=terms['aux_sum'].item();seen+=int(terms['ce_count']);aseen+=int(terms['aux_count'])
   del hidden,terms,loss,x,y,attn,mask,aux
  assert seen==den and aseen==aden
  grad=torch.nn.utils.clip_grad_norm_(params,tc['grad_clip'])
  if not torch.isfinite(grad):raise FloatingPointError('nonfinite gradient')
  optimizer.step();total_tokens+=seen;total_aux+=aseen
  history.append(dict(step=step,ce_sum=ce_sum,target_tokens=seen,aux_sum=aux_sum,aux_labels=aseen,grad_norm=float(grad),lr=optimizer.param_groups[0]['lr']))
  if step%10==0 or step==len(plan):
   torch.cuda.synchronize();log(f'TRAIN {tag} {step}/{len(plan)} tokens={total_tokens} CE={ce_sum/seen:.4f} elapsed={time.perf_counter()-started:.1f}s')
 torch.cuda.synchronize();elapsed=time.perf_counter()-started
 assert all(p.grad is None for p in model.parameters()if not p.requires_grad)
 frozen_after=frozen_hash();assert frozen_after==frozen_before
 state=model.trainable_state_dict();final_hash=state_hash(state)
 ckpt=None
 if not smoke:
  ckpt=BASE/f'models/{arm}-{seed}.pt'
  with ckpt.open('xb')as f:torch.save(dict(arm=arm,seed=seed,state=state,aux_labels=k,protocol_sha256=sha(BASE/'controls/protocol.json'),model_receipt_sha256=sha(MODEL/'download-receipt.json')),f)
 expected=sum(len(r['y'])for r in rows);assert total_tokens==expected
 write(out,dict(status='PASS',arm=arm,seed=seed,smoke=smoke,initial_state_sha256=initial,final_state_sha256=final_hash,frozen_base_before_sha256=frozen_before,frozen_base_after_sha256=frozen_after,order_sha256=order_sha,auxiliary_labels_sha256=label_hash,parameters=counts,steps=len(plan),total_target_tokens=total_tokens,auxiliary_computed_labels=total_aux,auxiliary_supervised_labels=0 if arm=='plain'else total_aux,training_seconds=elapsed,tokens_per_second=total_tokens/elapsed,peak_cuda_allocated_bytes=torch.cuda.max_memory_allocated(),peak_cuda_reserved_bytes=torch.cuda.max_memory_reserved(),history=history,checkpoint=str(ckpt)if ckpt else None,checkpoint_sha256=sha(ckpt)if ckpt else None,eval_seen_during_training=False,teacher_used_as_input=False,precision='BF16 base and arithmetic; FP32 LoRA/head/optimizer; CE and BCE reduction FP32; TF32 disabled'))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--arm',required=True,choices=['plain','morph','surface','shuffle']);p.add_argument('--seed',type=int,required=True);p.add_argument('--smoke',action='store_true');a=p.parse_args();run(a.arm,a.seed,a.smoke)
