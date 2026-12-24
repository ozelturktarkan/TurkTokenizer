from p78_support import *
from bridge_previous import install_lexical
import ast,copy,inspect,textwrap
from types import MethodType

def reference_expansion(p,n,e,target,quote=-1,pair=None):
 a=[0]*10;steps=[]
 def choices():
  if pair is not None:yield pair;return
  for cls in p._classes(n,e):
   if e.pos=="PROPN" and not n.ids and quote<0 and "NoQuote" not in e.attrs and cls in {"hlE","ylE","vtE","bfE"}:continue
   for r in p.by_class.get(cls,()):
    for mid in r["morpheme_ids"]:yield r,mid
 for r,mid in choices():
  a[0]+=1;out=p._transition(n,e,r,mid)
  if out is None:a[1]+=1;continue
  if not out:a[2]+=1;continue
  a[3]+=len(out);stem,trace=p._changed_stem(n,e,r,mid);a[4]+=1
  surface=stem+r["surface"]
  if not p._prefix_ok(n,e,r,mid,surface,target):continue
  a[5]+=1
  if not p._next_ok(n,r,mid):continue
  a[6]+=1
  if r["generator_policy"]=="EXACT_LEXICAL_BASES_ONLY" and (n.surface,surface) not in p.licenses[r["id"]]:continue
  a[7]+=1;ctx=p._context(n,e,r,mid,stem,target);a[8]+=1
  if n.paradigm=="IMP" and r["id"] in {"ksE%04d"%i for i in range(49,57)}:ctx["agreement_paradigm"]="IMP_POLITE"
  if not p._local_ok(r,ctx):continue
  a[9]+=1
  steps.append(dict(row_index=ROW_INDEX[r["id"]],mid=mid,transitions=out,stem=stem,rules=trace,context=ctx))
 return a,steps

def install(m,c):
 from surface_search_p11 import PathIdentitySearchMixin
 from typed_candidates_p21 import Analyzer as TypedAnalyzer
 p=m._provider._provider;reference=copy.copy(p);reference._cache={}
 if "_transition" in p.__dict__:reference._transition=MethodType(p._transition.__func__,reference)
 restore_lexical,counter=install_lexical(m,c);lexical_analyze=p.analyze
 lexical_seeds=lexical_analyze.__func__.__globals__["_p76_seeds"]
 row_list=[reference.rows[rid] for rid in ROW_INDEX]
 names=["analyze","_initial","_final_ok","realizable_events","_transition","_context","_next_ok","_local_ok","_changed_stem","_classes","_prefix_ok"]
 old={k:(k in p.__dict__,getattr(p,k)) for k in names}
 counter.update(initial_states=0,expansions=0,replay_steps=0,final_checks=0,raw_analysis_checks=0,raw_visited_nodes=0,raw_budget_stops=0,forbidden_python_rule_calls=0)
 counter.update({"rule_"+k:0 for k in AUDIT_KEYS})
 def initial_values(es):
  out=[]
  for i in range(0,len(es),128):
   batch=es[i:i+128]
   for e,(n,cs) in zip(batch,c.initial(batch)):
    expected=reference._initial(e);identical(n,expected,"A1 initial state");identical(cs,reference._classes(expected,e),"A1 initial classes");out.append((e,n));counter["initial_states"]+=1
  return out
 def seeds(target,raw,quote):return initial_values(lexical_seeds(target,raw,quote))
 def initial(self,e):return initial_values([e])[0][1]
 def final(self,n):
  actual=c.state_checks(n)[0];identical(actual,reference._final_ok(n),"A1 final predicate");counter["final_checks"]+=1;return actual
 def run_expansion(n,e,target,quote=-1,pair=None):
  actual=c.expansion(n,e,target,quote,pair);expected=reference_expansion(reference,n,e,target,quote,pair)
  identical(actual,expected,"A1 native expansion/audit")
  for row,ref in zip(actual[1],expected[1]):
   assert list(row["context"])==list(ref["context"]),"context field order"
   for tr,reftr in zip(row["transitions"],ref["transitions"]):assert list(tr[2])==list(reftr[2]),"transition feature field order"
  for key,value in zip(AUDIT_KEYS,actual[0]):counter["rule_"+key]+=value
  counter["expansions" if pair is None else "replay_steps"]+=1
  return actual[1]
 def expand(self,n,e,raw,quote,target):
  for v in run_expansion(n,e,target,quote):
   row=row_list[v["row_index"]];stem=v["stem"]
   yield row,v["mid"],v["transitions"],stem,v["rules"],stem+row["surface"],v["context"]
 def replay(n,e,row,mid,target):
  rows=run_expansion(n,e,target,pair=(row,mid))
  if not rows:return None
  assert len(rows)==1;v=rows[0]
  return v["transitions"],v["stem"],v["rules"],v["stem"]+row["surface"],v["context"]
 original=PathIdentitySearchMixin.analyze
 tree=ast.parse(textwrap.dedent(inspect.getsource(original)));changes={}
 def count(k):changes[k]=changes.get(k,0)+1
 class SearchTransform(ast.NodeTransformer):
  def visit_Assign(self,node):
   text=ast.unparse(node)
   if text.startswith("seeds = self.lexicon.seeds("):count("seeds");return ast.copy_location(ast.parse("seeds=_p78_seeds(target,raw,apostrophe)").body[0],node)
   if text=="initial = self._initial(e)":count("initial");return None
   return self.generic_visit(node)
  def visit_If(self,node):
   if ast.unparse(node.test)=="not self._entry_allowed(e, raw, apostrophe)":count("admission");return None
   return self.generic_visit(node)
  def visit_For(self,node):
   if ast.unparse(node.target)=="e" and ast.unparse(node.iter)=="seeds":
    node.target=ast.parse("(e,initial)",mode="eval").body
    for v in ast.walk(node.target):
     if isinstance(v,(ast.Name,ast.Tuple)):v.ctx=ast.Store()
    count("seed_loop");return self.generic_visit(node)
   if ast.unparse(node.iter)=="self._classes(n, e)":
    mid_loop=node.body[0].body[-1];assert isinstance(mid_loop,ast.For) and ast.unparse(mid_loop.target)=="mid"
    body=mid_loop.body
    at=next(i for i,s in enumerate(body) if isinstance(s,ast.Assign) and ast.unparse(s.targets[0])=="step")
    kept=copy.deepcopy(body[at:]);assert len(kept)==2
    out=ast.parse("for r,mid,transitions,s,trace,surface,ctx in _p78_expand(self,n,e,raw,apostrophe,target):\n pass").body[0]
    out.body=kept;count("expansion");return ast.copy_location(out,node)
   return self.generic_visit(node)
 tree=SearchTransform().visit(tree);assert changes==dict(seeds=1,seed_loop=1,admission=1,initial=1,expansion=1),changes
 ast.fix_missing_locations(tree);scope=dict(original.__globals__,_p78_seeds=seeds,_p78_expand=expand)
 exec(compile(tree,"<p78-native-rules-search>","exec"),scope);native_analyze=scope["analyze"]
 def analyze(self,raw):
  actual=native_analyze(self,raw);reference._cache.clear();expected=original(reference,raw)
  identical(actual,expected,"A1 full raw analysis")
  counter["raw_analysis_checks"]+=1;counter["raw_visited_nodes"]+=actual.get("visited_nodes",0);counter["raw_budget_stops"]+=not actual.get("search_complete",True)
  return actual
 rt=ast.parse(textwrap.dedent(inspect.getsource(TypedAnalyzer.realizable_events)));rc=0
 class ReplayTransform(ast.NodeTransformer):
  def visit_For(self,node):
   nonlocal rc
   if ast.unparse(node.target)=="(n, logical_pos, events)":
    body=node.body
    starts=[i for i,s in enumerate(body) if isinstance(s,ast.Assign) and ast.unparse(s.targets[0])=="transitions"]
    if not starts:return self.generic_visit(node)
    assert starts==[0]
    at=next(i for i,s in enumerate(body) if isinstance(s,ast.Assign) and ast.unparse(s.targets[0])=="step")
    node.body=ast.parse("applied=_p78_replay(n,entry,row,mid,target)\nif applied is None:continue\ntransitions,stem,rules,surface,context=applied").body+body[at:]
    rc+=1;return node
   return self.generic_visit(node)
 rt=ReplayTransform().visit(rt);assert rc==1;ast.fix_missing_locations(rt)
 rs=dict(TypedAnalyzer.realizable_events.__globals__,_p78_replay=replay)
 exec(compile(rt,"<p78-native-rules-replay>","exec"),rs)
 p.analyze=MethodType(analyze,p);p._initial=MethodType(initial,p);p._final_ok=MethodType(final,p);p.realizable_events=MethodType(rs["realizable_events"],p)
 def forbidden(self,*args,**kwargs):
  counter["forbidden_python_rule_calls"]+=1
  raise AssertionError("Native A1 path called a ported Python rule")
 for name in names[4:]:setattr(p,name,MethodType(forbidden,p))
 m.clear_caches()
 def restore():
  for name,(present,value) in old.items():
   if present:setattr(p,name,value)
   elif name in p.__dict__:delattr(p,name)
  p.analyze=lexical_analyze;restore_lexical()
 return restore,counter