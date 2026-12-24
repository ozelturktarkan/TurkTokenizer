from common import *
import argparse,ast,collections,copy,inspect,itertools,math
from evidence import *
def cpu():
 from tokenizers import Tokenizer
 from dataset import generate,normalize,event_signature
 from worker import training_order,lr_factor
 verify_data();contexts=read(BASE/"data/contexts.json");families=read(BASE/"data/families.json")
 cc={c["id"]:c for c in contexts};generated_families,generated_contexts=generate()
 assert digest(families)==digest(generated_families)  # JSON normalizes tuples to lists.
 assert [{k:v for k,v in c.items() if k not in ("evidence","native_and_evidence_seconds")} for c in contexts]==generated_contexts
 tokenizer=Tokenizer.from_file(str(MODEL/"tokenizer.json"))
 label_counts={};total=0;unknown_target=0;changed=0
 for split,count in (("train",512),("dev",128),("assessment",512)):
  rr=rows(split);assert len(rr)==count and len({r["id"] for r in rr})==count
  category_counts=collections.Counter(r["category"] for r in rr)
  assert category_counts==dict(owner_present=count//4,owner_absent=count//4,subject=count//2)
  labels={}
  for cat in category_counts:
   labels[cat]=dict(collections.Counter(r["target"] for r in rr if r["category"]==cat))
   assert len(set(labels[cat].values()))==1
  label_counts[split]=labels
  byfamily=collections.defaultdict(list)
  for r in rr:
   c=cc[r["context_id"]];e=c["events"][c["target_event"]]
   assert r["answer"]==(e[r["role"]] or "Belirtilmedi") and r["choices"][r["target"]]==r["answer"]
   assert len(set(x["verb"] for x in c["events"]))==2
   assert len({x["object"] for x in c["events"]})==3
   assert len({x["subject"] for x in c["events"]})==3
   assert r["evidence"]==c["evidence"]
   for atomrow in r["evidence"]:
    for field in ("predicate","subject","object","owner"):
     a=atomrow[field]
     if a:
      s=a["source"];sentence=c["events"][int(s["sentence_id"][1:])-1]["text"]
      assert sentence[s["start"]:s["end"]]==a["raw"]
   for arm in ARMS:
    prompt=render(r["context"],r["evidence"],r["question"],r["choices"],arm)
    assert prompt==r["prompts"][arm] and tokenizer.encode(prompt,add_special_tokens=False).ids==r["ids"][arm]
   # Same context evidence is independent of role, answers and option order.
   other=copy.deepcopy(r);other["target"]=(r["target"]+1)%4;other["answer"]="SENTINEL";other["question"]="SENTINEL"
   assert evidence_text(other["evidence"],"N")==evidence_text(r["evidence"],"N")
   assert r["prompts"]["E"].replace("açık sahip=—","açık sahip=açık sahip belirtilmemiş")==r["prompts"]["N"]
   x=corrupt(r["evidence"])
   for field in ("subject","owner","status"):
    assert collections.Counter(digest(v[field]) for v in x)==collections.Counter(digest(v[field]) for v in r["evidence"])
   assert [z["object"] for z in x]==[z["object"] for z in r["evidence"]]
   changed+=x!=r["evidence"]
   unknown_target+=r["evidence"][r["target_event_reference_only"]]["status"]==UNKNOWN
   byfamily[r["family_id"]].append(r);total+=1
  for ff in byfamily.values():
   assert len(ff)==8 and len({digest(r["choices"]) for r in ff})==1
   for role in ("owner","subject"):
    for present in (True,False):
     pair=[r for r in ff if r["role"]==role and r["owner_present"]==present]
     assert len(pair)==2 and len({r["answer"] for r in pair})==1
     assert len({r["target_event_reference_only"] for r in pair})==2
   own=[r for r in ff if r["role"]=="owner"]
   assert len({r["answer"] for r in own})==2
 # Null, incomplete generation, bad source span and invalid role must never become ABSENT.
 fixture=next(c for c in contexts if any(e["status"]==ABSENT for e in c["evidence"]))
 import sqlite3
 db=sqlite3.connect((BASE/"data/native-cache.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
 sentence=next(e["text"] for e in fixture["events"] if e["owner"] is None)
 b=read_binding=json.loads(db.execute("SELECT binding FROM cache WHERE text=?",(sentence,)).fetchone()[0]);db.close()
 assert clause(sentence,b,"C1")["status"]==ABSENT
 for key,value in (("status","INCOMPLETE"),("enumeration_complete",False),("candidate_generation_complete",False)):
  broken=copy.deepcopy(b);broken[key]=value
  r=clause(sentence,broken,"C1");assert r["status"]==UNKNOWN
  assert "açık sahip belirtilmemiş" not in evidence_text([r],"N")
 broken=copy.deepcopy(b);broken["tokens"][0]["end"]+=1;assert clause(sentence,broken,"C1")["status"]==UNKNOWN
 broken=copy.deepcopy(b);broken["conditional_role_answer"]["subject"]=999;assert clause(sentence,broken,"C1")["status"]==UNKNOWN
 assert list(inspect.signature(build_evidence).parameters)==["sentences","bindings"]
 assert list(inspect.signature(clause).parameters)==["text","binding","sid"]
 assert len(training_order(512))==96 and all(len(x)==16 for x in training_order(512))
 assert math.isclose(lr_factor(1),.2) and lr_factor(5)==1 and math.isclose(lr_factor(96),.1)
 # Access guards fail before imports/model loading when no request exists.
 from worker import train,evaluate
 env=os.environ.pop("P131_TRAIN_REQUEST",None)
 for fn in (train,evaluate):
  try:fn("P");raise RuntimeError("Authorization guard bypassed")
  except AssertionError as ex:assert "explicit" in str(ex)
 if env:os.environ["P131_TRAIN_REQUEST"]=env
 for p in (BASE/"scripts").glob("*.py"):compile(p.read_text(encoding="utf8"),str(p),"exec")
 save(BASE/"tests/cpu.json",dict(status="PASS",at=now(),rows_checked=total,labels=label_counts,
  unknown_target_rows=unknown_target,corrupted_tables_changed=changed,
  deterministic_generator=True,counterfactual_and_order_pairs=True,source_spans=True,
  complete_tokenization_reproduced=True,question_label_independence=True,absence_unknown_fault_injection=True,
  candidate_generation_unchanged=True,training_and_eval_guards=True,optimizer_steps=0,
  reference_status="AGENT_SYNTHETIC_DRAFT"))
 log("CPU/data checks PASS")
def report_math():
 from report import compare,metrics,decision,pair_metrics
 base=[]
 for family in range(64):
  for present in (True,False):
   for order in ("A","B"):
    for role in ("owner","subject"):
     base.append(dict(id=f"{family}:{present}:{order}:{role}",family_id=str(family),role=role,order=order,
      owner_present=present,category="subject" if role=="subject" else "owner_present" if present else "owner_absent",
      target=int(present) if role=="owner" else 2))
 def make(correct):
  return [{**p,"correct":correct(p),"prediction":p["target"] if correct(p) else (p["target"]+1)%4} for p in base]
 positive=dict(N=make(lambda p:True),E=make(lambda p:p["category"]!="owner_absent"),
   X=make(lambda p:False),P=make(lambda p:False))
 cmp={"N-E_absent":compare(positive,"E","owner_absent"),"N-X_macro":compare(positive,"X")}
 assert all(c["delta"]==1 and c["ci"]==[1.,1.] for c in cmp.values())
 assert decision({a:metrics(p) for a,p in positive.items()},cmp)["advance_signal"]
 equal={a:make(lambda p:True) for a in ARMS}
 zero=compare(equal,"E","owner_absent");assert zero["delta"]==0 and zero["ci"]==[0.,0.]
 negative={**positive,"N":make(lambda p:False),"X":make(lambda p:True)}
 assert compare(negative,"X")["delta"]==-1
 pm=pair_metrics(equal["N"]);assert pm["owner_counterfactual"]==dict(pairs=128,joint_correct=1.)
 assert all(x["pairs"]==128 and x["same_wrong_answer"]==0 for x in pm["order"].values())
 # Guard detects a beneficial macro with a large explicit-owner regression.
 mm={a:dict(macro=.5,owner_present=.9,owner_absent=.5,subject=.5) for a in ARMS}
 mm["N"]=dict(macro=.8,owner_present=.6,owner_absent=1.,subject=.8)
 assert not decision(mm,cmp)["advance_signal"]
 save(BASE/"tests/report.json",dict(status="PASS",at=now(),positive_negative_zero=True,family_cluster_resampling=True,
  pair_denominators=128,regression_guard=True,optimizer_steps=0))
 log("REPORT math PASS")
def gpu():
 import torch,time
 from model import build,batch
 versions();torch.set_num_threads(4);torch.set_num_interop_threads(2)
 torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 # Hard tripwires: no backward or optimizer creation is allowed in this check.
 def forbidden(*args,**kwargs):raise RuntimeError("Training is forbidden during --check")
 torch.Tensor.backward=forbidden;torch.autograd.backward=forbidden;torch.optim.AdamW=forbidden
 verify_data();train_rows=rows("train")
 fixtures=[max((r for r in train_rows if r["category"]==cat),key=lambda r:max(map(len,r["ids"].values()))) for cat in ("owner_present","owner_absent")]
 model=build();model.eval()
 frozen=model.frozen_hash();initial=tensor_hash(model.snapshot().items())
 torch.cuda.reset_peak_memory_stats();timings={};outputs={}
 with torch.inference_mode():
  for a in ARMS:
   b=batch(fixtures,a,"cuda");tick=time.perf_counter();out=model(b);torch.cuda.synchronize()
   assert out.shape==(2,4) and torch.isfinite(out).all()
   timings[a]=time.perf_counter()-tick;outputs[a]=out.cpu().tolist()
  b=batch(fixtures,"N","cuda");original=model(b)
  b["labels"]=(b["labels"]+1)%4;assert torch.equal(original,model(b))
  extra={**b,"ids":torch.nn.functional.pad(b["ids"],(0,8),value=151643),
         "mask":torch.nn.functional.pad(b["mask"],(0,8),value=False)}
  assert torch.allclose(original,model(extra),atol=.125,rtol=.01)
  path=BASE/"tests/initial-state.pt";torch.save(model.snapshot(),path)
  model.restore(torch.load(path,map_location="cpu",weights_only=True));assert torch.equal(original,model(b))
 assert initial==tensor_hash(model.snapshot().items()) and frozen==model.frozen_hash()
 assert all(p.grad is None for p in model.parameters())
 save(BASE/"tests/gpu.json",dict(status="PASS",at=now(),versions=versions(),fixture_source="Longest TRAIN owner-present and owner-absent prompts only",
  parameters=model.counts(),initial_trainable_sha256=initial,frozen_sha256=frozen,
  no_backward_or_optimizer_allowed=True,optimizer_steps=0,all_parameters_unchanged=True,
  labels_not_input=True,masked_padding_checked=True,initial_state_roundtrip=True,
  arm_forward_seconds=timings,peak_cuda_allocated=torch.cuda.max_memory_allocated(),
  assessment_predictions_generated=False,training_path_optimizer_resume_not_executed=True))
 log("GPU forward-only PASS")
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--gpu",action="store_true");a=p.parse_args()
 if a.gpu:gpu()
 else:cpu();report_math()
