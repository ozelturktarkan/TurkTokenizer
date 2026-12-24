from common import *
def check(snapshot,before=None,after=None,raw_root=False):
 scopes={x['label']:x for x in snapshot['scopes']};e=snapshot['counters'];root=scopes['ROOT']
 assert sum(s['self_ns'] for s in scopes.values())==root['inclusive_ns']==snapshot['self_total_ns']
 assert all(0<=s['self_ns']<=s['inclusive_ns'] for s in scopes.values())
 assert 0<=snapshot['max_depth']<=32
 tree={'ROOT':['PREPARED_CACHE','CANDIDATE_CACHE'],'CANDIDATE_CACHE':['SERIALIZED_SCAN','SERIALIZED_PARSE','PROVIDER','CACHE_ADMISSION'],'PROVIDER':['SEARCH_API','PROVIDER_SEARCH_PARSE','ANNOTATION','PROJECT_PATHS','PROVIDER_FILTER'],'ANNOTATION':['ANNOTATION_LOOKUP','ANNOTATION_PARSE'],'PROVIDER_FILTER':['REPLAY_API','REPLAY_PARSE'],'CACHE_ADMISSION':['CACHE_DUMP']}
 tree['SEARCH_RULE_LOOP']=['SEARCH_CHILDREN_PUSH']
 if raw_root:
  tree['ROOT']=['SEARCH_API'];del tree['PROVIDER']
 for parent,children in tree.items():
  assert scopes[parent]['inclusive_ns']==scopes[parent]['self_ns']+sum(scopes[c]['inclusive_ns'] for c in children),parent
 children=['SEED_FETCH','ANALYSIS_RECORD_BUILD','SEARCH_OUTPUT_JSON','SEARCH_STATS_JSON','SEARCH_RAW_JSON','REPLAY_OUTPUT_JSON']+['SEARCH_PREFILTER','SEARCH_SEED_ALLOWED','SEARCH_INITIAL_STATE','SEARCH_STATE_VISIT','SEARCH_FINAL_CHECK','SEARCH_RULE_LOOP','SEARCH_FOUND_INSERT','SEARCH_RESULT_SORT']
 assert sum(scopes[k]['inclusive_ns']-scopes[k]['self_ns'] for k in ['SEARCH_API','REPLAY_API'])==sum(scopes[k]['inclusive_ns'] for k in children)

 assert scopes['SEARCH_PREFILTER']['calls']==scopes['SEED_FETCH']['calls']==scopes['SEARCH_RESULT_SORT']['calls']
 assert e['search_allowed_entries']<=scopes['SEARCH_SEED_ALLOWED']['calls']<=e['search_seed_entries']
 assert scopes['SEARCH_INITIAL_STATE']['calls']==e['search_allowed_entries']
 assert scopes['SEARCH_STATE_VISIT']['calls']>=e['search_visited']
 assert scopes['SEARCH_RULE_LOOP']['calls']==e['search_expansions']
 assert scopes['SEARCH_CHILDREN_PUSH']['calls']==e['search_rule_passes']
 assert scopes['SEARCH_FINAL_CHECK']['calls']>=scopes['SEARCH_FOUND_INSERT']['calls']==scopes['ANALYSIS_RECORD_BUILD']['calls']>=e['search_analyses']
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
