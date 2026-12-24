import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p76_support_v2 import *
from bridge_v2 import install
import itertools,random,time,sqlite3,pickle
def batches(xs,n=64):
 it=iter(xs)
 while b:=list(itertools.islice(it,n)):yield b
def compile_core():
 old=verify_old();inherited=[]
 for q in sorted((P75/"src").glob("*.rs")):
  if q.name=="main.rs":continue
  assert q.read_bytes()==(BASE/"src-v2"/q.name).read_bytes();inherited.append(q.name)
 args=[str(RUST),str(BASE/"src-v2/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a1_lexicon_v2.exe")]
 shared=[P71/"data/weights-f32.bin",P73/"data/words.bin",P73/"data/paths.bin",P74/"data/lookup.bin",P74/"data/surfaces.bin",P75/"data/kinds.json"]
 paths=[*sorted((BASE/"src-v2").glob("*.rs")),*sorted((BASE/"scripts").glob("*.py")),*sorted((BASE/"data").glob("*"))]
 m=read(P75/"summary.json")
 write(BASE/"protocol-v2.json",dict(stage="P76-v2",cache_limit_bytes=65536,cache_max_entries=128,v1_stop_record_sha256=sha(BASE/"results/regression-stop-v1.json"),files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
  shared_files_sha256={q.relative_to(BASE.parent).as_posix():sha(q) for q in shared},
  prior_receipts={f"P{i}":sha(BASE.parent/f"P{i}-20260915/release-receipt.json") for i in range(70,76)},protected_files=old,
  a1_contract_id=m["a1_contract_id"],a2_model_sha256=m["a2_model_sha256"],a3_manifest_sha256=m["a3_manifest_sha256"],
  raw_weights_sha256=sha(P71/"data/weights-f32.bin"),python=sys.version,rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True),
  compiler_arguments=args,inherited_modules_unchanged=inherited,
  ucrt_sha256=sha(Path("C:/Windows/System32/ucrtbase.dll")),python_math_sha256=sha(Path(sys.base_prefix)/"python311.dll"),
  criteria="Every lexical map record, value, list order, missing keys; seed variants for every distinct full lexeme and synthetic branches; every seed-index key and all quoted capitalized stems; exact ordered main/bound seeds and admission flags; 12 pilot and2084 full regression output/candidate/all scores/decision/ID/UTF8; warm integrated stress.",
  scope="Native A3/A2/codec/P19/P20 plus A1 lexicon/table access, seed lookup/dedup/order and entry admission. Python transitions, DFS, projection/replay, preference JSON and result assembly remain. Not full tokenizer memory.",
  closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,no_working_set_trim=True))
 with (BASE/"logs/compile-v2.log").open("x",encoding="utf8") as f:
  result=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 assert result.returncode==0,"preserved logs/compile-v2.log"
 write(BASE/"binary-v2.json",dict(sha256=sha(BASE/"bin/a1_lexicon_v2.exe")))
 print("COMPILE PASS",flush=True)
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
def basics():
 from r5.lexicon import Lexicon,Lexeme
 from dataclasses import replace
 from build import lex_blob
 p,maps=oracle();c=Client();counts={};checkpoints=[];case_hash=hashlib.sha256();start=time.perf_counter()
 for kind,name in enumerate(["lex_entries","lex_by_stem","lex_seed_index","replay_lexemes","name_readings","bound_seeds"]):
  count=0
  for batch in batches(maps[name].items()):
   actual=c.lex_lookup(kind,[k for k,v in batch])
   for (key,expected),value in zip(batch,actual):
    identical(value,expected,"all lexical records")
    if isinstance(value,dict):assert list(value)==list(expected)
    count+=1
  for keys in batches(["","\0","missing-P76","\U0010ffff","-1","118647","0123","ZL:0"]):
   actual=c.lex_lookup(kind,keys)
   for key,value in zip(keys,actual):identical(value,maps[name].get(key),"lookup missing")
  counts[name]=count;checkpoints.append(dict(phase=name,memory=c.checkpoint()));print("MAP PASS",name,count,flush=True)
 # Every distinct value, including bound entries; duplicates by ID do not collapse different values.
 es={lex_blob(e):e for e in p.lexicon.entries}
 for entries in p.bound_seeds.values():
  for e in entries:es[lex_blob(e)]=e
 assert len(es)==read(BASE/"data/build.json")["distinct_full_lexeme_values"]
 n=0
 for batch in batches(es.values()):
  for e,value in zip(batch,c.lex_variants(batch)):assert value==Lexicon.seed_variants(e),(e,value);n+=1
 counts["variants_all_lexemes"]=n
 synthetic=[Lexeme("P76:SYNTH",s,s,pos,frozenset(a for i,a in enumerate(["LastVowelDrop","Voicing","Doubling"]) if bits>>i&1),s,0)
  for s in ["a","e","ı","i","o","ö","u","ü","p","ç","t","k","g","renk","ağız","boyun","hak","de","ye","ben","sen","o","bu","şu","küçük","minik","Σa","a\u0307k","𐐀e"]
  for pos in ["VERB","PRON","ADJ","NOUN"] for bits in range(8)]
 for batch in batches(synthetic):
  for e,value in zip(batch,c.lex_variants(batch)):assert value==Lexicon.seed_variants(e),(e,value)
 counts["variants_synthetic"]=len(synthetic);print("VARIANTS PASS",n,len(synthetic),flush=True)
 checkpoints.append(dict(phase="variants",memory=c.checkpoint()))
 seed_entries=allowed_entries=0
 def check(qs,label):
  nonlocal seed_entries,allowed_entries
  n=0
  for batch in batches(qs,16):
   actual=c.lex_seeds(batch)
   for (word,raw,quote),(ordinary,es,flags) in zip(batch,actual):
    ref=p.lexicon.seeds(word);expected=ref+[e for stem,entries in p.bound_seeds.items() if word.startswith(stem) for e in entries]
    assert ordinary==len(ref);identical(es,expected,"ordered seeds")
    identical(flags,[p._entry_allowed(e,raw,quote) for e in expected],"entry admission")
    for e,flag in zip(es,flags):case_hash.update(raw_blob(lex_blob(e))+uint(flag))
    case_hash.update(packed(word)+packed(raw)+uint(quote&0xffffffff)+uint(ordinary)+uint(len(es)))
    seed_entries+=len(es);allowed_entries+=sum(flags);n+=1
   if n%10000<16:print("SEED CHECK",label,n,flush=True)
  counts[label]=n;checkpoints.append(dict(phase=label,memory=c.checkpoint()));print("SEED PASS",label,n,flush=True)
 check(((w,w or "X",-1) for w in p.lexicon.seed_index),"all_seed_keys")
 check(((w,w[:1].upper()+w[1:]+"'",len(w)) for w in p.lexicon.by_stem),"all_quoted_stems")
 edges=[]
 for w in list(p.bound_seeds)+["ev","kitap","ağız","renk","su","ben","sen","bu","şu","o","de","ye","gül","küçük","minik","kulüp","kulübü","istanbul","\u0307","𐐀",""]:
  for tail in ["","lar","ın","xyz"]:
   target=w+tail
   for raw in [target or "X","A"+target,"ǅ"+target,"İ"+target,"1"+target]:
    for quote in [-1,0,len(w),len(target)+1]:edges.append((target,raw,quote))
 check(edges,"edge_seeds")
 rng=random.Random(760915);keys=list(p.lexicon.seed_index)
 check(((w:=rng.choice(keys)+rng.choice(["lar","in","miş","\0","x","\u0307","𐐀"]),("A" if rng.randrange(2) else "a")+w,rng.choice([-1,0,len(w)])) for _ in range(5000)),"random_seeds")
 # Explicit positive and negative hits, evictions, and oversized-key bypass.
 cache_before=c.lex_cache()
 for _ in range(3):
  for kind,key in [(1,"ev"),(1,"P76-absent"),(4,next(iter(p.name_readings)))]:
   identical(c.lex_lookup(kind,[key])[0],maps[["lex_entries","lex_by_stem","lex_seed_index","replay_lexemes","name_readings","bound_seeds"][kind]].get(key),"cache hit")
 for batch in batches(["P76-evict-"+str(i) for i in range(300)]):
  assert c.lex_lookup(1,batch)==[None]*len(batch)
 oversized="P76-long-"+("x"*70000)
 assert c.lex_lookup(1,[oversized,oversized])==[None,None]
 for key in ["ev","P76-absent"]:identical(c.lex_lookup(1,[key])[0],p.lexicon.by_stem.get(key),"post eviction")
 cache_after=c.lex_cache()
 assert cache_after["hits"]>cache_before["hits"] and cache_after["evictions"]>cache_before["evictions"]
 assert cache_after["oversize_skips"]>=cache_before["oversize_skips"]+2
 counts["cache_extra_lookups"]=313
 write(BASE/"results/basics-v2.json",dict(status="PASS",counts=counts,seed_entries=seed_entries,allowed_entries=allowed_entries,
  seed_trace_sha256=case_hash.hexdigest(),cache_before=cache_before,cache_after=cache_after,checkpoints=checkpoints,memory=c.close(),validation_seconds=time.perf_counter()-start,not_a_speed_benchmark=True))
 print("BASICS PASS",counts,flush=True)
def pilot():
 from p60_support import CASES,object_digest
 import optimized_p68
 m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client()
 restore,counter=install(m,c);rows=[]
 for text,e in zip(CASES,read(P71/"results/reference-cases.json")):
  r=m.analyze_sentence(text);assert object_digest(r)==e["result_sha256"] and m.decode(r["input_ids"])==text
  rows.append(dict(text=text,result_sha256=object_digest(r)))
 restore();assert m.verify_integrity();m.close()
 write(BASE/"results/pilot-v2.json",dict(status="PASS",cases=rows,counters=counter,memory=c.close()))
 print("PILOT PASS",counter,flush=True)
def regression():
 from p60_support import corpus,reference_rows,Trace,object_digest
 import optimized_p68
 docs=corpus();expected=reference_rows();m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client()
 restore,counter=install(m,c);analyzer=m._engine.analyzer;ranker=m._engine.ranker;old_candidates=analyzer.candidates;old_choose=ranker.choose;t=Trace(m)
 calls=0;start=time.perf_counter();checkpoints=[]
 with (BASE/"results/regression-v2.jsonl").open("x",encoding="utf8") as f:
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
 write(BASE/"results/regression-v2.json",dict(status="PASS",documents=len(docs),candidate_calls=calls,counters=counter,checkpoints=checkpoints,memory=c.close(),
  validation_seconds=time.perf_counter()-start,not_a_speed_benchmark=True,all_outputs_exact=True,closed_test_used=False))
 print("REGRESSION PASS",calls,flush=True)
if __name__=="__main__":
 mode=sys.argv[1]
 if mode=="compile":compile_core()
 else:
  verify_protocol();assert sha(BASE/"bin/a1_lexicon_v2.exe")==read(BASE/"binary-v2.json")["sha256"]
  try:globals()[mode]()
  except BaseException as e:
   target=BASE/"results"/(mode+"-failure-v2.json")
   if not target.exists():write(target,dict(status="FAIL",error=repr(e)))
   raise
