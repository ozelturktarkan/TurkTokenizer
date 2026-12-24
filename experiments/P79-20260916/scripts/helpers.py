import sys,ast,random,itertools,time,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p79_support import *
from p60_support import object_digest
import optimized_p68

def batches(xs,n=64):
 it=iter(xs)
 while b:=list(itertools.islice(it,n)):yield b

def words():
 tree=ast.parse((P78/"scripts/helpers.py").read_text(encoding="utf-8-sig"))
 return next(ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="words" for t in n.targets))
def compare(actual,expected,label):
 identical(actual,expected,label)
 if isinstance(actual,dict):
  assert list(actual)==list(expected),(label,"key order")
  for k in actual:compare(actual[k],expected[k],label+"."+k)
 elif isinstance(actual,(list,tuple)):
  for x,y in zip(actual,expected):compare(x,y,label)
def basics(development=False):
 start=time.perf_counter();m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));p=m._provider._provider;c=Client(development=development)
 counts={};stats=[];checks=[];allpaths=[]
 # Standard SHA block/padding boundaries plus escaping and Unicode strings.
 vals=["","abc","".join(map(chr,range(32))),'"\\/\b\f\n\r\t',"İıŞşÇçÖöÜüĞğâîûΣΟΣ𐐀😀\u2028\u2029"]
 vals += ["a"*n for n in [1,54,55,56,57,63,64,65,119,120,127,128,129,255,256,257,1023,1024,1025,4096]]
 rng=random.Random(790916)
 vals += ["".join(rng.choice("aAbBİıŞşğĞâîûΣσς😀𐐀\"\\\n\r\t\x00") for _ in range(rng.randrange(1,257))) for i in range(512)]
 for batch in batches(vals):
  for text,(q,h) in zip(batch,c.json_sha(batch)):
   assert q==json.dumps(text,ensure_ascii=False,separators=(",",":")) and h==hashlib.sha256(text.encode()).hexdigest()
 counts["json_quote_sha256"]=len(vals);print("JSON/SHA PASS",len(vals),flush=True)
 cases=words()+["","'","’","''","'ev","ev'","e'v'in","123","a-b","iki söz"," \t","\x00","İ","I","I\u0307","Â","ΣΟΣ","𐐀","Ankara’Ya","TBMM'YE","kitâbım","a"*100]
 for text in cases:
  p._cache.clear();expected=p.analyze(text);actual,s=c.search(text);compare(actual,expected,"raw "+repr(text));assert s["live_histories_after"]==0
  stats.append(s);checks.append(dict(text=text,result_sha256=object_digest(actual)))
 counts["raw_default_cases"]=len(cases);print("RAW DEFAULT PASS",len(cases),flush=True)
 # Explicitly recorded lower test-only limits exercise the exact stop inequalities.
 limits=[(20000,256,20)]+[(n,256,20) for n in [0,1,2,5,10,50]]+[(20000,n,20) for n in [0,1,2,3]]+[(20000,256,n) for n in [0,1,2,3]]+[(1,1,1),(5,2,2),(20000,1,0)]
 budget_words=["ev","evlerimizden","gel","geldiler","yaptıkları","benim","suyunu","Ankara'ya","TBMM'ye","biricik","değilim","Türkçeleştiremediklerimizden","","'ev","123","bilinmeyenxyz"]
 from experiment import oracle
 bp,bmaps=oracle();bp._cache={};stops=0;counter=0
 for caps in limits:
  bp.max_nodes,bp.max_candidates,bp.max_steps=caps
  for text in budget_words:
   bp._cache.clear();expected=bp.analyze(text);actual,s=c.search(text,caps);compare(actual,expected,repr(("limits",caps,text)));assert s["live_histories_after"]==0
   stops+=not actual.get("search_complete",True);counter+=1;stats.append(s)
 del bp,bmaps
 p._cache.clear()
 counts.update(budget_comparisons=counter,budget_stops=stops);assert stops>0;print("BUDGET PASS",counter,"stops",stops,flush=True)
 for text in words():
  result=p.candidates(text)
  for path in result["paths"]:
   expected=p.realizable_events(text,path);actual,s=c.replay(text,path);compare(actual,expected,"typed replay "+text);assert s["live_histories_after"]==0
   stats.append(s);allpaths.append((text,path));counts["replay_paths"]=counts.get("replay_paths",0)+1
 assert allpaths
 # Retain legal wire types while exercising missing entries/rows/MIDs and final-feature guards.
 controls=0
 for text,path in allpaths[:32]:
  variants=[]
  for field,value in [("lexeme_id","P79:MISSING"),("features",dict(path["registry_analysis"]["features"],Person="UNEXPECTED"))]:
   q=copy.deepcopy(path);q["registry_analysis"][field]=value;variants.append(q)
  q=copy.deepcopy(path);q["final_pos"]="UNEXPECTED";variants.append(q)
  if path["registry_analysis"]["record_ids"]:
   for field,value in [("record_ids",["P79:MISSING"]),("morpheme_ids",["P79:MISSING"]),("record_ids",[])]:
    q=copy.deepcopy(path);q["registry_analysis"][field]=value;variants.append(q)
  for q in variants:
   actual,s=c.replay(text,q);expected=p.realizable_events(text,q);compare(actual,expected,"replay controls");assert s["live_histories_after"]==0;controls+=1;stats.append(s)
 counts["replay_controls"]=controls;print("REPLAY PASS",counts["replay_paths"],controls,flush=True)
 memory=c.close();assert m.verify_integrity();m.close()
 result=dict(status="PASS",counts=counts,raw_cases=checks,memory=memory,stats_totals={k:sum(s[k] for s in stats) for k in ["visited_nodes","expansions","replay_steps","context_fields_generated","context_fields_retained"]},
  stats_peaks={k:max(s[k] for s in stats) for k in ["max_stack","max_seen","max_live_histories"]},validation_seconds=time.perf_counter()-start,
  test_limits_only=True,selected_limits_unchanged=True,weights_packing_used=False,weights_sha256=sha(P71/"data/weights-f32.bin"))
 write(BASE/("results/development-basics-pass.json" if development else "results/basics-v1.json"),result)
 print("BASICS PASS",counts,flush=True)
if __name__=="__main__":
 dev="--development" in sys.argv
 try:basics(dev)
 except BaseException as e:
  i=1
  while (BASE/f"results/development-basics-failure-{i:03}.json").exists():i+=1
  write(BASE/(f"results/development-basics-failure-{i:03}.json" if dev else "results/basics-failure-v1.json"),dict(status="FAIL",error=repr(e)))
  raise
