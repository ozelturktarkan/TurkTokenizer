from common import *
from profiler_checks import check
a=Native('baseline.exe');b=Native(str(PREV/'bin/candidate.exe'));digest=hashlib.sha256()
try:
 for row in read(P82/'fixtures/corpus.json')[:84]:
  x=a.call('encode',text=row['text']);y=b.call('encode',text=row['text']);assert x['wire']==y['wire'];digest.update(bytes.fromhex(x['wire']))
finally:a.close();b.close()
assert digest.hexdigest()=='419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353'
write(BASE/'results/reference-validation.json',dict(status='PASS',documents=84,wire_sha256=digest.hexdigest()))
a=Native('baseline.exe');b=Native('profile.exe');raws=list(dict.fromkeys([r['text'] for r in read(P82/'fixtures/edges.json')['raws']]+[r['text'] for r in read(P82/'fixtures/smoke.json')]+['','123',"'ev","ev''de",'🙂','İĞDIR','evlerimizden']))
records=[];digest=hashlib.sha256()
try:
 for text in raws:
  for limits in [[20000,256,20],[0,256,20],[10,2,2],[20000,256,0]]:
   x=a.call('raw_analysis',text=text,limits=limits);y=b.call('raw_analysis',text=text,limits=limits);assert x==y,(text,limits)
   digest.update(json.dumps(x,ensure_ascii=False,sort_keys=True).encode());records.append(dict(text=text,limits=limits,stats=x['stats']))
 # Raw search scopes outside a phase1 root must be ignored.
 q=b.call('candidate_profile');check(q);assert all(s['calls']==0 for s in q['scopes'])

 active=[]
 for text in ['', '123', "'ev",'evlerimizden','yazdıklarımızdan','evdeydiler','kitap','gelemediklerimizden']:
  for limits in [[20000,256,20],[0,256,20],[10,2,2],[20000,256,0]]:
   b.call('candidate_profile_reset');x=a.call('raw_analysis',text=text,limits=limits);y=b.call('raw_analysis_profiled',text=text,limits=limits);assert x==y,(text,limits)
   q=b.call('candidate_profile');check(q,raw_root=True)
   assert {z['label']:z for z in q['scopes']}['ROOT']['calls']==1
   raw=x['stats']
   for key,field in [('seed_entries','seed_entries'),('allowed_entries','allowed_entries'),('visited','visited_nodes'),('expansions','expansions'),('replay_steps','replay_steps'),('analyses','analyses')]:assert q['counters']['search_'+key]==raw[field]
   assert q['counters']['search_rule_attempts']==raw['audit'][0] and q['counters']['search_rule_passes']==raw['audit'][9]
   if text=='evlerimizden' and limits[0]==0:assert raw['visited_nodes']==1 and raw['expansions']==0
   active.append(dict(text=text,limits=limits,stats=raw,profile=q))
 b.call('candidate_profile_reset')
 try:b.call('raw_analysis_profiled',text='evlerimizden',limits=[20001,256,20])
 except ValueError as error:assert 'frozen search limit range' in str(error)
 else:raise AssertionError('Out-of-range diagnostic limit accepted')
 rejected=b.call('candidate_profile');check(rejected,raw_root=True);assert rejected['scopes'][0]['calls']==1
 b.call('candidate_profile_reset')
 checks=[]
 for limit in [0,4194304]:
  c=Native('profile.exe',limit);c.call('init')
  try:
   for rep in range(2):
    c.call('reset_profile');c.call('candidate_profile_reset');before=c.call('stats')
    for text in ['evlerimizden','evlerimizden',"Ankara'da",'xyzabc','geldim','Geldim!']:c.call('encode',text=text)
    after=c.call('stats');p=c.call('candidate_profile');check(p,before,after);checks.append(dict(limit=limit,rep=rep,before=before,after=after,profile=p))
  finally:c.close()
 # Deliberately force both successful cache paths, including prepared-oversize fallback.
 c=Native('profile.exe');c.call('init');out=c.call('candidates',text='evlerimizden');assert out['paths']
 json_charge=c.call('stats')['candidate_cache']['payload_bytes']
 try:
  for expected_key in ['serialized_hits','prepared_fast_hits']:
   c.call('reset_profile');c.call('candidate_profile_reset');before=c.call('stats');c.call('encode',text='evlerimizden');after=c.call('stats');q=c.call('candidate_profile');check(q,before,after);assert q['counters'][expected_key]==1 and q['counters']['provider_misses']==0
   checks.append(dict(case=expected_key,before=before,after=after,profile=q))
 finally:c.close()
 c=Native('profile.exe',json_charge+1);c.call('init');c.call('reset_profile');c.call('candidate_profile_reset');before=c.call('stats')
 try:
  for _ in range(3):c.call('encode',text='evlerimizden')
  after=c.call('stats');q=c.call('candidate_profile');check(q,before,after);assert q['counters']['serialized_hits']==2 and q['counters']['prepared_fast_hits']==0 and q['counters']['provider_misses']==1
  checks.append(dict(case='prepared_oversize_serialized_hits',before=before,after=after,profile=q))
  raw=a.call('raw_analysis',text='evlerimizden')['stats']
  for key,field in [('seed_entries','seed_entries'),('allowed_entries','allowed_entries'),('visited','visited_nodes'),('expansions','expansions'),('replay_steps','replay_steps'),('analyses','analyses')]:assert q['counters']['search_'+key]==raw[field]
  assert q['counters']['search_rule_attempts']==raw['audit'][0] and q['counters']['search_rule_passes']==raw['audit'][9]
 finally:c.close()
finally:a.close();b.close()
write(BASE/'results/diagnostic-validation.json',dict(status='PASS',raw_cases=len(records),raw_output_stats_sha256=digest.hexdigest(),records=records,active_root_cases=active,active_limit_rejection=rejected,profile_checks=checks))
print('DIAGNOSTIC PARITY PASS',len(records),flush=True)
