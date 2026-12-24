"""Only invoked by user's explicit launcher. No training or automatic continuation."""
from common import *
from shape import make_batch,shape_identity
from schedule import schedule,execute,sentinel_check,archive_check,archive_key,FIELDS
import time,signal

def infer():
 from authorization import require_inference
 require_inference();verify_ready();verify_external();assert not any((BASE/'results').iterdir())
 import torch
 from model_adapter import build
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 assert torch.cuda.is_available() and torch.cuda.is_bf16_supported()
 plan=schedule(rows(BASE/'data/inputs/sentinel.jsonl'),rows(BASE/'data/inputs/main.jsonl'),read(BASE/'data/sentinels.json'))
 archive={archive_key(r):r for r in rows(BASE/'data/reference/archived-SF.jsonl')}
 model=build();z=torch.load(config()['frozen']['checkpoint'],map_location='cpu',weights_only=False)
 assert z['arm']=='N' and z['step']==96
 model.restore(z['state']);model.language.gradient_checkpointing_disable();model.requires_grad_(False);model.eval()
 assert all(not p.requires_grad and p.grad is None for p in model.parameters())
 from readout import validate_readout
 labels=model.label_ids.cpu().tolist();validate_readout(labels)
 before=tensor_hash(model.named_parameters());del z
 assert before=='9d1d0951e1bd5e8ab782fbba19a54f269c54ebca440b850e0461bd80552616d2','N parameter identity differs from P134'
 torch.cuda.reset_peak_memory_stats()
 save(BASE/'results/runtime-identity.json',dict(at=now(),versions=versions(),torch_cuda=torch.version.cuda,device=torch.cuda.get_device_name(),device_properties=str(torch.cuda.get_device_properties(0)),runtime_preflight=read(BASE/'controls/runtime-preflight.json'),tf32=False,attention='sdpa',threads=[torch.get_num_threads(),torch.get_num_interop_threads()],dtype_base='BF16',dtype_lora='FP32',checkpoint_sha256=sha(config()['frozen']['checkpoint']),ready_sha256=sha(BASE/'controls/ready.json'),output_label_token_ids=labels,output_label_contract_sha256=digest(labels),schedule_sha256=digest(plan),expected_calls=816,base_and_adapter_before_sha256=before,optimizer_steps=0))
 predictions=[];seen={};begin=time.perf_counter()
 def stopped():return (BASE/'STOP').exists()
 def signal_stop(*args):(BASE/'STOP').touch()
 signal.signal(signal.SIGINT,signal_stop);signal.signal(signal.SIGTERM,signal_stop)
 def backend(ids):
  b=make_batch(ids,'cuda');geometry=shape_identity(b);torch.cuda.synchronize();tick=time.perf_counter()
  logits=model(b);torch.cuda.synchronize();seconds=time.perf_counter()-tick
  assert logits.shape==(1,4) and torch.isfinite(logits).all();raw=logits[0].cpu().tolist()
  return dict(prediction=int(logits.argmax(-1).item()),probabilities=logits.softmax(-1)[0].cpu().tolist(),logits=raw,top_logit_ties=[i for i,v in enumerate(raw) if v==max(raw)],shape=geometry,seconds=seconds)
 with (BASE/'results/predictions.jsonl').open('x',encoding='utf-8') as stream:
  def emit(r):
   predictions.append(r);stream.write(json.dumps(r,ensure_ascii=False)+'\n');stream.flush()
   key=archive_key(r)
   if r['arm']=='SF' and key in archive:
    old=archive[key];diff=[f for f in FIELDS if old[f]!=r[f]]
    if diff:
     save(BASE/'results/archive-deviation.json',dict(status='FAIL',phase=r['phase'],id=r['id'],fields=diff,old=old,new=r));raise RuntimeError('P134 SF archive deviation; no automatic retry')
   input_key=digest(plan[r['index']]['token_ids'])
   if input_key in seen:
    old=seen[input_key];diff=[f for f in FIELDS if old[f]!=r[f]]
    if diff:
     save(BASE/'results/duplicate-deviation.json',dict(status='FAIL',old=old,new=r,fields=diff));raise RuntimeError('Identical input changed output')
   else:seen[input_key]=r
   if len(predictions)%24==0:
    save(BASE/'STATUS.json',dict(at=now(),phase='INFERENCE_RUNNING',model_predictions=len(predictions),optimizer_steps=0))
    log(f"P135 {len(predictions)}/816 | {r['phase']} | {r['arm']}")
  try:
   with torch.inference_mode():execute(plan,backend,emit,stopped)
  except BaseException:
   save(BASE/'results/partial.json',dict(status='PARTIAL',calls=len(predictions),no_automatic_restart=True))
   save(BASE/'STATUS.json',dict(at=now(),phase='PARTIAL',model_predictions=len(predictions),optimizer_steps=0));raise
 assert len(predictions)==816
 sentinel=sentinel_check(predictions);archived=archive_check(predictions,list(archive.values()));after=tensor_hash(model.named_parameters());assert before==after
 assert model.label_ids.cpu().tolist()==labels and all(not p.requires_grad and p.grad is None for p in model.parameters())
 verify_external();verify_ready();good=sentinel['status']==archived['status']=='PASS'
 save(BASE/'results/technical.json',dict(status='PASS' if good else 'FAIL',sentinels=sentinel,archive=archived,calls=816,elapsed_seconds=time.perf_counter()-begin,peak_cuda_allocated=torch.cuda.max_memory_allocated(),peak_cuda_reserved=torch.cuda.max_memory_reserved(),parameters_unchanged=True,model_after_sha256=after,optimizer_steps=0,exact_input_repeat_check='PASS'))
 from report import write_report
 write_report()
 save(BASE/'STATUS.json',dict(at=now(),phase='COMPLETE' if good else 'TECHNICAL_FAILURE',model_predictions=816,optimizer_steps=0))
 save(BASE/'run-receipt.json',dict(at=now(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in [*sorted((BASE/'results').glob('*')),BASE/'STATUS.json',BASE/'controls/ready.json',BASE/'data/manifest.json'] if p.is_file()}))
 if not good:raise RuntimeError('Technical validation failed; inspect retained results')
if __name__=='__main__':infer()