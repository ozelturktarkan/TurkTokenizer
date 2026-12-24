import sys,itertools,sqlite3,pickle,time,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p79_support import *
from bridge import install
def batches(xs,n=64):
 it=iter(xs)
 while b:=list(itertools.islice(it,n)):yield b
def oracle():
 from typed_candidates_p21 import Analyzer
 from analyzer_s06e_r5 import R5Lexicon
 assert sha(P70/"data/tables.sqlite3")==read(BASE/"data/setup.json")["source_image_sha256"]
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
 verify_protocol();assert sha(BASE/"bin/a1_search_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
 try:globals()[mode]()
 except BaseException as e:
  write(BASE/"results"/(mode+"-failure-v1.json"),dict(status="FAIL",error=repr(e)))
  raise
