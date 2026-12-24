from p75_support import *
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

def install(m,c):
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
