import sys,copy,itertools,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from experiment import oracle,batches
from p78_support import *
from dataclasses import replace
from types import MethodType
from r5.conditions import predicate,check_record
from r5.engine import Node

def strict(a,b,where):
 identical(a,b,where)
 if isinstance(a,dict):
  assert list(a)==list(b),(where,"dict order",list(a),list(b))
  for k in a:strict(a[k],b[k],where+"."+k)
 elif isinstance(a,(list,tuple)):
  for x,y in zip(a,b):strict(x,y,where)

def basics(development=False):
 p,maps=oracle();p._cache={};c=Client(development=development);counts={};start=time.perf_counter();checkpoints=[]
 rows=list(p.rows.values());active=list({r["id"]:r for rs in p.by_class.values() for r in rs}.values())
 pairs=[(r,mid) for r in active for mid in r["morpheme_ids"]]
 captured={};classes=p._classes
 def capture(self,n,e):
  captured.setdefault((e.id,repr(n)),(n,e))
  return classes(n,e)
 p._classes=MethodType(capture,p)
 words=["ev","evlerimizden","evdeydiler","evmişim","evimizdeyiz","kitabımı","ağzından","rengini","suyunu",
 "geldiler","gelmiyordunuz","gelebilirim","gelemem","gelmeyebilirim","yapabilirler","yaptırılmıştı",
 "yapılıyormuş","görüşüyorlar","yıkanıyor","gelirken","gelircesine","gelmişçesine","gelmeden",
 "gelmeksizin","geleceğim","geldiğimi","geleceğimi","gelişim","geleceklerdi","yemek","yiyin","deyin","ediniz","gidiniz",
 "benim","bana","senin","sana","onunla","bunların","sizinki","birazcık","biricik","azıcık","küçücük",
 "dünkü","bugünkü","evdeki","çocukça","çocuksu","yapıcı","yaptıkları","saatler","kârım","hâlim","TBMM'ye","Ankara'ya",
 "değilim","değildi","mıyız","içindi","karaciğeri","zeytinyağları","Türkçeleştiremediklerimizden"]
 for word in words:p._cache.clear();p.analyze(word)
 p._classes=classes
 states=list(captured.values());assert states
 counts["captured_states"]=len(states);counts["capture_words"]=len(words)
 # All reached states get all final/next obligations for the original source class choices.
 for n,e in states:
  ps=[(r,mid) for cls in classes(n,e) for r in p.by_class.get(cls,()) for mid in r["morpheme_ids"]]
  if not ps:ps=[]
  for batch in batches(ps or [None],64):
   batch=[x for x in batch if x is not None]
   final,nxt=c.state_checks(n,batch)
   strict(final,p._final_ok(n),"reached final")
   strict(nxt,[p._next_ok(n,r,mid) for r,mid in batch],"reached next")
 counts["reached_next_checks"]=c.calls["next_checks"]
 # Deterministic branch diversity, not grammaticality claims for the cross-product.
 chosen={};names={"ben","sen","o","bu","şu","bir","az","de","ye","et","git","su","saat","kâr","hâl"}
 for n,e in states:
  key=(n.pos,n.phase,n.paradigm,n.mids[-2:],n.cop_count,dict(n.feats).get("Polarity"),e.stem if e.stem in names else e.pos)
  chosen.setdefault(key,(n,e))
 selected=list(chosen.values())
 counts["transition_context_states"]=len(selected)
 for index,(n,e) in enumerate(selected,1):
  for batch in batches(pairs,64):
   actual=c.rule_transitions(n,e,batch)
   expected=[p._transition(n,e,r,mid) for r,mid in batch]
   strict(actual,expected,repr(("transition",e.id,n)))
   cs=[(r,mid,p._changed_stem(n,e,r,mid)[0]) for r,mid in batch]
   got=c.rule_contexts(n,e,n.surface+"xyz",cs)
   want=[p._context(n,e,r,mid,stem,n.surface+"xyz") for r,mid,stem in cs]
   strict(got,want,repr(("context",e.id,n)))
   q=[(r,ctx) for (r,mid),ctx in zip(batch,want)]
   strict(c.rule_checks(q),[(check_record(r,ctx),p._local_ok(r,ctx)) for r,ctx in q],"reached local/full record")
  if index%100==0:print("HELPER STATES",index,"/",len(selected),flush=True)
 # Every frozen pronunciation mapping entry plus inverse harmony/phonetic root context.
 pron=[e for e in p.lexicon.entries if e.id in p.pronunciation_sources]
 sample=[(r,r["morpheme_ids"][0]) for r in active if r["class_tag"] in {"hlE","ylE","zmE"}][:16]
 for e in pron:
  n=p._initial(e);qs=[(r,mid,e.stem) for r,mid in sample]
  strict(c.rule_contexts(n,e,e.stem,qs),[p._context(n,e,r,mid,stem,e.stem) for r,mid,stem in qs],"pronunciation contexts")
 counts["pronunciation_entries"]=len(pron)
 # Three-valued predicates, including absent, None, bool/int equality and collection membership.
 queries=[]
 vals=[None,False,True,0,1,"","x","xy",[],["x"],["x","y"],set(),{"x"},{"x","y"}]
 for op,x,v in itertools.product(["eq","ne","in","not_in","contains"],vals,vals):
  cond=dict(field="field",op=op,value=v);ctx={"field":x}
  try:predicate(cond,ctx)
  except (TypeError,ValueError):continue
  queries.extend([(cond,ctx),(cond,{})])
 queries.append((dict(field="absent",op="invalid_missing_returns_unknown",value="x"),{}))
 for batch in batches(queries,64):strict(c.predicates(batch),[predicate(k,v) for k,v in batch],"predicate controls")
 counts["predicate_controls"]=len(queries)
 # Every frozen record and all 16 vowel/voiceless settings. Build valid container types for each constraint.
 checks=[]
 for r in rows:
  ctx={}
  for cond in r["left_constraints"]+r["right_constraints"]:
   op,v=cond["op"],cond["value"]
   ctx[cond["field"]]=[v] if op=="contains" else (v[0] if v else "" ) if op in {"in","not_in"} else v
  for vowel,voiceless in itertools.product("aeıioöuü",[False,True]):
   checks.append((r,dict(ctx,pos=(r["input_pos"] or ["UNKNOWN"])[0],last_vowel=vowel,last_voiceless=voiceless)))
  checks.append((r,{}))
 for batch in batches(checks,64):
  strict(c.rule_checks(batch),[(check_record(r,ctx),p._local_ok(r,ctx)) for r,ctx in batch],"all records phonology/local")
 counts.update(all_records=len(rows),active_rows=len(active),active_row_mids=len(pairs),all_record_controls=len(checks))
 checkpoints.append(dict(phase="all_helpers",memory=c.checkpoint()))
 result=dict(status="PASS",counts=counts,checkpoints=checkpoints,memory=c.close(),validation_seconds=time.perf_counter()-start,not_a_speed_benchmark=True,
  scope="Source helper equality on reachable states plus explicitly synthetic cross products; closed TEST unused; invalid-type Python exceptions omitted from predicate value ABI checks.")
 write(BASE/("results/development-basics-pass.json" if development else "results/basics-v1.json"),result)
 print("BASICS PASS",counts,flush=True)

if __name__=="__main__":
 dev="--development" in sys.argv
 try:basics(dev)
 except BaseException as e:
  i=1
  while (BASE/f"results/development-basics-failure-{i:03}.json").exists():i+=1
  write(BASE/(f"results/development-basics-failure-{i:03}.json" if dev else "results/basics-failure-v1.json"),dict(status="FAIL",error=repr(e),source_sha256={p.name:sha(p) for p in (BASE/"src").glob("*.rs")}))
  raise
