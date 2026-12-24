from common import *
def check(snapshot,before=None,after=None):
 scopes={x['label']:x for x in snapshot['scopes']};e=snapshot['counters'];root=scopes['ROOT']
 assert sum(s['self_ns'] for s in scopes.values())==root['inclusive_ns']==snapshot['self_total_ns']
 assert all(0<=s['self_ns']<=s['inclusive_ns'] for s in scopes.values())
 assert 0<=snapshot['max_depth']<=32
 if before is not None:
  req=root['calls'];ph=e['prepared_fast_hits'];sh=e['serialized_hits'];pm=e['provider_misses']
  assert req==ph+sh+pm
  assert scopes['PREPARED_CACHE']['calls']==req
  assert scopes['CANDIDATE_CACHE']['calls']==req-ph==scopes['SERIALIZED_SCAN']['calls']
  assert scopes['SERIALIZED_PARSE']['calls']==sh
  assert scopes['PROVIDER']['calls']==pm==scopes['SEARCH_API']['calls']==scopes['SEARCH_STATS_JSON']['calls']-scopes['REPLAY_API']['calls']
  assert scopes['PROVIDER_SEARCH_PARSE']['calls']==pm
  assert e['native_analyses']==e['search_analyses']
  assert after['candidate_cache']['hits']-before['candidate_cache']['hits']==ph+sh
  assert after['candidate_cache']['misses']-before['candidate_cache']['misses']==pm
  assert after['phase_seconds'][1]*1e9+1000>=root['inclusive_ns']
 return True
