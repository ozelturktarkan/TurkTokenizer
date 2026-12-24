from common import *
import statistics as st,datetime,shutil
def run():
 baseline_stage=PREV.name.split('-')[0]
 scope=read(BASE/'results/source-scope.json');assert len(scope['labels'])==26
 assert read(BASE/'results/source-scope.json')['production_copy_hash_identical']
 assert all(sha(p)==sha(PREV/'src/engine'/p.name) for p in (BASE/'src/engine').glob('*.rs'))
 audit=read(BASE/'results/audit-validation.json');assert audit['status']=='PASS' and audit['full_audits']==26 and audit['edges']==dict(raws=86,budgets=288,candidates=86,texts=32) and audit['exact_raw_work_counters']
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [PREV,P104,P101]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 raw={}
 comparisons={}
 for label,repeat_count in [('14',21),('panel',2)]:
  for arm in ['baseline','profile']:
   records=[read(BASE/'results'/f'profile-{label}-{arm}-{run}.json') for run in range(3)]
   assert all(len(r['records'])==repeat_count for r in records)
   raw[label,arm]=records
  for i in range(3):
   aa=raw[label,'baseline'][i]['records'];bb=raw[label,'profile'][i]['records']
   for a,b in zip(aa,bb):
    assert a['wire_sha256']==b['wire_sha256']
    assert a['positions']==b['positions'] and a['wire_bytes']==b['wire_bytes']
    assert a['stats']['candidate_cache']==b['stats']['candidate_cache'],'Timers must not alter cache'
  def med(arm,index):
   rr=raw[label,arm];ss=[t for r in rr for t in (r['records'][-6:] if index=='steady' else [r['records'][index]])]
   return dict(seconds=st.median(t['rpc_and_validation_seconds'] for t in ss),native_rss_mib=st.median(t['memory']['rss_mib'] for t in ss),native_private_commit_mib=st.median(t['memory']['private_commit_mib'] for t in ss),samples=len(ss))
  comparisons[label]={arm:dict(first=med(arm,0),steady=med(arm,'steady') if label=='14' else med(arm,1)) for arm in ['baseline','profile']}
 groups={
 '14_first':[r['records'][0] for r in raw['14','profile']],
 '14_steady':[t for r in raw['14','profile'] for t in r['records'][-6:]],
 'panel_first':[r['records'][0] for r in raw['panel','profile']],
 'panel_repeat':[r['records'][1] for r in raw['panel','profile']]
 }
 stages={}
 for name,ss in groups.items():
  names=[r['name'] for r in ss[0]['stats']['deep_profile']]
  assert names==scope['labels'] and len(names)==26 and all([r['name'] for r in x['stats']['deep_profile']]==names for x in ss)
  assert all([r['calls'] for r in x['stats']['deep_profile']]==[r['calls'] for r in ss[0]['stats']['deep_profile']] for x in ss),name
  stages[name]=[dict(name=label,calls=st.median(s['stats']['deep_profile'][i]['calls'] for s in ss),seconds=st.median(s['stats']['deep_profile'][i]['seconds'] for s in ss)) for i,label in enumerate(names)]

 benchmark={}
 for arm in ['baseline','bpe']:
  rr=[read(BASE/'results'/f'benchmark-{arm}-{seed}.json') for seed in [8301,8302,8303]]
  assert all(len(r['timings'])==21 for r in rr)
  assert all(x['probability_max_error']<1e-5 for r in rr for x in r['timings'])
  early=[x for r in rr for x in r['timings'][1:4]];steady=[x for r in rr for x in r['timings'][-6:]]
  benchmark[arm]=dict(early_warm_total_seconds=st.median(x['total_seconds'] for x in early),steady_warm_total_seconds=st.median(x['total_seconds'] for x in steady),steady_encoding_seconds=st.median(x['encoding_seconds'] for x in steady),first_encoding_seconds=st.median(r['timings'][0]['encoding_seconds'] for r in rr),first_with_load_seconds=st.median(r['model_load_seconds']+r['tokenizer_load_seconds']+r['timings'][0]['total_seconds'] for r in rr),native_rss_mib=st.median(x['native']['rss_mib'] for x in steady) if arm=='baseline' else None,native_private_commit_mib=st.median(x['native']['private_commit_mib'] for x in steady) if arm=='baseline' else None,host_rss_mib=st.median(x['host']['rss_mib'] for x in steady),host_private_commit_mib=st.median(x['host']['private_commit_mib'] for x in steady),positions=steady[0]['positions'],wire_bytes=steady[0]['serialized_bytes'],processes=3,steady_samples=18,early_samples=9,steady_range_seconds=[min(x['total_seconds'] for x in steady),max(x['total_seconds'] for x in steady)])
 exact_encoded=sum(len(r['records'])*(84 if label=='panel' else 14) for (label,arm),rr in raw.items() for r in rr)
 assert exact_encoded==2772
 next_action=f'Keep {baseline_stage} as unchanged production research baseline; P105 src/profile is diagnostic only. Compare paired wall overhead and rule sub-stage durations/calls; choose one dominant cost in transition, surface feasibility, context construction or constraints for the next behavior-preserving experiment. Avoid stacking speculative tiny optimizations. Preserve all candidate/rule/score/ID/f32 semantics and closed TEST, with production BPE controls. General independent superiority remains unproven; continue through completion controller.'
 summary=dict(stage='P105',status='COMPLETE',engineering='PASS',kind='diagnostic_only',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reference_stage=baseline_stage,production_research_baseline=baseline_stage,instrumented_inclusive_stages=stages,paired_wall_controls=comparisons,validation=dict(full_audits=26,edge_checks=audit['edges'],exact_raw_work_counters=True,profile_call_counts_repeatable=True,exact_encoded_documents=exact_encoded,cache_statistics_equal=True,send_sync=True,production_source_hash_identical=True),uninstrumented_benchmark=benchmark,uninstrumented_time_ratio_vs_bpe=benchmark['baseline']['steady_warm_total_seconds']/benchmark['bpe']['steady_warm_total_seconds'],profile_wall_not_production_benchmark=True,public_default_changed=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,continuation_mode='experiment_completion',next_action=next_action)
 names=[r['name'] for r in stages['14_first']]
 table='\n'.join('| '+name+' | '+' | '.join(f"{stages[g][i]['seconds']*1000:.3f}" for g in ['14_first','14_steady','panel_first','panel_repeat'])+' |' for i,name in enumerate(names))
 wall_table='\n'.join(f"| {label} {phase} | {data['baseline'][phase]['seconds']*1000:.3f} | {data['profile'][phase]['seconds']*1000:.3f} | {data['profile'][phase]['seconds']/data['baseline'][phase]['seconds']:.3f} |" for label,data in comparisons.items() for phase in ['first','steady'])
 bpe_table='\n'.join(f"| {arm} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} | {r['positions']} | {r['wire_bytes']} |" for arm,r in benchmark.items())
 direct=['transition','surface_change','surface_prefix','next_constraints','exact_license','context_build','record_constraints']
 summary['rule_pipeline_stages']={g:sorted([x for x in stages[g] if x['name'] in direct],key=lambda x:x['seconds'],reverse=True) for g in ['14_first','panel_first','panel_repeat']}
 summary['profiler_storage']='Individual thread-local Cell counters; no full-array copy per sample. Timer overhead remains included in parent stages.'
 summary['timing_stage_count']=26
 calls_table='\n'.join('| '+name+' | '+' | '.join(str(stages[g][i]['calls']) for g in ['14_first','14_steady','panel_first','panel_repeat'])+' |' for i,name in enumerate(names))
 report=f"""# P105 — Kural araması alt aşamalarının maliyeti

Üretim araştırma referansı {baseline_stage}; seçili kararlı sürüm P21. src/engine, referansın hash-identical kopyasıdır. Yalnız src/profile içine 26 kapsayıcı süre/çağrı sayacı eklendi. Bu deney yeni hız kazancı iddiası taşımaz; daha büyük kalan maliyeti somut ölçümle seçmek içindir. Referans seçimi ve P104 ham sonuç incelemesi results/previous-assessment.json içindedir.

26 tam audit ve 86 raw/288 bütçe/86 aday/32 tam edge analizi, arama iş sayaçları dahil referansla aynı. 2772 encode sonucu donmuş wire ile eşit; bütün geçişlerde candidate cache istatistikleri eşit; Send+Sync geçti. Her ölçüm kümesindeki çağrı sayıları tekrarlar arasında aynı. f32/model/kural/ID değerleri değişmedi; kapalı TEST açılmadı.

## İç süreler — ms, ortanca

| Aşama | 14 ilk (3) | 14 son 6 (18) | 84 ilk (3) | 84 tekrar (3) |
|---|---:|---:|---:|---:|
{table}

Süreler iç içedir ve toplanamaz. rule_apply içinde transition, surface_change/prefix, next_constraints, exact_license, context_build ve record_constraints vardır. context_base/phonetic_scan/phonology/literal_predicate bunların içinde tekrar yer alabilir. state_node geçici Node doldurmayı; surface_node onun yüzey kopyasını; state_children history ve çocuk durumlarını; state_seen ziyaret anahtarını ölçer. search_expansion tüm kural/çocuk döngüsünü kapsar.

## Çağrı sayıları — ortanca

| Aşama | 14 ilk | 14 son 6 | 84 ilk | 84 tekrar |
|---|---:|---:|---:|---:|
{calls_table}

Yüksek çağrı sayısına sahip kısa fonksiyonlarda timer maliyeti oranı daha büyük olabilir. Yeni profiler her olayda bütün sayaç dizisini kopyalamaz; yalnız ilgili thread-local Cell değerlerini günceller. Bu da sıfır maliyetli değildir. Üst aşama süreleri alt timer ek yükünü içerir; doğrudan üretim maliyetine çevrilmez.

## Eşleşmiş profiler ek yükü

| Küme/geçiş | {baseline_stage} ms | Tanı ms | Tanı/referans |
|---|---:|---:|---:|
{wall_table}

Üç taze süreç çifti/ölçüm kümesi; kollar seri ve dönüşümlü. 14 metin ilk+20 sıcak;84 metin ilk+tekrar. JSON RPC ve Python wire doğrulaması dahildir, sınıflandırıcı gecikmesi değildir. Native RSS/private her ham kayıtta vardır. OS dosya önbelleği temizlenmedi.

## Ayrı, profiler içermeyen {baseline_stage}/BPE ölçümü

| Kol | Son 6 sıcak ms | Yükleme+ilk sn | Konum | Wire byte |
|---|---:|---:|---:|---:|
{bpe_table}

Üç taze süreç/kol ve ilk+20 sıcak; son 6=18 gözlem. Aynı donmuş sınıflandırıcı olasılıkları 1e-5 içinde; ortak Python/NumPy başlangıcı dışarıda, lazy native açılışı ilk kodlamada. Host/native bellek ayrı summary alanlarında. Sonuç profiler sürelerinden türetilmedi: referans/BPE sıcak toplam süre oranı {summary['uninstrumented_time_ratio_vs_bpe']:.3f}.

Mevcut veriler tekrar kullanılan geliştirme/regresyon verileridir. Daha az konum daha az byte veya kalite üstünlüğü anlamına gelmez. Genel ve bağımsız BPE üstünlüğü kanıtlanmadı.

{next_action}
Gerçek bitiş completion controller ile aynı göreve devam olayı üretir; teslim kanıtı events/P105-20260917.json içindedir. Heartbeat PAUSED; aynı kullanıcı yetkisi tekrar sorulmaz.
"""
 note=f"""# P105 — Kural maliyeti tanısı

Deney {BASE}. Önce completion-controller-v1/control.json, autonomous-state.json ve events/P105-20260917.json doğrula. enabled=false veya kullanıcı durdurduysa başlatma; aktif işi/işlenmiş olayı çoğaltma. Yeni deney controller.py run <klasör>, önceki olay controller.py ack <olay> <eylem>. Aynı görev; alt ajan/zamanlayıcı yok.

Üretim araştırma referansı {baseline_stage}; P105 src/engine aynı kaynak, src/profile yalnız 26 tanı sayacı. P105 bin/profile.exe üretim motoru değildir; sonraki üretim deneyi {baseline_stage}/src/engine ve bin/fast.exe ile karşılaştırılır. 26 full audit, 86 raw/288 bütçe/86 aday/32 full edge ve iş sayaçları, 2772 wire/aynı cache/Send+Sync geçti.

summary.json instrumented_inclusive_stages, rule_pipeline_stages ve paired_wall_controls alanlarını birlikte oku. Çağrı sayıları tekrarlanabilir; süreler iç içe, toplanamaz. Kısa/çok çağrılan fonksiyonlarda profiler maliyeti yüksek olabilir. Ayrı profiler içermeyen referans/BPE sıcak oranı {summary['uninstrumented_time_ratio_vs_bpe']:.3f}. Genel hedef tamamlanmadı, bağımsız kalite yok, TEST kapalı.

{next_action}
Onay P91-SCOPE-APPROVAL.md; ara raporlar dosyada.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P105.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P105.md')]=sha(ROOT/'DEVAM-NOKTASI-P105.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P105',status='COMPLETE',engineering='PASS',kind='diagnostic_only',production_research_baseline=baseline_stage,files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P105 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=next_action,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),kind='diagnostic_only',free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
