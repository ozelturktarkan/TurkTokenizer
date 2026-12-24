"""Frozen P131 E/N checkpoint inference only. No training entrypoint."""
from pathlib import Path
import os,sys,json,hashlib,time,argparse,traceback,gc,shutil,subprocess
OUT=Path(__file__).resolve().parent
OLD=Path("V:/TurkTokenizer/Deneyler/P131-20261125")
ROOT=Path("C:/TurkTokenizer")
sys.dont_write_bytecode=True
sys.path.insert(0,str(OLD/"scripts"))
import common
# common is read-only here; prevent its historical temporary directory being used.
os.environ.update(TEMP=str(OUT/"tmp"),TMP=str(OUT/"tmp"),TMPDIR=str(OUT/"tmp"),PYTHONDONTWRITEBYTECODE="1")
os.environ.pop("P131_TRAIN_REQUEST",None)
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def save(p,x):
 tmp=p.with_suffix(p.suffix+".tmp")
 tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
 os.replace(tmp,p)
def log(x):
 s=time.strftime("%H:%M:%S")+" "+x;print(s,flush=True)
 with (OUT/"inference.log").open("a",encoding="utf8") as f:f.write(s+"\n")
def state(phase,**kw):save(OUT/"STATUS.json",dict(phase=phase,training_started=False,optimizer_steps=0,**kw))
def snapshot_old():return {p.relative_to(OLD).as_posix():sha(p) for p in OLD.rglob("*") if p.is_file()}
def source_hashes():return {p.name:sha(p) for p in OUT.iterdir() if p.suffix==".py" or p.name=="protocol.json"}
def prepare():
 assert not (OUT/"preparation.json").exists(),"Preparation is already sealed"
 protocol=read(OUT/"protocol.json")
 assert not protocol["authorization"]["training"]
 assert not read(OLD.parent/"completion-controller-v1/control.json")["enabled"]
 external=common.verify_external();manifest=common.verify_data()
 receipt=read(OLD/"release-receipt.json");assert receipt["status"]=="COMPLETE"
 assert receipt["identity"]==common.identity()
 for rel,h in receipt["files_sha256"].items():assert sha(OLD/rel)==h,rel
 from tokenizers import Tokenizer
 from evidence import INSTRUCTION,render
 assert INSTRUCTION==protocol["original_instruction"]
 tok=Tokenizer.from_file(str(common.MODEL/"tokenizer.json"))
 data=common.rows("assessment");assert len(data)==512 and len({r["id"] for r in data})==512
 prepared=[];lengths={k:[] for k in ("EO","NO","ES","NS")}
 for r in data:
  prompts={};ids={}
  for a in "EN":
   original=render(r["context"],r["evidence"],r["question"],r["choices"],a)
   assert original==r["prompts"][a] and original.startswith(INSTRUCTION+"\n")
   prompts[a+"O"]=original
   prompts[a+"S"]=protocol["scoped_instruction"]+original[len(INSTRUCTION):]
   assert prompts[a+"S"].split("\n",1)[1]==original.split("\n",1)[1]
   for scope in "OS":
    k=a+scope;ids[k]=tok.encode(prompts[k],add_special_tokens=False).ids
    assert 0<len(ids[k])<=512,(r["id"],k,len(ids[k]))
    lengths[k].append(len(ids[k]))
   assert ids[a+"O"]==r["ids"][a]
  if r["owner_present"]:
   assert prompts["EO"]==prompts["NO"] and prompts["ES"]==prompts["NS"]
   assert ids["EO"]==ids["NO"] and ids["ES"]==ids["NS"]
  prepared.append({k:r[k] for k in ("id","family_id","category","role","owner_present","order","context","question","choices","target","answer")}|
   dict(prompts=prompts,ids=ids,legacy_width=max(len(v) for v in r["ids"].values())))
 assert sum(r["owner_present"] for r in prepared)==256
 with (OUT/"inputs.jsonl").open("w",encoding="utf8",newline="\n") as f:
  for r in prepared:f.write(json.dumps(r,ensure_ascii=False)+"\n")
 frozen=snapshot_old()
 save(OUT/"preparation.json",dict(status="PASS",external=external,identity=receipt["identity"],source_files=source_hashes(),
  old_files_sha256=frozen,inputs_sha256=sha(OUT/"inputs.jsonl"),questions=512,conditions=8,
  token_lengths={k:dict(min=min(v),max=max(v),mean=sum(v)/len(v)) for k,v in lengths.items()},
  p21_lock_sha256=sha(ROOT/"releases/p21-stable/lock.json"),training_started=False))
 state("READY");log("PREPARATION PASS "+str({k:max(v) for k,v in lengths.items()}))
def verify_ready():
 p=read(OUT/"preparation.json")
 assert p["source_files"]==source_hashes()
 assert p["inputs_sha256"]==sha(OUT/"inputs.jsonl")
 assert p["old_files_sha256"]==snapshot_old()
 assert sha(ROOT/"releases/p21-stable/lock.json")==p["p21_lock_sha256"]
 for rel,h in read(ROOT/"releases/p21-stable/lock.json")["files_sha256"].items():assert sha(ROOT/rel)==h,rel
 return p
def run():
 prep=verify_ready()
 assert not (OUT/"inference-complete.json").exists(),"Inference already complete; do not rerun"
 assert not list((OUT/"results").glob("*.json")),"Partial results exist; inspect before resuming"
 gpu=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.free","--format=csv,noheader,nounits"],text=True).strip()
 assert int(gpu.splitlines()[0].rsplit(",",1)[1])>=5500,gpu
 assert shutil.disk_usage(OUT).free>=2*1024**3
 data=[json.loads(s) for s in (OUT/"inputs.jsonl").read_text(encoding="utf8").splitlines()]
 import torch
 from torch.nn import functional as F
 from model import build
 torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 def forbidden(*args,**kwargs):raise RuntimeError("Training operation forbidden in cross-input inference")
 torch.optim.Optimizer.__init__=forbidden
 torch.Tensor.backward=forbidden;torch.autograd.backward=forbidden;torch.autograd.grad=forbidden
 def make_batch(rr,key,legacy=False):
  width=max(r["legacy_width"] for r in rr) if legacy else max(len(r["ids"][k]) for r in rr for k in ("EO","NO","ES","NS"))
  ids=torch.full((len(rr),width),151643,dtype=torch.long)
  mask=torch.zeros_like(ids,dtype=torch.bool)
  for i,r in enumerate(rr):
   x=r["ids"][key];assert len(x)<=width
   ids[i,:len(x)]=torch.tensor(x);mask[i,:len(x)]=True
  return {"ids":ids.to("cuda"),"mask":mask.to("cuda")}
 def evaluate(model,ckpt,key,legacy=False):
  tag=ckpt+"-"+key+("-anchor" if legacy else "")
  pred=[];torch.cuda.synchronize();start=time.perf_counter()
  torch.cuda.reset_peak_memory_stats()
  with torch.inference_mode():
   for offset in range(0,512,2):
    if (OUT/"STOP").exists():raise KeyboardInterrupt("STOP requested")
    rr=data[offset:offset+2];b=make_batch(rr,key,legacy)
    assert set(b)=={"ids","mask"}
    logits=model(b);assert torch.isfinite(logits).all()
    labels=torch.tensor([r["target"] for r in rr],device="cuda")
    probs=logits.softmax(-1).cpu().tolist()
    nll=F.cross_entropy(logits,labels,reduction="none").cpu().tolist()
    for r,p,n,l in zip(rr,probs,nll,logits.cpu().tolist()):
     chosen=max(range(4),key=p.__getitem__)
     pred.append({k:r[k] for k in ("id","family_id","category","role","owner_present","order","target")}|
      dict(prediction=chosen,answer=r["choices"][chosen],correct=chosen==r["target"],
       probabilities=p,logits=l,nll=n,active_tokens=len(r["ids"][key]),padded_tokens=b["ids"].shape[1]))
    if offset%128==0:
     state("INFERENCE",checkpoint=ckpt,condition=tag,completed_questions=offset+2,total_questions=512)
     log(tag+" "+str(offset+2)+"/512")
  torch.cuda.synchronize()
  record=dict(status="COMPLETE",checkpoint=ckpt,input=key[0],instruction=key[1],
   anchor=legacy,seconds=time.perf_counter()-start,peak_cuda_bytes=torch.cuda.max_memory_allocated(),
   checkpoint_sha256=sha(OLD/f"models/{ckpt}.pt"),predictions=pred,optimizer_steps=0)
  save(OUT/f"results/{tag}.json",record)
  log(tag+" COMPLETE errors="+str(sum(not p["correct"] for p in pred)))
  return record
 safeguards={}
 with common.job_lock():
  for ckpt in "EN":
   log("LOAD frozen "+ckpt)
   model=build();z=torch.load(OLD/f"models/{ckpt}.pt",map_location="cpu",weights_only=False)
   train=read(OLD/f"results/train-{ckpt}.json")
   assert z["arm"]==ckpt and z["step"]==96 and z["identity"]==prep["identity"]
   assert sha(OLD/f"models/{ckpt}.pt")==train["checkpoint_sha256"]
   model.restore(z["state"])
   assert common.tensor_hash(model.snapshot().items())==train["final_sha256"]
   assert model.frozen_hash()==train["frozen_sha256"]
   del z
   model.requires_grad_(False);model.eval()
   assert not any(p.requires_grad for p in model.parameters())
   assert not any(m.training for m in model.modules())
   before=common.tensor_hash(model.state_dict().items())
   anchor=evaluate(model,ckpt,ckpt+"O",legacy=True)
   old=read(OLD/f"results/eval-{ckpt}.json")["predictions"]
   assert [p["id"] for p in old]==[r["id"] for r in data]
   assert all(a["prediction"]==b["prediction"] for a,b in zip(anchor["predictions"],old)),"Legacy answers differ"
   anchor_max=max(abs(x-y) for a,b in zip(anchor["predictions"],old) for x,y in zip(a["probabilities"],b["probabilities"]))
   assert anchor_max<1e-5,("Legacy probability drift",ckpt,anchor_max)
   cells={key:evaluate(model,ckpt,key) for key in ("EO","NO","ES","NS")}
   diagonal=cells[ckpt+"O"]["predictions"]
   assert all(a["prediction"]==b["prediction"] for a,b in zip(diagonal,anchor["predictions"])),"Padding changes baseline answers"
   pad_max=max(abs(x-y) for a,b in zip(diagonal,anchor["predictions"]) for x,y in zip(a["probabilities"],b["probabilities"]))
   identical={}
   for scope in "OS":
    e=cells["E"+scope]["predictions"];n=cells["N"+scope]["predictions"]
    pairs=[(a,b) for a,b in zip(e,n) if a["owner_present"]]
    assert len(pairs)==256
    assert all(a["prediction"]==b["prediction"] and a["probabilities"]==b["probabilities"] for a,b in pairs),"Identical input changed output"
    identical[scope]=len(pairs)
   after=common.tensor_hash(model.state_dict().items())
   assert before==after
   assert all(p.grad is None for p in model.parameters())
   safeguards[ckpt]=dict(parameters_frozen=True,weights_unchanged=True,state_sha256=after,
    anchor_answer_match=512,anchor_max_probability_difference=anchor_max,
    shared_padding_answer_match=512,shared_padding_max_probability_difference=pad_max,
    identical_E_N_inputs_exact=identical)
   save(OUT/"safeguards.json",safeguards)
   del model,anchor,cells;gc.collect();torch.cuda.empty_cache()
 verify_ready()
 save(OUT/"inference-complete.json",dict(status="COMPLETE",factorial_predictions=4096,anchor_predictions=1024,
  optimizer_steps=0,old_files_unchanged=True,p21_unchanged=True,safeguards=safeguards,
  source_files=source_hashes(),inputs_sha256=sha(OUT/"inputs.jsonl")))
 state("INFERENCE_COMPLETE",factorial_predictions=4096,anchor_predictions=1024)
 log("INFERENCE COMPLETE; training steps=0; frozen files unchanged")
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("mode",choices=["prepare","run"]);a=ap.parse_args()
 try:(prepare if a.mode=="prepare" else run)()
 except BaseException as e:
  state("FAILED",error=repr(e));log(traceback.format_exc());raise
