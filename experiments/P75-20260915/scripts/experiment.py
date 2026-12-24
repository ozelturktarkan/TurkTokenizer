import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p75_support import *
from bridge import install
import itertools,random,time,re,unicodedata
def compile_core():
 old=verify_old();inherited=[]
 for q in sorted((P74/"src").glob("*.rs")):
  if q.name=="main.rs":continue
  assert q.read_bytes()==(BASE/"src"/q.name).read_bytes(),q.name;inherited.append(q.name)
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a23_plan_v1.exe")]
 shared=[P71/"data/weights-f32.bin",P73/"data/words.bin",P73/"data/paths.bin",P74/"data/lookup.bin",P74/"data/surfaces.bin"]
 paths=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*.py")),*sorted((BASE/"data").glob("*"))]
 m=read(P74/"summary.json")
 write(BASE/"protocol-v1.json",dict(stage="P75",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
  shared_files_sha256={q.relative_to(BASE.parent).as_posix():sha(q) for q in shared},
  prior_receipts={s:sha(b/"release-receipt.json") for s,b in [("P70",P70),("P71",P71),("P72",P72),("P73",P73),("P74",P74)]},protected_files=old,
  a1_contract_id=m["a1_contract_id"],a2_model_sha256=m["a2_model_sha256"],a3_manifest_sha256=m["a3_manifest_sha256"],
  raw_weights_sha256=sha(P71/"data/weights-f32.bin"),python=sys.version,rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True),
  compiler_arguments=args,inherited_modules_unchanged=inherited,
  ucrt_sha256=sha(Path("C:/Windows/System32/ucrtbase.dll")),python_math_sha256=sha(Path(sys.base_prefix)/"python311.dll"),
  criteria="Unicode14 scalar properties; protected span and regex-equivalent segmentation edge cases,property-boundary contexts and seeded random cases; long/dense plans; complete P19 units/groups/raw offsets,streamed P20 boundary records;2084 regression result/candidate/all-score/decision/ID/UTF8 equivalence using native plans.",
  scope="Native A3+A2+codec+P19 raw plans/protected regions/default segmentation+P20 boundaries. Python A1,physical-path preference JSON,output objects/type adapter,reference verifier remain outside. Not full tokenizer RSS.",
  closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,no_working_set_trim=True))
 with (BASE/"logs/compile-v1.log").open("x",encoding="utf8") as f:
  result=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 assert result.returncode==0,"preserved logs/compile-v1.log"
 write(BASE/"binary-v1.json",dict(sha256=sha(BASE/"bin/a23_plan_v1.exe")))
 print("COMPILE PASS",flush=True)
def batches(it,n=32):
 it=iter(it)
 while b:=list(itertools.islice(it,n)):yield b
def props(c):
 word=re.compile(r"\w");decimal=re.compile(r"\d");url=[re.compile(x,re.I) for x in "htpsw"]
 count=0;digest=hashlib.sha256()
 for cps in batches((cp for cp in range(0x110000) if not 0xD800<=cp<=0xDFFF),512):
  c.send(uint(19)+uint(len(cps))+b"".join(uint(cp) for cp in cps))
  for cp in cps:
   ch=chr(cp);v=c.u32();expected=int(ch=="_" or unicodedata.category(ch)[0] in "LNM")
   expected|=bool(word.fullmatch(ch))*2|bool(decimal.fullmatch(ch))*4|ch.isdigit()*8|ch.islower()*16|ch.isupper()*32
   for j,p in enumerate(url):expected|=bool(p.fullmatch(ch))<<(6+j)
   assert v==expected,(cp,v,expected);digest.update(uint(cp)+uint(v));count+=1
 return dict(scalars=count,sha256=digest.hexdigest())
def shape(plan):
 return dict(text=plan.text,units=[(u.start,u.end,u.kind,u.group,u.index) for u in plan.units],groups=plan.groups)
def outcome(fn):
 try:return ("OK",fn())
 except (TypeError,ValueError,UnicodeEncodeError) as e:return (type(e).__name__,str(e))
def basics():
 from cases import edge_cases,property_context_cases,random_cases,stress_cases
 from context_p21 import prepare_text
 from s06e_r4bpe import protected_spans
 from segmentation_s02 import spans
 from boundary_p21 import boundaries
 from p60_support import object_digest
 c=Client();current=None;phases=[];counts={};hashes={}
 try:
  properties=props(c);print("PROPERTIES PASS",properties["scalars"],flush=True)
  phases.append(dict(phase="properties",memory=c.checkpoint()))
  source=(BASE/"src/raw_props_data.rs").read_text(encoding="utf8")
  ranges=[tuple(map(int,match)) for match in re.findall(r"\((\d+),(\d+),(\d+)\)",source)]
  assert len(ranges)==read(BASE/"data/build.json")["property_ranges"]
  def check_batch(batch,phase):
   nonlocal current
   plans=c.plans(batch);seg=c.segment(batch)
   for text,row,actual_seg in zip(batch,plans,seg):
    current=dict(phase=phase,text=text)
    expected=prepare_text(text);actual=row["plan"]
    identical(shape(actual),shape(expected),"P19 plan")
    identical(row["protected"],protected_spans(text),"protected")
    identical(row["boundary"],boundaries(expected),"P20 boundary")
    identical(actual_seg,[(s.start,s.end,s.kind) for s in spans(text)],"segmentation")
    payload=dict(plan=shape(actual),protected=row["protected"],boundary=row["boundary"],segmentation=actual_seg)
    hashes[phase].update(bytes.fromhex(object_digest(payload)));counts[phase]+=1
  for phase,iterator in [("exhaustive_and_edges",edge_cases()),("unicode_contexts",property_context_cases(ranges)),("seeded_random",random_cases())]:
   counts[phase]=0;hashes[phase]=hashlib.sha256()
   for batch in batches(iterator):
    check_batch(batch,phase)
    if counts[phase]%10000<32:print("RAW CHECK",phase,counts[phase],flush=True)
   phases.append(dict(phase=phase,memory=c.checkpoint()))
   print("RAW PASS",phase,counts[phase],flush=True)
  # Optional abbreviation parameter is tested independently; P19 uses the frozen empty default.
  custom=["Dr","dr","A","İ","ev","ev_","Türkçe-İngilizce","²","\u0307",""]
  texts=["Dr. geldi","dr. ev","A. B.","İ. ev","ev. ev_.","Türkçe-İngilizce.","². \u0307.","A.B.","ev_."]
  actual=c.segment(texts,custom)
  for text,rows in zip(texts,actual):
   current=dict(phase="custom_abbreviations",text=text)
   identical(rows,[(s.start,s.end,s.kind) for s in spans(text,frozenset(custom))],"custom abbreviations")
  counts["custom_abbreviations"]=len(texts)
  # Direct protected-only command cannot hide differences behind P19 group assembly.
  direct=[chr(96)*5+"a"+chr(96)*2,chr(96)*3+"a"+chr(96)*3+"\n"+chr(96)*3,"a"*129,"http://x","",chr(96)+"a"+chr(96)*2+"b"+chr(96)]
  actual=c.protected(direct)
  for text,rows in zip(direct,actual):identical(rows,protected_spans(text),"direct protected")
  counts["direct_protected"]=len(direct)
  counts["stress"]=0;hashes["stress"]=hashlib.sha256();stress=[]
  for text in stress_cases():
   check_batch([text],"stress");stress.append(dict(characters=len(text),utf8_bytes=len(text.encode("utf8")),memory=c.checkpoint()))
  print("STRESS PASS",counts["stress"],"peak",max(q["memory"]["peak_rss_bytes"] for q in stress)/2**20,flush=True)
  invalid=[]
  for text in [None,1,b"ev",["ev"],"\ud800","\udfff","a\ud800b"]:
   a=outcome(lambda:c.plans([text]));b=outcome(lambda:prepare_text(text))
   identical(a,b,"invalid P19 input");invalid.append(dict(input_repr=repr(text),outcome=a))
  current=None
  write(BASE/"results/basics-v1.json",dict(status="PASS",properties=properties,case_counts=counts,
   case_hashes={k:h.hexdigest() for k,h in hashes.items()},checkpoints=phases,stress=stress,invalid_inputs=invalid,memory=c.close()))
  print("BASICS PASS",counts,flush=True)
 except BaseException as e:
  failure=dict(status="FAIL",error=repr(e),current=current,case_counts=counts)
  if c.process.poll() is None:
   try:failure["memory"]=c.close()
   except BaseException as closing:failure["close_error"]=repr(closing)
  write(BASE/"results/basics-detail-failure-v1.json",failure)
  raise

def pilot():
 from p60_support import CASES,object_digest
 import optimized_p68
 m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client()
 restore,counter=install(m,c);rows=[]
 for text,e in zip(CASES,read(P71/"results/reference-cases.json")):
  r=m.analyze_sentence(text);assert object_digest(r)==e["result_sha256"] and m.decode(r["input_ids"])==text
  rows.append(dict(text=text,result_sha256=object_digest(r)))
 restore();assert m.verify_integrity();m.close()
 write(BASE/"results/pilot-v1.json",dict(status="PASS",cases=rows,counters=counter,memory=c.close()))
 print("PILOT PASS",counter,flush=True)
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
  verify_protocol();assert sha(BASE/"bin/a23_plan_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
  try:globals()[mode]()
  except BaseException as e:
   target=BASE/"results"/(mode+"-failure-v1.json")
   if not target.exists():write(target,dict(status="FAIL",error=repr(e)))
   raise
