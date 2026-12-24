import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p73_support import *
import itertools,random,time,copy
def compile_core():
 old=verify_old()
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a23_v1.exe")]
 paths=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*.py")),*sorted((BASE/"data").glob("*"))]
 m=read(P72/"summary.json")
 write(BASE/"protocol-v1.json",dict(stage="P73",files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},
  prior_receipts={s:sha(b/"release-receipt.json") for s,b in [("P70",P70),("P71",P71),("P72",P72)]},protected_files=old,
  a1_contract_id=m["a1_contract_id"],a2_model_sha256=m["a2_model_sha256"],a3_manifest_sha256=m["a3_manifest_sha256"],
  raw_weights_sha256=sha(P71/"data/weights-f32.bin"),python=sys.version,rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True),
  compiler_arguments=args,ucrt_sha256=sha(Path("C:/Windows/System32/ucrtbase.dll")),python_math_sha256=sha(Path(sys.base_prefix)/"python311.dll"),python_math_origin=math.__spec__.origin,
  criteria="Exact native table payloads, math float64 bits, Unicode all-uppercase; synthetic ties/duplicates/name veto and every A2 early exit; 2084 existing development/regression documents, full candidate/score/decision/result/ID/UTF8 equivalence and all A2 float64 features/logits/risks.",
  scope="Native A3+A2 component. Python still supplies frozen A1 candidates and codec encodability, boundaries and encoding. Do not label component RSS as full tokenizer RSS.",
  closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,no_working_set_trim=True))
 with (BASE/"logs/compile-v1.log").open("x",encoding="utf8") as f:
  r=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 assert r.returncode==0,"preserved logs/compile-v1.log"
 write(BASE/"binary-v1.json",dict(sha256=sha(BASE/"bin/a23_v1.exe")))
 print("COMPILE PASS",flush=True)
def math_cases():
 rng=random.Random(73)
 for x in [-740.,-700.,-100.,-1.,-0.,0.,1e-300,1e-20,1e-10,0.01,0.1,0.5,1.,2.,10.,100.,700.]:
  yield [x,max(abs(x),1e-300),x if x>-1 else -0.999999999999]
 for n in range(10001):yield [-float(n%741),float(n+1),float(n)]
 for _ in range(5000):yield [rng.uniform(-740,700),10.**rng.uniform(-300,300),rng.uniform(-0.99999,1000.)]
def basics():
 c=Client();frequencies=read(SOURCE/"results_architecture_p21/full-frequencies.json");counts={}
 for kind in ("words","paths"):
  keys=sorted(frequencies[kind]);iterator=iter(keys)
  while batch:=list(itertools.islice(iterator,128)):
   actual=c.lookup(batch,kind)
   for key,a in zip(batch,actual):assert a==payload(frequencies[kind][key],kind),(kind,key)
  batch=["","P73_NONEXISTENT_KEY_\0","İ\U0001f600"]
  for key,a in zip(batch,c.lookup(batch,kind)):
   expected=payload(frequencies[kind][key],kind) if key in frequencies[kind] else None
   assert a==expected,(kind,key)
  counts[kind]=len(keys);print("TABLE PASS",kind,len(keys),flush=True)
 phases=[dict(phase="tables",memory=c.checkpoint())]
 cases=list(math_cases());write(BASE/"data/math-cases-v1.json",cases)
 for at in range(0,len(cases),128):
  batch=cases[at:at+128];c.send(uint(5)+uint(len(batch))+b"".join(double(v) for xs in batch for v in xs))
  for xs in batch:
   actual=[c.f64(),c.f64(),c.f64()];expected=[math.exp(xs[0]),math.log(xs[1]),math.log1p(xs[2])]
   identical(actual,expected,"math:"+repr(xs))
 print("MATH PASS",len(cases)*3,flush=True);phases.append(dict(phase="math",memory=c.checkpoint()))
 def strings():
  for cp in range(0x110000):
   if 0xD800<=cp<=0xDFFF:continue
   char=chr(cp);yield char;yield "A"+char+"1"
  yield "";yield "Iİıi";yield "İSTANBUL";yield "ǅ";yield "Ⅰ";yield "\U0001d400"
 count=0;it=iter(strings())
 while batch:=list(itertools.islice(it,256)):
  c.send(uint(6)+uint(len(batch))+b"".join(packed(s) for s in batch))
  for s in batch:assert bool(c.u32())==s.isupper(),repr(s)
  count+=len(batch)
 print("UPPER PASS",count,flush=True)
 write(BASE/"results/basics-v1.json",dict(status="PASS",table_records=counts,math_triplets=len(cases),math_values=3*len(cases),uppercase_cases=count,checkpoints=phases,memory=c.close()))
def install(m,c):
 ranker=m._engine.ranker;gate=m._engine.gate
 old_choose=ranker.choose;old_gate=gate.decide
 gate_scope=m._p68_scopes[2]
 counter=dict(rank_decisions=0,gate_decisions=0,a2_feature_values=0,a2_logits=0)
 def choose(words,index,paths,codec=None):
  reference=old_choose(words,index,paths,codec);old_scores=dict(ranker._evidence_scores) if reference is not None else {}
  actual,scores=c.rank(words,index,paths,codec)
  identical(actual,reference,"A3 decision");identical(scores,old_scores,"A3 scores")
  ranker._evidence_scores=scores;counter["rank_decisions"]+=1
  return actual
 def decide(raw,d,complete,can_encode):
  expected=old_gate(raw,d,complete,can_encode);actual,details=c.gate(raw,d,complete,can_encode)
  identical(actual,expected,"A2 decision")
  if details is not None:
   baseline=gate_scope["baseline_features"](raw,d,gate.frequencies)
   evidence=gate_scope["evidence_features"](raw,d,gate.frequencies)
   z=gate_scope["model_logit"](raw,d,gate.frequencies,gate.model)
   identical(details["baseline"],baseline,"A2 baseline");identical(details["evidence"],evidence,"A2 evidence");identical(details["logit"],z,"A2 logit")
   counter["a2_feature_values"]+=len(baseline)+len(evidence);counter["a2_logits"]+=1
  counter["gate_decisions"]+=1
  return actual
 ranker.choose=choose;gate.decide=decide
 def restore():ranker.choose=old_choose;gate.decide=old_gate
 return restore,counter
def synthetic(c,m):
 from path_ranker_p21 import Ranker
 def path(root="ev",pos="NOUN",events=(),final="NOUN",surface="ev",provenance=None,lexeme="SYNTHETIC"):
  p=dict(key=json.dumps([root,pos,list(events),final],ensure_ascii=False,separators=(",",":")),root=root,root_pos=pos,events=list(events),final_pos=final,
   parts=[dict(surface=surface)],registry_analysis=dict(lexeme_id=lexeme))
  if provenance:p["name_reading_provenance"]=provenance
  return p
 reference=object.__new__(Ranker);count=0;rng=random.Random(73)
 def probe(words,paths,scores):
  nonlocal count
  clean=[tuple(struct.unpack("<f",f32(v))[0] for v in s) for s in scores]
  def score(words,index,ordered):
   # Duplicate physical paths are selected by the frozen choose method first.
   triplets={p["key"]:clean[next(j for j,q in enumerate(paths) if q is p)] for p in ordered}
   reference._evidence_scores=triplets;return [triplets[p["key"]][0] for p in ordered]
  reference.score=score
  expected=Ranker.choose(reference,words,0,paths,None);actual,got=c.rank(words,0,paths,None,clean)
  identical(actual,expected,"synthetic rank")
  identical(got,reference._evidence_scores if expected is not None else {},"synthetic score")
  count+=1;return actual
 base=[path(),path("ev",events=[["CASE_LOC","-"]]),path("ev",events=[["CASE_ACC","-"]]),path("Ev","PROPN",final="PROPN")]
 for n in (0,1,2,4):
  probe(["ev"],base[:n],[(0.,0.,0.)]*n)
 for _ in range(200):
  order=list(range(4));rng.shuffle(order);paths=[base[j] for j in order]
  score=[tuple(rng.choice([-80.,-20.,-1.,-0.,0.,1.,20.,80.]) for _ in range(3)) for p in paths]
  probe(["ev"],paths,score)
 duplicate=copy.deepcopy(base[0]);duplicate["parts"]=[dict(surface="zz")]
 probe(["ev"],[base[0],duplicate,base[1]],[(1.,2.,3.),(1.,2.,3.),(0.,1.,2.)])
 chosen=path("el","NOUN",surface="El",provenance={"kind":"INFLECTED_TITLE"})
 literal=path("Elif","PROPN",final="PROPN",surface="Elif",lexeme="SYNTHETIC_NAME")
 named=probe(["Elif'in"],[chosen,literal],[(10.,5.,5.),(0.,0.,0.)]);assert named["known_name_ambiguity"]["veto"]
 for raw in ["Elif'in","Elif’in","Elif","Elif''in","Elif'in'"]:
  probe([raw],[chosen,literal],[(10.,5.,5.),(0.,0.,0.)])
 # Early-exit ordering and missing/veto metadata; model coefficients stay fixed.
 d=probe(["ev"],base,[(5.,3.,2.),(1.,1.,0.),(0.,0.,0.),(-1.,0.,-1.)]);gate=m._engine.gate
 branch_count=0
 for present in (False,True):
  for complete in (False,True):
   for enc in (False,True):
    for safety in (None,{"veto":False},{"veto":True}):
     for ev in (None,d["context_evidence"]):
      candidate=copy.deepcopy(d) if present else None
      if candidate is not None:
       candidate["known_name_ambiguity"]=safety;candidate["context_evidence"]=ev
      expected=gate.decide("ev",candidate,complete,enc);actual,_=c.gate("ev",candidate,complete,enc)
      identical(actual,expected,"gate branch");branch_count+=1
 return dict(rank_cases=count,gate_branch_cases=branch_count)
def pilot():
 from p60_support import CASES,object_digest
 import optimized_p68
 m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client()
 special=synthetic(c,m);restore,counter=install(m,c);rows=[]
 for text,e in zip(CASES,read(P71/"results/reference-cases.json")):
  r=m.analyze_sentence(text);assert object_digest(r)==e["result_sha256"] and m.decode(r["input_ids"])==text
  rows.append(dict(text=text,result_sha256=object_digest(r)))
 restore();assert m.verify_integrity();m.close()
 write(BASE/"results/pilot-v1.json",dict(status="PASS",synthetic=special,cases=rows,counters=counter,memory=c.close()))
 print("PILOT PASS",special,counter,flush=True)
def regression():
 from p60_support import corpus,reference_rows,Trace,object_digest
 import optimized_p68
 docs=corpus();expected=reference_rows();m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client()
 restore,counter=install(m,c);analyzer=m._engine.analyzer;ranker=m._engine.ranker;old_candidates=analyzer.candidates;old_choose=ranker.choose;t=Trace(m)
 calls=0;start=time.perf_counter();checkpoints=[]
 with (BASE/"results/regression-v1.jsonl").open("x",encoding="utf8") as f:
  for i,d in enumerate(docs,1):
   t.reset();r=m.analyze_sentence(d["text"]);e=expected[d["id"]]
   assert r["input_ids"]==d["expected"] and m.decode(r["input_ids"]).encode("utf8")==d["text"].encode("utf8")
   result_sha=object_digest(r);trace_sha=object_digest(t.rows)
   assert result_sha==e["result_sha256"] and trace_sha==e["candidate_scores_sha256"],d["id"]
   assert len(t.rows)==e["occurrences"];calls+=len(t.rows)
   f.write(json.dumps(dict(id=d["id"],result_sha256=result_sha,candidate_scores_sha256=trace_sha,occurrences=len(t.rows),native_calls=dict(c.calls),ids_equal=True,utf8_equal=True))+"\n")
   if i%100==0 or i==len(docs):
    f.flush();mem=c.checkpoint();checkpoints.append(dict(documents=i,memory=mem))
    print("REGRESSION",i,"candidate calls",calls,"native vectors",c.calls["rank_vectors"],"RSS",round(mem["rss_bytes"]/2**20,3),flush=True)
 assert calls==67594 and c.calls["rank_vectors"]==193977
 analyzer.candidates=old_candidates;ranker.choose=old_choose;restore();assert m.verify_integrity();m.close()
 write(BASE/"results/regression-v1.json",dict(status="PASS",documents=len(docs),candidate_calls=calls,counters=counter,checkpoints=checkpoints,memory=c.close(),
  validation_seconds=time.perf_counter()-start,not_a_speed_benchmark=True,all_outputs_exact=True,closed_test_used=False))
 print("REGRESSION PASS",calls,flush=True)
if __name__=="__main__":
 mode=sys.argv[1]
 if mode=="compile":compile_core()
 else:
  verify_protocol();assert sha(BASE/"bin/a23_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
  try:globals()[mode]()
  except BaseException as e:
   target=BASE/"results"/(mode+"-failure-v1.json")
   if not target.exists():write(target,dict(status="FAIL",error=repr(e)))
   raise
