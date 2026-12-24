"""Only invoked by user's explicit launcher. No training or automatic continuation."""
from common import *
from shape import make_batch,shape_identity
from schedule import execute
import time,signal

def infer():
 from authorization import require_inference
 require_inference();verify_ready();verify_external();assert not any((BASE/'results').iterdir())
 import torch
 from model_adapter import build
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 assert torch.cuda.is_available() and torch.cuda.is_bf16_supported()
 plan=rows(BASE/'data/inputs.jsonl')
 archive=read(BASE/'data/archive.json')
 model=build();z=torch.load(config()['frozen']['checkpoint'],map_location='cpu',weights_only=False)
 assert z['arm']=='N' and z['step']==96
 model.restore(z['state']);model.language.gradient_checkpointing_disable();model.requires_grad_(False);model.eval()
 assert all(not p.requires_grad and p.grad is None for p in model.parameters())
 from readout import validate_readout
 labels=model.label_ids.cpu().tolist();validate_readout(labels)
 before=tensor_hash(model.named_parameters());del z
 assert before=='9d1d0951e1bd5e8ab782fbba19a54f269c54ebca440b850e0461bd80552616d2','N parameter identity differs from P136'
 torch.cuda.reset_peak_memory_stats()
 save(BASE/'results/runtime-identity.json',dict(at=now(),versions=versions(),torch_cuda=torch.version.cuda,device=torch.cuda.get_device_name(),device_properties=str(torch.cuda.get_device_properties(0)),runtime_preflight=read(BASE/'controls/runtime-preflight.json'),tf32=False,attention='sdpa',threads=[torch.get_num_threads(),torch.get_num_interop_threads()],dtype_base='BF16',dtype_lora='FP32',checkpoint_sha256=sha(config()['frozen']['checkpoint']),ready_sha256=sha(BASE/'controls/ready.json'),output_label_token_ids=labels,output_label_contract_sha256=digest(labels),schedule_sha256=digest(plan),expected_calls=32,base_and_adapter_before_sha256=before,optimizer_steps=0))
 predictions=[];begin=time.perf_counter()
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
   save(BASE/'STATUS.json',dict(at=now(),phase='INFERENCE_RUNNING',model_predictions=len(predictions),optimizer_steps=0))
   print(f"P138 {len(predictions)}/32 | {r['phase']} | {r['id']}",flush=True)
  def deviation(key,fields,latest,old):
   save(BASE/'results/archive-deviation.json',dict(id=key,fields=fields,actual=latest,expected=old))
  try:
   with torch.inference_mode():accepted=execute(plan,archive,backend,emit,stopped,deviation)
  except BaseException as exc:
   save(BASE/'results/partial.json',dict(status='PARTIAL',calls=len(predictions),reason=str(exc),no_automatic_restart=True))
   save(BASE/'STATUS.json',dict(at=now(),phase='PARTIAL',model_predictions=len(predictions),optimizer_steps=0))
   raise
 assert len(predictions)==32 and accepted==8
 after=tensor_hash(model.named_parameters());assert before==after
 assert model.label_ids.cpu().tolist()==labels and all(not p.requires_grad and p.grad is None for p in model.parameters())
 verify_external();verify_ready()
 save(BASE/'results/technical.json',dict(status='PASS',calls=32,archive_passed=accepted,hybrid_calls=24,optimizer_steps=0,parameters_unchanged=True,model_after_sha256=after,elapsed_seconds=time.perf_counter()-begin))
 from report import write_report
 write_report()
 save(BASE/'STATUS.json',dict(at=now(),phase='COMPLETE',model_predictions=32,optimizer_steps=0))
 files=[*sorted((BASE/'results').glob('*')),BASE/'STATUS.json',BASE/'controls/ready.json',BASE/'data/manifest.json']
 save(BASE/'run-receipt.json',dict(at=now(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in files if p.is_file()}))
if __name__=='__main__':infer()
