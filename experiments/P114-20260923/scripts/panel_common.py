from common import *
from memory import memory
from profiler_checks import check
EXPECTED='419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353'
LIMITS={'4':4194304,'8':8388608,'bpe':4194304}
def pass84(n,arm,label,profile=False):
 rows=read(P82/'fixtures/corpus.json')[:84];bpe=arm=='bpe';limit=LIMITS[arm]
 if not bpe:n.call('reset_profile')
 if profile:n.call('candidate_profile_reset')
 before=n.call('stats') if not bpe else None
 if not bpe and label=='first84':assert before['candidate_cache']['entries']==before['candidate_cache']['hits']==before['candidate_cache']['misses']==0
 outputs=[];start=time.perf_counter()
 for row in rows:outputs.append(n.call('bpe' if bpe else 'encode',text=row['text']))
 elapsed=time.perf_counter()-start
 after=n.call('stats') if not bpe else None
 q=n.call('candidate_profile') if profile else None
 if profile:check(q,before,after)
 mem=memory(n.p.pid)
 digest=hashlib.sha256();positions=bytes_count=0;analysis=representation=0.
 for out in outputs:
  if bpe:
   packed=struct.pack('<'+'I'*len(out),*out);positions+=len(out);bytes_count+=len(packed)
  else:
   packed=bytes.fromhex(out['wire']);positions+=out['positions'];bytes_count+=out['bytes'];analysis+=out['analysis_seconds'];representation+=out['representation_seconds']
  digest.update(packed)
 expected=read(BASE/'results/bpe-validation.json')['ids_sha256'] if bpe else EXPECTED
 assert digest.hexdigest()==expected and (positions,bytes_count)==((18310,73240) if bpe else (15940,77913))
 hits=misses=None
 if not bpe:
  c=after['candidate_cache'];assert c['payload_limit']==limit and c['payload_bytes']<=limit and c['entries']<=1024
  hits=c['hits']-before['candidate_cache']['hits'];misses=c['misses']-before['candidate_cache']['misses'];assert hits+misses==8426
 return dict(label=label,rpc_seconds=elapsed,analysis_seconds=analysis,representation_seconds=representation,positions=positions,serialized_bytes=bytes_count,output_sha256=digest.hexdigest(),before=before,after=after,cache_hits=hits,provider_misses=misses,native_memory=mem,profile=q)
def worker(arm,i,profile=False):
 limit=LIMITS[arm];t=time.perf_counter();n=Native('profile.exe' if profile else 'runtime.exe',limit);assert n.call('bpe',text='')==[]
 ready=time.perf_counter()-t;ready_memory=memory(n.p.pid);t=time.perf_counter()
 if arm!='bpe':n.call('init')
 init=time.perf_counter()-t;init_memory=memory(n.p.pid)
 try:
  runs=[pass84(n,arm,label,profile) for label in ['first84','repeat1','repeat2','repeat3']]
  write(BASE/'results'/f'{"diagnostic" if profile else "timing"}-{arm}-{i}.json',dict(arm=arm,run=i,pid=n.p.pid,cache_limit_bytes=limit,spawn_ready_seconds=ready,init_seconds=init,first_with_ready_init_seconds=ready+init+runs[0]['rpc_seconds'],ready_memory=ready_memory,init_memory=init_memory,runs=runs,scope='Fixed84development corpus; firstpass starts with empty candidatecache but may reuse withinpanel; warm84 does not guaranteehits. Same serialRPC. Hash/snapshot/memory reads outside clock. NoOScacheflush. NativePID only. Diagnostic timings not primary performance; TT fusedwire vs BPE flatIDs not equalLLMwork.'))
 finally:n.close()
