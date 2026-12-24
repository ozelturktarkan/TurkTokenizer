from p78_support import *
from collections.abc import Mapping
import copy
class NativeLookup(Mapping):
 def __init__(self,c,reference):self.c,self.reference=c,reference
 def __len__(self):return len(self.reference)
 def __iter__(self):return iter(self.reference)
 def __getitem__(self,pair):
  hash(pair)
  if not isinstance(pair,tuple) or len(pair)!=2 or pair[0] not in ("ROOT","AFFIX") or not isinstance(pair[1],str):raise KeyError(pair)
  try:actual=self.c.morph_lookup([pair[0]+"\0"+pair[1]])[0]
  except UnicodeEncodeError:raise KeyError(pair) from None
  expected=self.reference.get(pair)
  assert actual==expected,("lookup",pair,actual,expected)
  if actual is None:raise KeyError(pair)
  return actual
class NativeCodec:
 # Verification adapter: entries is length-only, not a replacement public codec API.
 def __init__(self,c,reference):
  self.c,self.reference=c,reference;self.ranges=copy.deepcopy(reference.ranges)
  self.entries=range(len(reference.entries));self.lookup=NativeLookup(c,reference.lookup)
 def encode_bytes(self,raw):
  if not isinstance(raw,bytes):raise TypeError("ByteBPE expects bytes")
  actual=self.c.bpe([raw])[0];assert actual==self.reference.encode_bytes(raw),("BPE",raw.hex());return actual
 def decode_bytes(self,ids):
  # Preserve strict int validation and the existing twice-iterated generator behavior.
  if any(type(i) is not int or not 8<=i<len(self.entries) for i in ids):raise ValueError("UNKNOWN_OR_RESERVED_TOKEN_ID")
  rows=list(ids);actual=self.c.decode_bytes(rows);assert actual==self.reference.decode_bytes(rows);return actual
 def decode(self,ids):return self.decode_bytes(ids).decode("utf-8")

def install_previous(m,c):
 import pipeline_p21,s06e_p21,stable_p21
 from optimized_p68 import clone
 from candidates_p21 import encodable as original_encodable,encode_path as original_encode_path
 from boundary_p21 import boundaries as original_boundaries
 from context_p21 import prepare_text as original_prepare
 from s06e_r4bpe import protected_spans as original_protected
 engine=m._engine;ranker=engine.ranker;gate=engine.gate;reference_codec=engine.codec
 old_choose=ranker.choose;old_gate=gate.decide;old_analyze=engine.analyze_sentence
 gate_scope=m._p68_scopes[2]
 counter=dict(rank_decisions=0,gate_decisions=0,a2_feature_values=0,a2_logits=0,encodable=0,encode_path=0,boundary_units=0,plans=0,plan_units=0,plan_words=0,protected_regions=0)
 def choose(words,index,paths,codec=None):
  reference=old_choose(words,index,paths,reference_codec if codec else None)
  old_scores=dict(ranker._evidence_scores) if reference is not None else {}
  actual,scores=c.rank(words,index,paths,reference_codec if codec else None)
  identical(actual,reference,"A3 decision");identical(scores,old_scores,"A3 scores")
  ranker._evidence_scores=scores;counter["rank_decisions"]+=1;return actual
 def decide(raw,d,complete,can_encode):
  expected=old_gate(raw,d,complete,can_encode);actual,details=c.gate(raw,d,complete,can_encode)
  identical(actual,expected,"A2 decision")
  if details is not None:
   baseline=gate_scope["baseline_features"](raw,d,gate.frequencies)
   evidence=gate_scope["evidence_features"](raw,d,gate.frequencies)
   z=gate_scope["model_logit"](raw,d,gate.frequencies,gate.model)
   identical(details["baseline"],baseline,"A2 baseline");identical(details["evidence"],evidence,"A2 evidence");identical(details["logit"],z,"A2 logit")
   counter["a2_feature_values"]+=len(baseline)+len(evidence);counter["a2_logits"]+=1
  counter["gate_decisions"]+=1;return actual
 def encodable(path,codec):
  expected=original_encodable(path,reference_codec);actual=c.encodable([path])[0]
  assert actual==expected;counter["encodable"]+=1;return actual
 def encode_path(path,codec,raw):
  expected=original_encode_path(path,reference_codec,raw);actual=c.encode_path(path,raw)
  assert actual==expected;counter["encode_path"]+=1;return actual
 latest=[None,None]
 def prepare_text(text):
  expected=original_prepare(text);actual=c.plans([text])[0];plan=actual["plan"]
  identical(plan,expected,"P19 plan");identical(actual["protected"],original_protected(text),"protected spans")
  latest[:]=[plan,actual["boundary"]]
  counter["plans"]+=1;counter["plan_units"]+=len(plan.units)
  counter["plan_words"]+=sum(map(len,plan.groups));counter["protected_regions"]+=len(actual["protected"])
  return plan
 def boundaries(plan):
  assert latest[0] is plan
  expected=original_boundaries(plan);actual=latest[1];identical(actual,expected,"boundary")
  counter["boundary_units"]+=len(actual);return actual
 scope=dict(pipeline_p21.__dict__,encodable=encodable,encode_path=encode_path,boundaries=boundaries)
 propose=clone(pipeline_p21.propose,scope);emit=clone(pipeline_p21.emit,scope)
 analyze=clone(s06e_p21.Tokenizer.analyze_sentence,dict(s06e_p21.__dict__,propose=propose,emit=emit,prepare_text=prepare_text))
 lock=read(SOURCE/"releases/p21-stable/lock.json")
 def stable_analyze(text):
  r=analyze(engine,text)
  r.update(tokenizer_version=stable_p21.VERSION,production_selected=True,release_channel="stable",selection_basis="USER_PINNED_P21",a1_contract_id=lock["a1_contract_id"])
  return r
 native_codec=NativeCodec(c,reference_codec)
 ranker.choose=choose;gate.decide=decide;engine.codec=native_codec;engine.analyze_sentence=stable_analyze
 def restore():
  ranker.choose=old_choose;gate.decide=old_gate;engine.codec=reference_codec;engine.analyze_sentence=old_analyze
 return restore,counter

from collections.abc import Sequence
import ast,inspect,textwrap,operator
from types import MethodType
class NativeMap(Mapping):
 def __init__(self,c,kind,reference):self.c,self.kind,self.reference=c,kind,reference
 def __len__(self):return len(self.reference)
 def __iter__(self):return iter(self.reference)
 def __getitem__(self,key):
  hash(key)
  if type(key) is not str:raise KeyError(key)
  try:actual=self.c.lex_lookup(self.kind,[key])[0]
  except UnicodeEncodeError:raise KeyError(key) from None
  expected=self.reference.get(key);identical(actual,expected,"A1 map")
  if actual is None:raise KeyError(key)
  return actual
class NativeEntries(Sequence):
 def __init__(self,c,reference):self.c,self.reference=c,reference
 def __len__(self):return len(self.reference)
 def __getitem__(self,index):
  if isinstance(index,slice):return [self[i] for i in range(*index.indices(len(self)))]
  index=operator.index(index)
  if index<0:index+=len(self)
  if not 0<=index<len(self):raise IndexError(index)
  actual=self.c.lex_lookup(0,[str(index)])[0];identical(actual,self.reference[index],"A1 entries");return actual
def install_lexical(m,c):
 restore_previous,counter=install_previous(m,c)
 p=m._provider._provider;reference=copy.copy(p);old_lex=p.lexicon;old_replay=p.replay_lexemes;old_names=p.name_readings
 original=p.analyze;had_analyze="analyze" in p.__dict__
 native_lex=copy.copy(old_lex)
 native_lex.entries=NativeEntries(c,old_lex.entries)
 native_lex.by_stem=NativeMap(c,1,old_lex.by_stem)
 native_lex.seed_index=NativeMap(c,2,old_lex.seed_index)
 p.lexicon=native_lex;p.replay_lexemes=NativeMap(c,3,old_replay);p.name_readings=NativeMap(c,4,old_names)
 counter.update(a1_seed_queries=0,a1_seed_entries=0,a1_allowed_entries=0)
 def seeds(target,raw,quote):
  ordinary=old_lex.seeds(target)
  expected=ordinary+[e for stem,entries in reference.bound_seeds.items() if target.startswith(stem) for e in entries]
  expected_flags=[reference._entry_allowed(e,raw,quote) for e in expected]
  count,actual,flags=c.lex_seeds([(target,raw,quote)])[0]
  assert count==len(ordinary);identical(actual,expected,"A1 ordered seeds");identical(flags,expected_flags,"A1 entry admission")
  counter["a1_seed_queries"]+=1;counter["a1_seed_entries"]+=len(actual);counter["a1_allowed_entries"]+=sum(flags)
  return [e for e,allowed in zip(actual,flags) if allowed]
 # Change only the seed expression and move the exact entry admission to that native call.
 tree=ast.parse(textwrap.dedent(inspect.getsource(original.__func__)));n_seed=n_allowed=0
 expected=ast.parse("seeds=self.lexicon.seeds(target)+[e for stem,entries in self.bound_seeds.items() if target.startswith(stem) for e in entries]").body[0]
 guard=ast.parse("if not self._entry_allowed(e,raw,apostrophe):continue").body[0]
 class Transform(ast.NodeTransformer):
  def visit_Assign(self,node):
   nonlocal n_seed
   if ast.dump(node)==ast.dump(expected):
    n_seed+=1;return ast.copy_location(ast.parse("seeds=_p76_seeds(target,raw,apostrophe)").body[0],node)
   return self.generic_visit(node)
  def visit_If(self,node):
   nonlocal n_allowed
   if ast.dump(node)==ast.dump(guard):n_allowed+=1;return None
   return self.generic_visit(node)
 tree=Transform().visit(tree);assert (n_seed,n_allowed)==(1,1)
 ast.fix_missing_locations(tree);scope=dict(original.__func__.__globals__,_p76_seeds=seeds)
 exec(compile(tree,"<p76-native-lexical-entry>", "exec"),scope)
 p.analyze=MethodType(scope["analyze"],p);m.clear_caches()
 def restore():
  p.lexicon=old_lex;p.replay_lexemes=old_replay;p.name_readings=old_names
  if had_analyze:p.analyze=original
  else:del p.analyze
  restore_previous()
 return restore,counter
def install(m,c):
 from surface_search_p11 import PathIdentitySearchMixin
 from typed_candidates_p21 import Analyzer as TypedAnalyzer
 from dataclasses import replace
 p=m._provider._provider;reference=copy.copy(p);reference._cache={}
 if "_transition" in reference.__dict__:reference._transition=MethodType(p._transition.__func__,reference)
 restore_lexical,counter=install_lexical(m,c)
 lexical_analyze=p.analyze;lexical_seeds=lexical_analyze.__func__.__globals__["_p76_seeds"]
 old_initial=p._initial;old_replay=p.realizable_events
 had_initial="_initial" in p.__dict__;had_replay="realizable_events" in p.__dict__
 counter.update(initial_states=0,class_lists=0,surface_steps=0,prefix_true=0,prefix_false=0,next_class_lists=0,
                raw_analysis_checks=0,raw_visited_nodes=0,raw_budget_stops=0,replay_surface_steps=0)
 def check_initial(entries,rows):
  out=[]
  for e,(node,classes) in zip(entries,rows):
   expected=reference._initial(e);identical(node,expected,"A1 initial")
   identical(classes,reference._classes(expected,e),"A1 initial classes")
   counter["initial_states"]+=1;counter["class_lists"]+=1;out.append((e,node,classes))
  return out
 def seeds(target,raw,quote):
  es=lexical_seeds(target,raw,quote)
  return [value for i in range(0,len(es),128) for value in check_initial(es[i:i+128],c.initial(es[i:i+128]))]
 def initial(self,e):return check_initial([e],c.initial([e]))[0][1]
 def verify_step(n,e,row,mid,transitions,target,actual):
  stem,trace,ok,classes=actual
  expected=reference._changed_stem(n,e,row,mid)
  identical((stem,trace),expected,"A1 changed stem")
  surface=stem+row["surface"];expected_ok=reference._prefix_ok(n,e,row,mid,surface,target)
  identical(ok,expected_ok,"A1 prefix")
  counter["surface_steps"]+=1;counter["prefix_true" if ok else "prefix_false"]+=1
  assert len(classes)==(len(transitions) if ok else 0)
  for tr,cs in zip(transitions,classes):
   nn=replace(n,surface=surface,pos=tr[0],phase=tr[1],ids=n.ids+(row["id"],),mids=n.mids+(mid,))
   identical(cs,reference._classes(nn,e),"A1 next classes");counter["next_class_lists"]+=1
  return stem,trace,surface,ok,classes
 def steps(self,n,e,active_classes,raw,apostrophe,target):
  identical(active_classes,reference._classes(n,e),"A1 popped classes");counter["class_lists"]+=1
  def options():
   for cls in active_classes:
    for row in self.by_class.get(cls,()):
     if e.pos=="PROPN" and not n.ids and apostrophe<0 and "NoQuote" not in e.attrs and cls in {"hlE","ylE","vtE","bfE"}:continue
     for mid in row["morpheme_ids"]:
      transitions=self._transition(n,e,row,mid)
      if transitions:yield row,mid,transitions
  import itertools
  it=iter(options())
  while batch:=list(itertools.islice(it,32)):
   native=c.steps(n,e,target,[(r,mid,[(v[0],v[1]) for v in tr]) for r,mid,tr in batch])
   for (row,mid,tr),actual in zip(batch,native):
    stem,trace,surface,ok,classes=verify_step(n,e,row,mid,tr,target,actual)
    if ok:yield row,mid,tr,stem,trace,surface,classes
 def replay_step(n,e,row,mid,target):
  value=c.steps(n,e,target,[(row,mid,[])])[0]
  stem,trace,surface,ok,_=verify_step(n,e,row,mid,[],target,value)
  counter["replay_surface_steps"]+=1;return stem,trace,surface,ok
 # All original DFS budget, seen-key, result, trace, manifest and stack order statements remain.
 original=PathIdentitySearchMixin.analyze
 tree=ast.parse(textwrap.dedent(inspect.getsource(original)))
 root=tree.body[0];changes={}
 def count(k):changes[k]=changes.get(k,0)+1
 class SearchTransform(ast.NodeTransformer):
  def visit_Assign(self,node):
   text=ast.unparse(node)
   if text.startswith("seeds = self.lexicon.seeds("):
    count("seeds");return ast.copy_location(ast.parse("seeds=_p77_seeds(target,raw,apostrophe)").body[0],node)
   if text=="initial = self._initial(e)":count("initial");return None
   if text=="stack = [initial]":count("stack");return ast.copy_location(ast.parse("stack=[(initial,initial_classes)]").body[0],node)
   if text=="n = stack.pop()":count("pop");return ast.copy_location(ast.parse("n,active_classes=stack.pop()").body[0],node)
   return self.generic_visit(node)
  def visit_If(self,node):
   if ast.unparse(node.test)=="not self._entry_allowed(e, raw, apostrophe)":
    count("admission");return None
   return self.generic_visit(node)
  def visit_For(self,node):
   if ast.unparse(node.target)=="e" and ast.unparse(node.iter)=="seeds":
    node.target=ast.parse("(e,initial,initial_classes)",mode="eval").body;node.target.ctx=ast.Store()
    for v in node.target.elts:v.ctx=ast.Store()
    count("seed_loop");return self.generic_visit(node)
   if ast.unparse(node.iter)=="self._classes(n, e)":
    # Pull the preserved inner body from after prefix viability onward.
    mid_loop=node.body[0].body[-1]
    assert isinstance(mid_loop,ast.For) and ast.unparse(mid_loop.target)=="mid"
    body=mid_loop.body
    at=next(i for i,s in enumerate(body) if isinstance(s,ast.If) and ast.unparse(s.test)=="not self._next_ok(n, r, mid)")
    kept=copy.deepcopy(body[at:])
    last=kept[-1];assert isinstance(last,ast.For) and ast.unparse(last.iter)=="transitions"
    last.target=ast.parse("(transition_index,(p,phase,f,par,num,poss,cop,deriv))",mode="eval").body
    for v in ast.walk(last.target):
     if isinstance(v,(ast.Name,ast.Tuple)):v.ctx=ast.Store()
    last.iter=ast.parse("enumerate(transitions)",mode="eval").body
    assert ast.unparse(last.body[-1])=="stack.append(node)"
    last.body[-1]=ast.parse("stack.append((node,next_classes[transition_index]))").body[0]
    out=ast.parse("for r,mid,transitions,s,trace,surface,next_classes in _p77_steps(self,n,e,active_classes,raw,apostrophe,target):\n pass").body[0]
    out.body=kept;count("surface_loop");return ast.copy_location(out,node)
   return self.generic_visit(node)
 tree=SearchTransform().visit(tree);assert changes==dict(seeds=1,seed_loop=1,admission=1,initial=1,stack=1,pop=1,surface_loop=1),changes
 ast.fix_missing_locations(tree)
 scope=dict(original.__globals__,_p77_seeds=seeds,_p77_steps=steps)
 exec(compile(tree,"<p77-native-surface-search>","exec"),scope);native_analyze=scope["analyze"]
 def analyze(self,raw):
  actual=native_analyze(self,raw)
  reference._cache.clear();expected=original(reference,raw)
  identical(actual,expected,"A1 entire raw analysis including visited_nodes")
  counter["raw_analysis_checks"]+=1;counter["raw_visited_nodes"]+=actual.get("visited_nodes",0)
  counter["raw_budget_stops"]+=not actual.get("search_complete",True)
  return actual
 # Replay uses the same native surface/prefix result in its own preserved state loop.
 original_replay=TypedAnalyzer.realizable_events
 rt=ast.parse(textwrap.dedent(inspect.getsource(original_replay)));rc=0
 class ReplayTransform(ast.NodeTransformer):
  def visit_For(self,node):
   nonlocal rc
   if ast.unparse(node.target)=="(n, logical_pos, events)":
    body=node.body
    starts=[i for i,s in enumerate(body) if isinstance(s,ast.Assign) and ast.unparse(s.targets[0])=="(stem, rules)"]
    if not starts:return self.generic_visit(node)
    assert len(starts)==1;start=starts[0]
    assert ast.unparse(body[start+1])=="surface = stem + row['surface']"
    assert isinstance(body[start+2],ast.If) and ast.unparse(body[start+2].test)=="not self._prefix_ok(n, entry, row, mid, surface, target)"
    replacements=ast.parse("stem,rules,surface,ok=_p77_replay_surface(n,entry,row,mid,target)\nif not ok:continue").body
    node.body=body[:start]+replacements+body[start+3:];rc+=1;return node
   return self.generic_visit(node)
 rt=ReplayTransform().visit(rt);assert rc==1
 ast.fix_missing_locations(rt);rs=dict(original_replay.__globals__,_p77_replay_surface=replay_step)
 exec(compile(rt,"<p77-native-surface-replay>","exec"),rs)
 p._initial=MethodType(initial,p);p.analyze=MethodType(analyze,p);p.realizable_events=MethodType(rs["realizable_events"],p);m.clear_caches()
 def restore():
  p.analyze=lexical_analyze
  if had_initial:p._initial=old_initial
  else:del p._initial
  if had_replay:p.realizable_events=old_replay
  else:del p.realizable_events
  restore_lexical()
 return restore,counter