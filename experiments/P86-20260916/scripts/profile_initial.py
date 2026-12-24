from common import *
import statistics

def run():
 native=Native();load=native.call('init');rows=read(P80/'data/task-eval.json')[:14];cache=prepared();phases=[]
 for repeat in range(4):
  native.call('reset_profile');before=native.call('stats')['candidate_cache'];elapsed=analysis=representation=0.
  for r in rows:
   t=time.perf_counter();out=native.call('encode',text=r['text']);elapsed+=time.perf_counter()-t;analysis+=out['analysis_seconds'];representation+=out['representation_seconds'];assert out['wire']==wire(fuse(cache[r['id']]['space'])).hex()
  stats=native.call('stats');phase=stats['phase_seconds'];unaccounted=analysis-sum(phase);c=stats['candidate_cache']
  result=dict(repeat=repeat,rpc_seconds=elapsed,analysis_seconds=analysis,representation_seconds=representation,phase_seconds=dict(zip(['raw_boundary','candidates','encoding_checks_and_ranking','admission_gate','physical_encoding'],phase)),outside_phase_seconds=unaccounted,candidate_cache_hits=c['hits']-before['hits'],candidate_cache_misses=c['misses']-before['misses'],cache=c);phases.append(result);print(json.dumps(result),flush=True)
 native.close();write(BASE/'results/initial-profile.json',dict(status='PASS',load_seconds=load,documents=[r['id'] for r in rows],runs=phases,source='Frozen P82 rlib; existing phase_ns counters; no behavior changes',os_file_cache_flushed=False))
if __name__=='__main__':run()