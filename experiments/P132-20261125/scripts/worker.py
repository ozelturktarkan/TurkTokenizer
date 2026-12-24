"""Future explicitly authorized frozen-model inference. Never imported by preparation."""
from common import *
from shape import make_batch,shape_identity
from schedule import schedule,execute,sentinel_check
import time,signal
def infer():
 from authorization import require_inference
 require_inference();verify_ready();verify_external()
 assert not any((BASE/"results").iterdir()),"Results already exist: no automatic repeat, overwrite or resume"
 import torch
 from model_adapter import build
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 assert torch.cuda.is_available() and torch.cuda.is_bf16_supported()
 dev=rows(BASE/"data/inputs/dev.jsonl")
 main=rows(BASE/"data/inputs/new_assessment.jsonl")+rows(BASE/"data/inputs/old_regression.jsonl")
 plan=schedule(dev,main,read(BASE/"data/sentinels.json"))
 model=build()
 # Trusted, hash-pinned local P131 checkpoint; optimizer/history are never restored.
 z=torch.load(config()["frozen"]["checkpoint"],map_location="cpu",weights_only=False)
 assert z["arm"]=="N" and z["step"]==96
 model.restore(z["state"]);model.language.gradient_checkpointing_disable()
 model.requires_grad_(False);model.eval()
 assert all(not p.requires_grad and p.grad is None for p in model.parameters())
 before=tensor_hash(model.named_parameters());del z
 torch.cuda.reset_peak_memory_stats()
 metadata=dict(at=now(),versions=versions(),torch_cuda=torch.version.cuda,
  device=torch.cuda.get_device_name(),device_properties=str(torch.cuda.get_device_properties(0)),
  runtime_preflight=read(BASE/"controls/runtime-preflight.json"),tf32=False,attention="sdpa",
  threads=[torch.get_num_threads(),torch.get_num_interop_threads()],dtype_base="BF16",dtype_lora="FP32",
  checkpoint_sha256=sha(config()["frozen"]["checkpoint"]),ready_sha256=sha(BASE/"controls/ready.json"),
  schedule_sha256=digest(plan),expected_calls=2400,base_and_adapter_before_sha256=before,optimizer_steps=0)
 save(BASE/"results/runtime-identity.json",metadata)
 predictions=[];begin=time.perf_counter()
 def stopped():return (BASE/"STOP").exists()
 def signal_stop(*args):(BASE/"STOP").touch()
 signal.signal(signal.SIGINT,signal_stop);signal.signal(signal.SIGTERM,signal_stop)
 def backend(ids):
  b=make_batch(ids,"cuda");shape=shape_identity(b);torch.cuda.synchronize();tick=time.perf_counter()
  logits=model(b);torch.cuda.synchronize();seconds=time.perf_counter()-tick
  assert logits.shape==(1,4) and torch.isfinite(logits).all()
  prob=logits.softmax(-1)[0].cpu().tolist()
  return dict(prediction=int(logits.argmax(-1).item()),probabilities=prob,logits=logits[0].cpu().tolist(),
              shape=shape,seconds=seconds)
 with (BASE/"results/predictions.jsonl").open("x",encoding="utf8") as stream:
  def emit(r):
   predictions.append(r);stream.write(json.dumps(r,ensure_ascii=False)+"\n");stream.flush()
   if (r["index"]+1)%96==0:
    save(BASE/"STATUS.json",dict(at=now(),phase="INFERENCE_RUNNING",model_predictions=len(predictions),optimizer_steps=0))
    log(f'INFER {len(predictions)}/2400')
  try:
   with torch.inference_mode():execute(plan,backend,emit,stopped)
  except BaseException:
   save(BASE/"results/partial.json",dict(status="PARTIAL",calls=len(predictions),no_automatic_restart=True))
   raise
 assert len(predictions)==2400
 sentinel=sentinel_check(predictions)
 after=tensor_hash(model.named_parameters());assert before==after
 assert all(not p.requires_grad and p.grad is None for p in model.parameters())
 verify_external();verify_ready()
 save(BASE/"results/technical.json",dict(status=sentinel["status"],sentinels=sentinel,calls=2400,
  elapsed_seconds=time.perf_counter()-begin,peak_cuda_allocated=torch.cuda.max_memory_allocated(),
  peak_cuda_reserved=torch.cuda.max_memory_reserved(),parameters_unchanged=before==after,
  model_after_sha256=after,optimizer_steps=0))
 from report import write_report
 write_report()
 save(BASE/"STATUS.json",dict(at=now(),phase="COMPLETE" if sentinel["status"]=="PASS" else "TECHNICAL_FAILURE",
  model_predictions=2400,optimizer_steps=0))
if __name__=="__main__":infer()
