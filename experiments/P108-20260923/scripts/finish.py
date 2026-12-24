from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [PREV,P105,P101]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if not (PREV/'src/engine'/p.name).exists() or sha(p)!=sha(PREV/'src/engine'/p.name))==['lib.rs','surface.rs']
 oracle=read(BASE/'results/phonetic-oracle.json');assert oracle['status']=='PASS' and oracle['counts']['wire_documents']==2084 and oracle['corpus_checks']['phonetic_identity_calls']>0 and all(x>0 for x in oracle['synthetic_checks'].values())

 assert oracle['synthetic_checks']['all_unicode_scalars']==1112064
 assert oracle['synthetic_checks']['scalar_contexts']==1112064
 assert oracle['synthetic_checks']['accepted_alphabet_pairs']==21316
 assert oracle['synthetic_checks']['identity_alphabet_pairs']==11664
 for arm in ['baseline','oracle','fast']:
  for group,count in [('raws',86),('budgets',288),('candidates',86),('full_edge_audits',32)]:assert oracle['counts'][arm+'_'+group]==count

 results={}
 for arm in ['baseline','fast','bpe']:
  rr=[read(BASE/'results'/f'benchmark-{arm}-{seed}.json') for seed in [8301,8302,8303]];assert all(len(r['timings'])==21 for r in rr);early=[x for r in rr for x in r['timings'][1:4]];steady=[x for r in rr for x in r['timings'][-6:]]
  assert all(t['probability_max_error']<1e-5 for r in rr for t in r['timings'])
  if arm=='fast':assert all(x['stats']['candidate_cache']['payload_bytes']<=4194304 for r in rr for x in r['timings'])
  results[arm]=dict(early_warm_total_seconds=st.median(x['total_seconds'] for x in early),steady_warm_total_seconds=st.median(x['total_seconds'] for x in steady),steady_encoding_seconds=st.median(x['encoding_seconds'] for x in steady),first_encoding_seconds=st.median(r['timings'][0]['encoding_seconds'] for r in rr),first_with_load_seconds=st.median(r['model_load_seconds']+r['tokenizer_load_seconds']+r['timings'][0]['total_seconds'] for r in rr),native_rss_mib=st.median(x['native']['rss_mib'] for x in steady) if arm!='bpe' else None,native_private_commit_mib=st.median(x['native']['private_commit_mib'] for x in steady) if arm!='bpe' else None,host_rss_mib=st.median(x['host']['rss_mib'] for x in steady),host_private_commit_mib=st.median(x['host']['private_commit_mib'] for x in steady),early_samples=9,steady_samples=18,processes=3,positions=steady[0]['positions'],wire_bytes=steady[0]['serialized_bytes'],steady_range_seconds=[min(x['total_seconds'] for x in steady),max(x['total_seconds'] for x in steady)],final_cache=rr[-1]['timings'][-1]['stats']['candidate_cache'] if arm!='bpe' else None)
 panel={};digests=set()
 for arm in ['baseline','fast']:
  rr=[read(BASE/'results'/f'panel-{arm}-{i}.json') for i in range(3)]
  for r in rr:
   for x in r['runs']:
    digests.add(x['wire_sha256'])
    if arm=='fast':assert x['stats']['candidate_cache']['payload_bytes']<=4194304
  panel[arm]={name:st.median(r['runs'][index]['rpc_seconds'] for r in rr) for index,name in enumerate(['first_seconds','repeat_seconds'])}
  panel[arm].update(rss_mib=st.median(r['runs'][1]['memory']['rss_mib'] for r in rr),private_commit_mib=st.median(r['runs'][1]['memory']['private_commit_mib'] for r in rr),repeat_cache_misses=st.median(r['runs'][1]['cache_misses'] for r in rr),repeat_cache_hits=st.median(r['runs'][1]['cache_hits'] for r in rr),positions=15940,wire_bytes=77913,final_cache=rr[-1]['runs'][-1]['stats']['candidate_cache'])
 assert len(digests)==1
 summary=dict(phonetic_oracle=oracle,continuation_mode='manual_single_experiment',stage='P108',baseline_stage='P107',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,rule_data_and_value_semantics_unchanged=True,ranker_gate_runtime_numeric_source_unchanged=True,borrowed_static_context_keys=True,full_context_values_and_order_exact=True,raw_search_work_counters_exact=True,json_source_unchanged=True,allocation_capacities_may_change=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Review P108 speed, memory and equality results with user. Do not start P109 automatically.')






 cache_equal=[]
 for seed in [8301,8302,8303]:
  a=read(BASE/'results'/f'benchmark-baseline-{seed}.json')['timings'];b=read(BASE/'results'/f'benchmark-fast-{seed}.json')['timings']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 for i in range(3):
  a=read(BASE/'results'/f'panel-baseline-{i}.json')['runs'];b=read(BASE/'results'/f'panel-fast-{i}.json')['runs']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 summary.update(candidate_cache_statistics_equal=all(cache_equal),cache_comparisons=len(cache_equal),diagnostic_basis='P105',guarded_last_vowel_scan=True,guarded_phonetic_identity_copy=True)
 assert len(cache_equal)==69
 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P108 — Gereksiz fonetik dönüşümü atlama

P107 temelinde yalnız surface.rs phonetic: tüm karakterler büyük harf içermeyen ASCII veya küçük Türkçe çğıöşü ise eski dönüşümün çıktısı girdinin aynısıdır; gerekli String doğrudan kopyalanır. Büyük harf/şapkalı harf/birleşik işaret/diğer Unicode için eski NFC/lower/phonetic ifadesi çalışır. P107 last_vowel, Unicode14 tabloları, kural, arama, aday/puan/ID/f32 aynı. lib.rs yalnız tanı sayacı dönüş boyutu değişti. Kalıcı cache yok; String tahsisi devam eder. Tanı ölçümleri üretim zamanlamasına dahil değildir.


Sentetik kontroller: {oracle['synthetic_checks']}.
2084 metinde eski ifadeyle tek tek karşılaştırılmış çağrılar: {oracle['corpus_checks']}.
86 raw/288 bütçe/86 aday/32 edge tam arama iş sayacı eşitliği,2084 ID/wire/UTF8/unfuse ve484 tam audit,cache,Send+Sync geçti.
Bu bir davranış koruma deneyi; bağımsız morfolojik doğruluk veya BPE kalite üstünlüğü deneyi değil. Kapalı TEST kullanılmadı.

| Kol (baseline=P107) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3 taze süreç/kol, seri/dönüşümlü; ilk+20sıcak; ortak Python/NumPy başlangıcı hariç; OS dosya önbelleği temizlenmedi.
P107/P108 sıcak hız oranı {summary['steady_speedup_vs_baseline']:.4f}.
84metin ilk/tekrar P107 {panel['baseline']['first_seconds']:.4f}/{panel['baseline']['repeat_seconds']:.4f}s;P108 {panel['fast']['first_seconds']:.4f}/{panel['fast']['repeat_seconds']:.4f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.4f}.
14metin sıcak kodlama P108 {results['fast']['steady_encoding_seconds']*1000:.3f}ms/BPE {results['bpe']['steady_encoding_seconds']*1000:.3f}ms; uçtan uca oran {summary['steady_time_ratio_vs_bpe']:.4f}. Rust çağrı/aktarım maliyeti dahil.

14 native RSS/private P107 {results['baseline']['native_rss_mib']:.3f}/{results['baseline']['native_private_commit_mib']:.3f}MiB;P108 {results['fast']['native_rss_mib']:.3f}/{results['fast']['native_private_commit_mib']:.3f}MiB.
84tekrar native RSS/private P107 {panel['baseline']['rss_mib']:.3f}/{panel['baseline']['private_commit_mib']:.3f}MiB;P108 {panel['fast']['rss_mib']:.3f}/{panel['fast']['private_commit_mib']:.3f}MiB.
Ölçümlerde69 cache istatistik eşitliği: {summary['candidate_cache_statistics_equal']}. Konum ve bayt sayıları değişmedi.

Kullanıcının23Eylül talimatı: tek tek deney. Otomatik devam disabled; P108 sonucu raporlanır, sonraki deney için kullanıcı beklenir. Genel hedef doğrulanmadı; kararlı P21 korunur.
"""
 note=f"""# P108 — Fonetik dönüşüm kimlik yolu
Deney {BASE}. P107 temeli; surface.rs lowercase Turkish/ASCII identity copy ve lib.rs yalnız cfg tanı sayaç boyutu.
{oracle['synthetic_checks']} kontrolleri,2084metin/484audit ve raw/bütçe/edge/cache eşitliği geçti.
Sıcak hız {summary['steady_speedup_vs_baseline']:.4f};84tekrar hız {summary['panel_repeat_speedup_vs_baseline']:.4f}.
Kullanıcı23Eylül tek tek ilerleme istedi. completion-controller-v1/control.json enabled=false.
P109 veya yeni otomatik devam başlatma; sonucu değerlendir ve kullanıcı yönlendirmesini bekle.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P108.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P108.md')]=sha(ROOT/'DEVAM-NOKTASI-P108.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P108',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),diagnostic_receipt_sha256=sha(P105/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(status='AWAITING_USER',last_completed=BASE.name,current_phase='P108 sealed; await user; automatic continuation disabled',active_process=None,automation_status='PAUSED',continuation_mode='manual_single_experiment',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 control_path=BASE.parent/'completion-controller-v1/control.json';control=read(control_path)
 assert control['enabled'] is False and control['manual_experiment']==str(BASE)
 control.pop('manual_experiment');control['last_manual_experiment']=BASE.name
 tmp=control_path.with_suffix('.new');tmp.write_text(json.dumps(control,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,control_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
