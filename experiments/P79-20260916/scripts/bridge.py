from p79_support import *
from bridge_previous import install_lexical
import copy
from types import MethodType

def install(m,c):
 from surface_search_p11 import PathIdentitySearchMixin
 from typed_candidates_p21 import Analyzer as TypedAnalyzer
 p=m._provider._provider;reference=copy.copy(p);reference._cache={}
 if "_transition" in p.__dict__:reference._transition=MethodType(p._transition.__func__,reference)
 restore_lexical,counter=install_lexical(m,c)
 names=["analyze","realizable_events","_initial","_final_ok","_transition","_context","_next_ok","_local_ok","_changed_stem","_classes","_prefix_ok"]
 old={k:(k in p.__dict__,getattr(p,k)) for k in names}
 counter.update(raw_analysis_checks=0,raw_visited_nodes=0,raw_budget_stops=0,replay_checks=0,forbidden_python_a1_calls=0,raw_cache_hits=0)
 peaks={"max_stack","max_seen","max_live_histories"}
 def record(stats):
  assert stats["live_histories_after"]==0,stats
  for k,v in stats.items():
   if k=="audit":
    for label,n in zip(AUDIT_KEYS,v):counter["native_rule_"+label]=counter.get("native_rule_"+label,0)+n
   elif k in peaks:counter["native_"+k]=max(counter.get("native_"+k,0),v)
   else:counter["native_"+k]=counter.get("native_"+k,0)+v
 def analyze(self,raw):
  if raw in self._cache:actual=self._cache[raw];counter["raw_cache_hits"]+=1
  else:
   actual,stats=c.search(raw,(self.max_nodes,self.max_candidates,self.max_steps));record(stats)
   if "visited_nodes" in actual:self._cache[raw]=actual
  reference._cache.clear();expected=PathIdentitySearchMixin.analyze(reference,raw)
  identical(actual,expected,"P79 complete native raw analysis")
  counter["raw_analysis_checks"]+=1;counter["raw_visited_nodes"]+=actual.get("visited_nodes",0);counter["raw_budget_stops"]+=not actual.get("search_complete",True)
  return actual
 def replay(self,raw,path):
  actual,stats=c.replay(raw,path);record(stats)
  expected=TypedAnalyzer.realizable_events(reference,raw,path)
  identical(actual,expected,"P79 typed replay event set");counter["replay_checks"]+=1;return actual
 def forbidden(self,*args,**kwargs):
  counter["forbidden_python_a1_calls"]+=1;raise AssertionError("P79 native A1 called a migrated Python helper")
 p.analyze=MethodType(analyze,p);p.realizable_events=MethodType(replay,p)
 for name in names[2:]:setattr(p,name,MethodType(forbidden,p))
 m.clear_caches()
 def restore():
  for name,(present,value) in old.items():
   if present:setattr(p,name,value)
   elif name in p.__dict__:delattr(p,name)
  restore_lexical()
 return restore,counter
