from common import *
from memory import memory
from profiler_checks import check
EXPECTED='419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353'
def pass84(n,arm,label,profile=False,seed=118202600):
 rows=read(P82/'fixtures/corpus.json')[:84];bpe=arm=='bpe'
 if not bpe:n.call('reset_profile');n.call('reset_filter');n.call('reset_allowed')
 if profile:n.call('candidate_profile_reset')
 if arm=='candidate':n.call('rule_sample_reset',seed=seed)
 before=n.call('stats') if not bpe else None
 if not bpe and label=='first84':assert before['candidate_cache']['entries']==before['candidate_cache']['hits']==before['candidate_cache']['misses']==0
 outputs=[];start=time.perf_counter()
 for row in rows:outputs.append(n.call('bpe' if bpe else 'encode',text=row['text']))
 elapsed=time.perf_counter()-start
 after=n.call('stats') if not bpe else None
 q=n.call('candidate_profile') if profile else None
 sample=n.call('rule_sample') if arm=='candidate' else None
 if profile:check(q,before,after)
 mem=memory(n.p.pid);info=n.call('filter_plan_info');filter_info=n.call('filter_info');allowed_info=n.call('allowed_info')
 digest=hashlib.sha256();positions=bytes_count=0;analysis=representation=0.
 for out in outputs:
  if bpe:packed=struct.pack('<'+'I'*len(out),*out);positions+=len(out);bytes_count+=len(packed)
  else:packed=bytes.fromhex(out['wire']);positions+=out['positions'];bytes_count+=out['bytes'];analysis+=out['analysis_seconds'];representation+=out['representation_seconds']
  digest.update(packed)
 expected=read(BASE/'results/bpe-validation.json')['ids_sha256'] if bpe else EXPECTED
 assert digest.hexdigest()==expected and (positions,bytes_count)==((18310,73240) if bpe else (15940,77913))
 if not bpe:assert after['candidate_cache']['payload_limit']==4194304 and after['candidate_cache']['payload_bytes']<=4194304 and after['candidate_cache']['entries']<=1024
 return dict(label=label,rpc_seconds=elapsed,analysis_seconds=analysis,representation_seconds=representation,positions=positions,serialized_bytes=bytes_count,output_sha256=digest.hexdigest(),before=before,after=after,native_memory=mem,filter_plan_info=info,filter_info=filter_info,allowed_info=allowed_info,profile=q,sample=sample)
def worker(arm,i,profile=False):
 executable=('profile' if arm=='candidate' else 'baseline_profile') if profile else ('baseline' if arm=='bpe' else arm)
 t=time.perf_counter();n=Native(executable+'.exe');assert n.call('bpe',text='')==[]
 ready=time.perf_counter()-t;ready_memory=memory(n.p.pid);assert n.call('filter_plan_info')[1]==0
 t=time.perf_counter()
 if arm!='bpe':n.call('init')
 init=time.perf_counter()-t;init_memory=memory(n.p.pid);assert n.call('filter_plan_info')[1]==0
 try:
  runs=[pass84(n,arm,label,profile,118202600+1009*i+31*j) for j,label in enumerate(['first84','repeat1','repeat2','repeat3'])]
  write(BASE/'results'/f'{"diagnostic" if profile else "timing"}-{arm}-{i}.json',dict(arm=arm,run=i,pid=n.p.pid,cache_limit_bytes=4194304,spawn_ready_seconds=ready,init_seconds=init,first_with_ready_init_seconds=ready+init+runs[0]['rpc_seconds'],ready_memory=ready_memory,init_memory=init_memory,runs=runs,scope='Fixed84 reused development texts. Serial sameRPC; stats, hash, plan inspection and memory outside pass timer. Lazy plan verified uninitialized before first84. First84 may reuse within panel; no OS cache flush. Diagnostic timings descriptive only, excluded from primary comparisons. NativePID memory only; plan sizes exclude allocator overhead. TT fusedwire vs BPE flatIDs not equalLLMwork.'))
 finally:n.close()
