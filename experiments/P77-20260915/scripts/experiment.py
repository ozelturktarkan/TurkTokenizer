import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p77_support import *
from bridge import install
import itertools,random,time,sqlite3,pickle

def batches(xs,n=64):
 it=iter(xs)
 while b:=list(itertools.islice(it,n)):yield b

def compile_core():
 old=verify_old();inherited=[]
 for q in sorted((P76/"src-v2").glob("*.rs")):
  if q.name=="main.rs":continue
  assert q.read_bytes()==(BASE/"src"/q.name).read_bytes();inherited.append(q.name)
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a1_surface_v1.exe")]
 shared=[P71/"data/weights-f32.bin",P73/"data/words.bin",P73/"data/paths.bin",P74/"data/lookup.bin",P74/"data/surfaces.bin",P75/"data/kinds.json",*sorted((P76/"data").glob("*.bin"))]
 paths=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*.py")),*sorted((BASE/"data").glob("*"))]
 m=read(P76/"summary.json")
 write(BASE/"protocol-v1.json",dict(stage="P77-v1",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
  shared_files_sha256={q.relative_to(BASE.parent).as_posix():sha(q) for q in shared},
  prior_receipts={f"P{i}":sha(BASE.parent/f"P{i}-20260915/release-receipt.json") for i in range(70,77)},protected_files=old,
  a1_contract_id=m["a1_contract_id"],a2_model_sha256=m["a2_model_sha256"],a3_manifest_sha256=m["a3_manifest_sha256"],
  raw_weights_sha256=sha(P71/"data/weights-f32.bin"),python=sys.version,
  rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)),
  compiler_arguments=args,inherited_modules_unchanged=inherited,
  ucrt_sha256=sha(Path("C:/Windows/System32/ucrtbase.dll")),python_math_sha256=sha(Path(sys.base_prefix)/"python311.dll"),
  criteria="All 118668 full lexical values initial states/classes; phase/pos/attribute class matrix; every active row/mid with representative root/zero-copula/imperative/derived/negative states; all exact lexical licenses and negative controls; prefix branches; phonetic/circumflex controls; 12 pilot and 2084 full regression output/candidate/all scores/decision/ID/UTF8; full raw analysis including visited_nodes/search_complete; same-process warm stress.",
  scope="Native A1 initial state, ordered classes, changed stem and prefix viability plus prior P76 components. Python transitions/context/DFS/projection/replay and result assembly remain. Not full tokenizer memory.",
  scheduling="Compute pure Python transitions up to32 row/mid options ahead per popped state. Native batches return changed stem, prefix viability and next classes only on viable prefixes. Preserve DFS push order, seen/budget and returned values. Independent original raw analyses verify traversal counts and completion.",
  closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,no_working_set_trim=True))
 with (BASE/"logs/compile-v1.log").open("x",encoding="utf8") as f:
  result=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 assert result.returncode==0,"preserved logs/compile-v1.log"
 write(BASE/"binary-v1.json",dict(sha256=sha(BASE/"bin/a1_surface_v1.exe")))
 print("COMPILE PASS",flush=True)

def basics():
 from r5.lexicon import Lexeme,phonetic,last_vowel,harmonic_i
 from r5.engine import Node
 from dataclasses import replace
 from p77_data import lex_blob
 p,maps=oracle();c=Client();counts={};checkpoints=[];start=time.perf_counter()
 es={lex_blob(e):e for e in p.lexicon.entries}
 for entries in p.bound_seeds.values():
  for e in entries:es[lex_blob(e)]=e
 assert len(es)==read(P76/"data/build.json")["distinct_full_lexeme_values"]
 for batch in batches(es.values()):
  for e,(node,classes) in zip(batch,c.initial(batch)):
   identical(node,p._initial(e),"all initial nodes");identical(classes,p._classes(node,e),"all initial classes")
 counts["initial_all_lexemes"]=len(es);print("INITIAL PASS",len(es),flush=True)
 # Attribute precedence and fixed special phases, including compound ID override.
 syn=[]
 for pos in ["LEXICAL_BASE","VERB","NOUN","PROPN","PRON","NOMINALIZED","ADJ","NUM","ADV","ADP","OTHER"]:
  for bits in range(16):
   syn.append(Lexeme("P77:SYNTH","ev","ev",pos,frozenset(a for i,a in enumerate(["R1Question","R1NegativeCopula","R1BoundPossessiveRoot","P9CompoundStem"]) if bits>>i&1),"ev",0))
 syn += [replace(e,id=next(iter(p.compounds))) for e in syn]
 for batch in batches(syn):
  for e,(n,cs) in zip(batch,c.initial(batch)):identical(n,p._initial(e));identical(cs,p._classes(n,e))
 counts["initial_synthetic"]=len(syn)
 phases=["COMPOUND_BASE","COMPOUND_NUM","QUESTION","NEGATIVE_COPULA","POSTPOSITION","BOUND_POSS","BOUND","V","TAM","AGR","COP","END","N","NUM","POSS","CASE","UNKNOWN"]
 mids=[(),("AGR_3_SING",),("TAM_AOR","AGR_3_SING"),("TAM_EVID","AGR_3_SING"),("TAM_PROG1","AGR_3_SING")]
 class_inputs=((Node(stem,np,phase,ids=("synthetic",) if ids else (),mids=ms),Lexeme("P77:CLASS",lemma,stem,ep,frozenset(),stem,0,sec))
  for phase,np,ids,ms,(lemma,stem,ep,sec) in itertools.product(phases,["VERB","NOUN"],[False,True],mids,
   [("az","az","ADV",""),("ev","ev","NOUN",""),("gel","gel","VERB",""),("dün","dün","NOUN",""),("ileri","ileri","NOUN",""),("vakit","vakit","NOUN","Time")]))
 counts["class_matrix"]=0
 for batch in batches(class_inputs):
  for (n,e),actual in zip(batch,c.classes(batch)):identical(actual,p._classes(n,e));counts["class_matrix"]+=1
 checkpoints.append(dict(phase="initial_and_classes",memory=c.checkpoint()));print("CLASS PASS",counts["class_matrix"],flush=True)
 # Every row reachable from the frozen by_class map; input state variations are helper branch tests,
 # not claims that every cross-product item is a grammatical path.
 rows={r["id"]:r for rs in p.by_class.values() for r in rs}
 steps=[(r,mid,[]) for r in rows.values() for mid in r["morpheme_ids"]]
 names={"de","ye","ben","sen","o","bu","şu","su","küçük","minik","dar","genç","az","bir","renk","ağız","hak","et","git","ara","söyle","gel","ev","kitap"}
 entries=[];keys=set()
 for e in es.values():
  key=(e.stem,e.pos,e.attrs)
  if e.stem in names and key not in keys:entries.append(e);keys.add(key)
 for stem in ["renk","ağız","hak","kitap"]:
  for bits in range(8):
   entries.append(Lexeme("P77:ATTR",stem,stem,"NOUN",frozenset(a for i,a in enumerate(["LastVowelDrop","Voicing","Doubling"]) if bits>>i&1),stem,0))
 count=0;rule_counts={};prefixes=[]
 for e in entries:
  root=p._initial(e)
  nodes=[root,replace(root,ids=("zero",),mids=("COP_PRESENT",)),replace(root,pos="VERB",phase="TAM",ids=("imp",),mids=("TAM_IMP",)),
         replace(root,surface=e.stem+"la",pos="VERB",phase="V",ids=("derived",),mids=("DERIVED",)),
         replace(root,surface=e.stem+"ma",pos="VERB",phase="V",ids=("neg",),mids=("POLARITY_NEG",))]
  for n in nodes:
   for batch in batches(steps,32):
    actual=c.steps(n,e,"P77_REJECT",batch)
    for (r,mid,_),(stem,trace,ok,cs) in zip(batch,actual):
     expected=p._changed_stem(n,e,r,mid);identical((stem,trace),expected,repr((e,n,r["id"],mid)))
     surface=stem+r["surface"];identical(ok,p._prefix_ok(n,e,r,mid,surface,"P77_REJECT"));assert not cs
     count+=1
     for rule in trace:rule_counts[rule]=rule_counts.get(rule,0)+1
     if trace or mid in {"TAM_IMP","COP_PRESENT"}:
      prefixes.append((n,e,r,mid,surface,surface+"x"))
      prefixes.append((n,e,r,mid,surface,"!"+surface))
  if len(prefixes)>2048:
   for batch in batches(prefixes):
    for q,v in zip(batch,c.prefix(batch)):identical(v,p._prefix_ok(*q))
   counts["prefix_controls"]=counts.get("prefix_controls",0)+len(prefixes);prefixes=[]
 counts.update(surface_cross_product=count,active_rows=len(rows),active_row_mids=len(steps),surface_entries=len(entries),rule_traces=rule_counts)
 print("SURFACE CROSS PRODUCT PASS",count,flush=True)
 # All frozen exact-license pairs plus one suffix/base miss; native output used as stem and class input.
 license_count=next_count=0
 for rid,pairs in list(p.licenses.items()):
  for base,out in pairs:
   r=p.rows[rid]
   if r["surface"] is None:continue
   assert out==base+r["surface"]
   e=Lexeme("P77:LICENSE",base,base,"LEXICAL_BASE",frozenset({"Voicing","Doubling","LastVowelDrop"}),base,0)
   for b in [base,base+"p"]:
    n=Node(b,"LEXICAL_BASE","BOUND")
    for mid in r["morpheme_ids"]:
     target=out if b==base else "P77_REJECT"
     outputs=[("NOUN","N"),("VERB","AGR"),("NOUN","CASE")]
     stem,trace,ok,cs=c.steps(n,e,target,[(r,mid,outputs)])[0]
     identical((stem,trace),p._changed_stem(n,e,r,mid));surface=stem+r["surface"]
     identical(ok,p._prefix_ok(n,e,r,mid,surface,target))
     for (pos,phase),classes in zip(outputs,cs):
      nn=replace(n,surface=surface,pos=pos,phase=phase,ids=(r["id"],),mids=(mid,))
      identical(classes,p._classes(nn,e));next_count+=1
     license_count+=1
 counts["licensed_and_control_steps"]=license_count;counts["viable_next_classes"]=next_count
 # Prefix fallback branches need an already proposed surface that does not prefix the target.
 for stem,pos,attrs,surface,target,mid in [
  ("et","VERB",{"Voicing"},"et","edin","TAM_IMP"),("git","VERB",{"Voicing"},"git","gidin","TAM_IMP"),
  ("kitap","NOUN",{"Voicing"},"kitap","kitabım","COP_PRESENT"),("ye","VERB",set(),"ye","yiyin","TAM_IMP"),
  ("ev","NOUN",set(),"evle","evliyor","DERIVED"),("a","NOUN",set(),"a","ı yor","DERIVED")]:
  e=Lexeme("P77:PREFIX",stem,stem,pos,frozenset(attrs),stem,0);n=p._initial(e)
  r=dict(id="P77:ROW",surface="",class_tag="bfE",generator_policy="",output_pos=["VERB"])
  for nn,rr,mm,tt in itertools.product([n,replace(n,ids=("nonroot",),mids=("MID",))],[r,dict(r,surface="x"),dict(r,output_pos=["NOUN"])],[mid,"CONTROL"],[target,"!"+target]):
   prefixes.append((nn,e,rr,mm,surface,tt))
 for batch in batches(prefixes):
  for q,v in zip(batch,c.prefix(batch)):identical(v,p._prefix_ok(*q))
 counts["prefix_controls"]=counts.get("prefix_controls",0)+len(prefixes)
 rng=random.Random(770915)
 values=["","â","î","û","ÂÎÛ","a\u0302","I\u0302","İ","I\u0307","ΣΟΣ","e","ı","ö","xyz","𐐀â","a\u0307k"]
 values += ["".join(rng.choice("aAeEıIiİoOöÖuUüÜâÂîÎûÛΣσςkpt\u0302\u0307") for _ in range(rng.randrange(1,40))) for _ in range(4096)]
 for batch in batches(values):
  for v,result in zip(batch,c.phonetic(batch)):
   lv=last_vowel(v);identical(result,(phonetic(v),lv,harmonic_i(v) if lv else None),"phonetics")
 counts["phonetic_controls"]=len(values)
 checkpoints.append(dict(phase="all_helpers",memory=c.checkpoint()))
 write(BASE/"results/basics-v1.json",dict(status="PASS",counts=counts,checkpoints=checkpoints,memory=c.close(),validation_seconds=time.perf_counter()-start,not_a_speed_benchmark=True))
 print("BASICS PASS",counts,flush=True)
def oracle():
 from typed_candidates_p21 import Analyzer
 from analyzer_s06e_r5 import R5Lexicon
 assert sha(P70/"data/tables.sqlite3")==read(BASE/"data/build.json")["source_image_sha256"]
 db=sqlite3.connect((P70/"data/tables.sqlite3").as_uri()+"?mode=ro",uri=True)
 db.execute("PRAGMA query_only=ON");db.execute("PRAGMA cache_size=-512");db.execute("PRAGMA mmap_size=0")
 names=["lex_entries","lex_by_stem","lex_seed_index","replay_lexemes","name_readings"]
 maps={n:dict((k,pickle.loads(b)) for k,b in db.execute("SELECT key,payload FROM records WHERE table_name=? ORDER BY position",(n,))) for n in names}
 p=object.__new__(Analyzer);p.__dict__.update(pickle.loads(db.execute("SELECT payload FROM records WHERE table_name='metadata' AND key='provider_small'").fetchone()[0]))
 lex=object.__new__(R5Lexicon);lex.__dict__.update(pickle.loads(db.execute("SELECT payload FROM records WHERE table_name='metadata' AND key='lexicon_small'").fetchone()[0]))
 lex.entries=list(maps["lex_entries"].values());lex.by_stem=maps["lex_by_stem"];lex.seed_index=maps["lex_seed_index"]
 p.lexicon=lex;p.replay_lexemes=maps["replay_lexemes"];p.name_readings=maps["name_readings"]
 maps["bound_seeds"]=p.bound_seeds;db.close();return p,maps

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
  verify_protocol();assert sha(BASE/"bin/a1_surface_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
  try:globals()[mode]()
  except BaseException as e:
   target=BASE/"results"/(mode+"-failure-v1.json")
   if not target.exists():write(target,dict(status="FAIL",error=repr(e)))
   raise
