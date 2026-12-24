from common import *
import argparse,time,math,collections,unicodedata
import torch
from transformers import AutoTokenizer
from pretrained_model import load_pretrained

def main(arm,seed):
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 k=read(BASE/'data/teacher-schema.json')['dimension'];model=load_pretrained(MODEL,seed,aux_labels=k,gradient_checkpointing=False)
 checkpoint=None
 if arm!='base':
  checkpoint=BASE/f'models/{arm}-{seed}.pt';c=torch.load(checkpoint,map_location='cpu',weights_only=True)
  assert c['arm']==arm and c['seed']==seed and c['protocol_sha256']==sha(BASE/'controls/protocol.json')
  assert c['model_receipt_sha256']==sha(MODEL/'download-receipt.json')
  model.load_trainable_state_dict(c['state'])
 model.eval();calls=[0]
 handle=model.aux_head.register_forward_hook(lambda *args:calls.__setitem__(0,calls[0]+1))
 tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True,trust_remote_code=False)
 records=[];started=time.perf_counter()
 @torch.no_grad()
 def score(ids):
  seq=[boundary_id(tok)]+ids+[boundary_id(tok)];nll=[];correct=[]
  for start in range(0,len(seq)-1,512):
   stop=min(start+512,len(seq)-1)
   x=torch.tensor([seq[start:stop]],device='cuda');y=torch.tensor([seq[start+1:stop+1]],device='cuda')
   h=model.hidden_states(x,torch.ones_like(x,dtype=torch.bool));s=model.token_scores(h,y,chunk_size=64)
   nll.extend(s['nll'][0].tolist());correct.extend(s['correct'][0].tolist())
  assert len(nll)==len(ids)+1
  return nll,correct
 for i,r in enumerate(read(BASE/'data/eval.json')):
  ids=tok.encode(r['text'],add_special_tokens=False);assert ids==r['ids']
  decoded=tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
  allowed=read(BASE/'controls/evaluation-recovery.json')['normalized_secondary_ids']
  if r['dataset']=='tquad' and r['id'] in allowed:
   assert decoded==unicodedata.normalize('NFC',r['text']) and decoded!=r['text']
   assert tok.encode(decoded,add_special_tokens=False)==ids
  else:assert decoded==r['text']
  nll,correct=score(ids)
  records.append(dict(id=r['id'],group=r['group'],dataset=r['dataset'],content_bytes=len(r['text'].encode()),content_tokens=len(ids),content_nll=math.fsum(nll[:-1]),content_correct=sum(correct[:-1]),eos_nll=nll[-1]))
  if (i+1)%50==0:log(f'EVAL {arm}-{seed} documents={i+1} elapsed={time.perf_counter()-started:.1f}s')
 probes=[]
 for p in read(BASE/'controls/morphology-probes.json')['probes']:
  prefix=tok.encode(p['given_context'],add_special_tokens=False)
  q=dict(id=p['id'],root=p['root'],group=p['root_cluster'],possessor=p['possessor'])
  for name,key in [('good','good_sentence'),('foil','foil_sentence')]:
   ids=tok.encode(p[key],add_special_tokens=False);assert ids[:len(prefix)]==prefix
   nll,_=score(ids);q[name+'_logp']=-math.fsum(nll[len(prefix):-1]);q[name+'_tokens']=len(ids)-len(prefix)
  q['margin']=q['good_logp']-q['foil_logp'];q['correct']=q['margin']>0;q['tie']=q['margin']==0;probes.append(q)
 handle.remove();assert calls[0]==0
 write(BASE/f'results/eval-{arm}-{seed}.json',dict(status='PASS',arm=arm,seed=seed,records=records,data_sha256=sha(BASE/'data/eval.json'),auxiliary_head_calls=calls[0],seconds=time.perf_counter()-started,**(dict(checkpoint=str(checkpoint),checkpoint_sha256=sha(checkpoint))if checkpoint else {})))
 write(BASE/f'results/probes-{arm}-{seed}.json',dict(status='PASS',arm=arm,seed=seed,records=probes,source_sha256=sha(BASE/'controls/morphology-probes.json'),human_gold=False,secondary_diagnostic=True))
 log(f'EVAL FINISHED {arm}-{seed}')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--arm',required=True);p.add_argument('--seed',type=int,required=True);a=p.parse_args();main(a.arm,a.seed)
