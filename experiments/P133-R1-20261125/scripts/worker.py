"""Future explicit frozen-N inference only; preparation never imports model_adapter."""
from common import *
from shape import make_batch,shape_identity
from schedule import schedule,execute,sentinel_check
import time,signal
def infer():
 from authorization import require_inference
 require_inference();verify_ready();verify_external()
 assert not any((BASE/"results").iterdir()),"Existing results: no repeat, overwrite or resume"
 import torch
 from model_adapter import build
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 assert torch.cuda.is_available() and torch.cuda.is_bf16_supported()
 plan=schedule(rows(BASE/"data/inputs/sentinel.jsonl"),rows(BASE/"data/inputs/main.jsonl"),read(BASE/"data/sentinels.json"))
 archive={(r["id"],r["arm"]):r for r in rows(BASE/"data/reference/archived-NT.jsonl")}
 model=build()
 z=torch.load(config()["frozen"]["checkpoint"],map_location="cpu",weights_only=False)
 assert z["arm"]=="N" and z["step"]==96
 model.restore(z["state"]);model.language.gradient_checkpointing_disable()
 model.requires_grad_(False);model.eval()
 assert all(not p.requires_grad and p.grad is None for p in model.parameters())
 from readout import validate_readout
 label_ids=model.label_ids.cpu().tolist();validate_readout(label_ids)
 before=tensor_hash(model.named_parameters());del z
 torch.cuda.reset_peak_memory_stats()
 metadata=dict(at=now(),versions=versions(),torch_cuda=torch.version.cuda,
  device=torch.cuda.get_device_name(),device_properties=str(torch.cuda.get_device_properties(0)),
  runtime_preflight=read(BASE/"controls/runtime-preflight.json"),tf32=False,attention="sdpa",
  threads=[torch.get_num_threads(),torch.get_num_interop_threads()],dtype_base="BF16",dtype_lora="FP32",
  checkpoint_sha256=sha(config()["frozen"]["checkpoint"]),ready_sha256=sha(BASE/"controls/ready.json"),
  output_label_token_ids=label_ids,output_label_contract_sha256=digest(label_ids),
  schedule_sha256=digest(plan),expected_calls=1600,base_and_adapter_before_sha256=before,optimizer_steps=0)
 save(BASE/"results/runtime-identity.json",metadata)
 predictions=[];begin=time.perf_counter()
 def stopped():return (BASE/"STOP").exists()
 def signal_stop(*args):(BASE/"STOP").touch()
 signal.signal(signal.SIGINT,signal_stop);signal.signal(signal.SIGTERM,signal_stop)
 def backend(ids):
  b=make_batch(ids,"cuda");geometry=shape_identity(b);torch.cuda.synchronize();tick=time.perf_counter()
  logits=model(b);torch.cuda.synchronize();seconds=time.perf_counter()-tick
  assert logits.shape==(1,4) and torch.isfinite(logits).all()
  raw=logits[0].cpu().tolist()
  return dict(prediction=int(logits.argmax(-1).item()),probabilities=logits.softmax(-1)[0].cpu().tolist(),
   logits=raw,top_logit_ties=[i for i,v in enumerate(raw) if v==max(raw)],shape=geometry,seconds=seconds)
 with (BASE/"results/predictions.jsonl").open("x",encoding="utf8") as stream:
  def emit(r):
   predictions.append(r);stream.write(json.dumps(r,ensure_ascii=False)+"\n");stream.flush()
   if r["phase"]=="main" and r["arm"] in ("N","T"):
    old=archive[r["id"],r["arm"]]
    differences=[k for k in ("prediction","probabilities","logits","shape") if old[k]!=r[k]]
    if differences:
     save(BASE/"results/archive-deviation.json",dict(status="FAIL",id=r["id"],arm=r["arm"],fields=differences,old=old,new=r))
     raise RuntimeError("P132 N/T archive deviation; no automatic retry or gain claim")
   if len(predictions)%80==0:
    save(BASE/"STATUS.json",dict(at=now(),phase="INFERENCE_RUNNING",model_predictions=len(predictions),optimizer_steps=0))
    log(f"INFER {len(predictions)}/1600")
  try:
   with torch.inference_mode():execute(plan,backend,emit,stopped)
  except BaseException:
   save(BASE/"results/partial.json",dict(status="PARTIAL",calls=len(predictions),no_automatic_restart=True))
   save(BASE/"STATUS.json",dict(at=now(),phase="PARTIAL",model_predictions=len(predictions),optimizer_steps=0))
   raise
 assert len(predictions)==1600
 from report import archive_check,write_report
 sentinel=sentinel_check(predictions);archived=archive_check(predictions,list(archive.values()))
 after=tensor_hash(model.named_parameters());assert before==after
 assert model.label_ids.cpu().tolist()==label_ids
 assert all(not p.requires_grad and p.grad is None for p in model.parameters())
 verify_external();verify_ready()
 good=sentinel["status"]==archived["status"]=="PASS"
 save(BASE/"results/technical.json",dict(status="PASS" if good else "FAIL",sentinels=sentinel,archive=archived,calls=1600,
  elapsed_seconds=time.perf_counter()-begin,peak_cuda_allocated=torch.cuda.max_memory_allocated(),
  peak_cuda_reserved=torch.cuda.max_memory_reserved(),parameters_unchanged=before==after,model_after_sha256=after,optimizer_steps=0))
 write_report()
 save(BASE/"STATUS.json",dict(at=now(),phase="COMPLETE" if good else "TECHNICAL_FAILURE",model_predictions=1600,optimizer_steps=0))
 save(BASE/"run-receipt.json",dict(at=now(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in
  [*sorted((BASE/"results").glob("*")),BASE/"STATUS.json",BASE/"controls/ready.json",BASE/"data/manifest.json"] if p.is_file()}))
if __name__=="__main__":infer()
