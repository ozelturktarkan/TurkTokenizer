from common import *
import statistics as st,datetime

def med(xs):return float(st.median(xs))
def run():
 bench={}
 for arm in ['baseline','mapped','fast','bpe','bpe_rust']:
  files=[read(BASE/'results'/f'benchmark-{arm}-{s}.json') for s in [8301,8302,8303]];warm=[t for b in files for t in b['timings'][1:]];first=[b['timings'][0] for b in files]
  assert all(t['probability_max_error']<1e-5 for b in files for t in b['timings'])
  v=dict(processes=3,warm_samples=9,positions=warm[0]['positions'],serialized_bytes=warm[0]['serialized_bytes'],load_plus_first_seconds=med([b['model_load_seconds']+b['tokenizer_load_seconds']+b['timings'][0]['total_seconds'] for b in files]),first_total_seconds=med([t['total_seconds'] for t in first]),warm_seconds={key:med([t[key] for t in warm]) for key in ['total_seconds','encoding_seconds','p82_analysis_seconds','representation_seconds','feature_tensor_seconds','model_seconds']},warm_total_range_seconds=[min(t['total_seconds'] for t in warm),max(t['total_seconds'] for t in warm)],host_rss_mib=med([t['host']['rss_mib'] for t in warm]),rss_sum_mib=med([t['rss_sum_mib'] for t in warm]))
  if arm!='bpe':v['native_memory']={k:med([t['native'][k] for t in warm]) for k in ['rss_mib','peak_rss_mib','private_commit_mib','peak_private_commit_mib']}
  if arm not in ['bpe','bpe_rust']:
   v['warm_phase_seconds']=[med([t['stats']['phase_seconds'][i] for t in warm]) for i in range(5)]
   v['warm_cache']=warm[-1]['stats']['candidate_cache']
  bench[arm]=v
 panel={};digests=set()
 for arm in ['baseline','fast']:
  files=[read(BASE/'results'/f'panel-{arm}-{i}.json') for i in range(3)];v={}
  for repeat in [0,1]:
   rows=[b['runs'][repeat] for b in files];digests.update(r['wire_sha256'] for r in rows)
   v['first' if repeat==0 else 'repeat']=dict(seconds=med([r['rpc_seconds'] for r in rows]),seconds_range=[min(r['rpc_seconds'] for r in rows),max(r['rpc_seconds'] for r in rows)],analysis_seconds=med([r['analysis_seconds'] for r in rows]),representation_seconds=med([r['representation_seconds'] for r in rows]),phase_seconds=[med([r['stats']['phase_seconds'][i] for r in rows]) for i in range(5)],memory={k:med([r['memory'][k] for r in rows]) for k in ['rss_mib','peak_rss_mib','private_commit_mib','peak_private_commit_mib']},cache_hits=rows[0]['cache_hits'],cache_misses=rows[0]['cache_misses'])
   assert len({(r['cache_hits'],r['cache_misses']) for r in rows})==1
  panel[arm]=v
 assert len(digests)==1
 for repeat in ['first','repeat']:
  assert (panel['baseline'][repeat]['cache_hits'],panel['baseline'][repeat]['cache_misses'])==(panel['fast'][repeat]['cache_hits'],panel['fast'][repeat]['cache_misses'])
 quality=read(BASE/'results/classifier-reuse.json');behavior=read(BASE/'results/behavior-validation.json');assert quality['status']==behavior['status']=='PASS'
 old=read(P85/'summary.json');base=bench['baseline']['warm_seconds']['total_seconds'];fast=bench['fast']['warm_seconds']['total_seconds'];bpe=bench['bpe']['warm_seconds']['total_seconds']
 result=dict(stage='P86',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),benchmark_14=bench,benchmark_84=panel,gains=dict(warm_e2e_speedup=base/fast,warm_e2e_time_reduction_percent=100*(1-fast/base),first_with_load_time_reduction_percent=100*(1-bench['fast']['load_plus_first_seconds']/bench['baseline']['load_plus_first_seconds']),panel_first_speedup=panel['baseline']['first']['seconds']/panel['fast']['first']['seconds'],panel_repeat_speedup=panel['baseline']['repeat']['seconds']/panel['fast']['repeat']['seconds'],fast_vs_bpe_warm_time_ratio=fast/bpe),validation=behavior['counts'],quality=dict(mean_macro_f1={arm:st.mean([r['macro_f1'] for r in quality['models'] if r['arm']==arm]) for arm in ['fused_sum','fused_proj']},all_six_models_probability_difference=0,scope='Existing 400-comment development set; unchanged P85 predictions, no new accuracy evidence'),preserved_positions=old['positions'],all_f32_weights_unchanged=True,public_default_changed=False,new_independent_accuracy_claim=False,accuracy_superiority_demonstrated=False,bpe_overall_superiority_demonstrated=False,closed_test_used=False)
 write(BASE/'summary.json',result);print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':run()