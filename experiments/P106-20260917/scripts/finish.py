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
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if not (PREV/'src/engine'/p.name).exists() or sha(p)!=sha(PREV/'src/engine'/p.name))==['lib.rs','projection.rs','rule_context.rs','rule_transition.rs','rule_values.rs','search_state.rs']
 oracle=read(BASE/'results/context-oracle.json');assert oracle['status']=='PASS' and oracle['counts']['wire_documents']==2084 and oracle['corpus_checks']['contexts']>0 and all(x>0 for x in oracle['synthetic_checks'].values())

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
 summary=dict(context_oracle=oracle,continuation_mode='experiment_completion',stage='P106',baseline_stage='P103',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,rule_data_and_value_semantics_unchanged=True,ranker_gate_runtime_numeric_source_unchanged=True,borrowed_static_context_keys=True,full_context_values_and_order_exact=True,raw_search_work_counters_exact=True,json_source_unchanged=True,allocation_capacities_may_change=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Assess P106 static context keys and direct initialization against P103 on cold/warm/panel/memory, not only allocation totals. Keep only measured useful changes, with P103 fallback. P105 identified context construction and transitions as substantial costs; if context remains dominant, inspect repeated phonetic normalization inside the same context without changing Unicode behavior. Preserve every field/candidate/score/ID/f32 and closed TEST; independent overall BPE superiority unproven. Continue through completion controller.')






 cache_equal=[]
 for seed in [8301,8302,8303]:
  a=read(BASE/'results'/f'benchmark-baseline-{seed}.json')['timings'];b=read(BASE/'results'/f'benchmark-fast-{seed}.json')['timings']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 for i in range(3):
  a=read(BASE/'results'/f'panel-baseline-{i}.json')['runs'];b=read(BASE/'results'/f'panel-fast-{i}.json')['runs']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 summary.update(candidate_cache_statistics_equal=all(cache_equal),cache_comparisons=len(cache_equal),diagnostic_basis='P105')
 assert len(cache_equal)==69
 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P106 — Bağlamı sabit alan adlarıyla kurma

Üretim temeli P103. P105 tanısında panel tekrarı context_build yaklaşık1.788s ve içindeki context_base1.308s ile230601 bağlam içeriyordu. Tanı ek yükü yaklaşık%9.3; bu süreler iç içe ve beklenen kazanç değildir. P104'ün küçük/karışık etkisi üretim temeline alınmadı.

Ctx anahtarı String yerine Cow<'static,str> oldu. Taze bağlamın26 benzersiz sabit alan adı statik olarak ödünç alınır; aynı değer ifadeleri aynı sırada doğrudan26 kapasiteli Vec içine yazılır. Artık yeni alan eklerken önceki tüm alanları aramaz. Dinamik binary/JSON/transition-map anahtarları owned kalır; sonraki put işlemleri eski ilk-eşleşme davranışını korur. Başlangıçtaki statik feature anahtarları da otomatik olarak paylaşılabilir. Val, kural koşulları, sayısal hesaplar ve f32 değişmedi. Tip uyarlamaları ve kaynak kapsamı results/source-scope.json içindedir.

P103 rule_context.rs byte-for-byte tanı kopyası ile {oracle['corpus_checks']['contexts']} tam bağlam, bütün26 alanı/sırası/değeri dahil eşit. Yeni anahtarların {oracle['corpus_checks']['new_borrowed_keys']} adedi borrowed, {oracle['corpus_checks']['new_owned_keys']} adedi owned; eski kurucuda {oracle['corpus_checks']['old_owned_keys']} owned anahtar. Sentetik kontroller: {oracle['synthetic_checks']}. Eşitlik, Hash/Ord, tekrar anahtar güncelleme, kaynak String düşürüldükten sonra dinamik anahtar ömrü, JSON ve binary roundtrip kapsanır.

Tanıdaki anahtar kapasitesi toplamı eski {oracle['corpus_checks']['old_key_capacity_sum']}B, yeni {oracle['corpus_checks']['new_key_capacity_sum']}B; dış Vec kapasite byte toplamı eski {oracle['corpus_checks']['old_outer_capacity_bytes_sum']}, yeni {oracle['corpus_checks']['new_outer_capacity_bytes_sum']}. Bunlar üretilen her bağlam üzerinden toplamdır; aynı anda yaşayan RAM veya tahsis çağrısı sayısı değildir. Değerlerin belleği bu sayaçlara dahil değildir. Gerçek süreç belleği ayrıca ölçülmüştür.

86 raw/288 bütçe/86 aday/32 edge, arama iş sayaçlarıyla birlikte referansa ve eski gold'a eşit. Normal2084 encode-only/full ID/wire/UTF8/P84 açılım;484 tam aday/puan/karar;48smoke/56cache audit;444bağlam/bütçe/6clear/1100tahliye ve Send+Sync geçti. Donmuş sınıflandırıcı olasılıkları1e-5 içinde. Kapalı TEST kullanılmadı; veri geliştirme/regresyondur.

| Kol (baseline=P103) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3 taze süreç/kol, seri/dönüşümlü;ilk+20sıcak;erken9 ve son18 gözlem. Ortak Python/NumPy başlangıcı dışarıda;OS cache temizlenmedi. Tanı ikilisi ölçüme dahil edilmedi.
P103/P106 sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f};P106/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84metin ilk/tekrar P103 {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f}s;P106 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}.

14metin native sıcak RSS/private P103 {results['baseline']['native_rss_mib']:.3f}/{results['baseline']['native_private_commit_mib']:.3f}MiB;P106 {results['fast']['native_rss_mib']:.3f}/{results['fast']['native_private_commit_mib']:.3f}MiB.
84tekrar native RSS/private P103 {panel['baseline']['rss_mib']:.3f}/{panel['baseline']['private_commit_mib']:.3f}MiB;P106 {panel['fast']['rss_mib']:.3f}/{panel['fast']['private_commit_mib']:.3f}MiB. Host ölçümleri ayrı ham alanlardadır.

69 ölçümde candidate cache istatistik/payload eşitliği: {summary['candidate_cache_statistics_equal']}; mevcut4MiB/1024 sınırı ve muhasebesi aynı. Panel15940konum/77913byte,14metin755konum/3850byte;BPE14metin798konum/3192byte. Daha az konum daha az byte veya yüksek doğruluk demek değildir. Genel ve bağımsız BPE üstünlüğü kanıtlanmadı; defaultP21 ve eski makbuzlar korundu.

{summary['next_hypothesis']}
Gerçek bitiş completion controller ile aynı göreve devam olayı üretir;teslim kanıtı events/P106-20260917.json. Heartbeat PAUSED; yeniden kapsam onayı gerekmez.
"""
 note=f"""# P106 — Statik bağlam anahtarları

Deney {BASE}. Önce completion-controller-v1/control.json, autonomous-state.json ve events/P106-20260917.json doğrula. enabled=false/durdurma varsa başlatma; aktif işi/işlenmiş olayı çoğaltma. Yeni deney controller.py run <klasör>, önceki olay controller.py ack <olay> <eylem>. Aynı görev;alt ajan/zamanlayıcı yok.

P103 temelinde Ctx anahtarı Cow<'static,str>;26 benzersiz sabit base anahtarı doğrudan/borrowed, dinamik anahtarlar owned. Değer/sıra/sonraki override aynı; tip uyarlamaları lib/projection/rule_context/rule_transition/rule_values/search_state içinde. Eski rule_context tanı kopyası SHA-identical. {oracle['corpus_checks']['contexts']} tam bağlam ve Hash/Ord/duplicate/dynamic lifetime/binary/JSON kontrolleri;2084corpus/484audit/edge/bütçe/cache/Send+Sync geçti. f32/ID/kural sözleşmesi korunur. P104 üretim temelinde yok;P105 tanıydı.

P103/P106 sıcak {summary['steady_speedup_vs_baseline']:.3f};panel {summary['panel_repeat_speedup_vs_baseline']:.3f};P106/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. Ham eşleşmiş süreçleri ve bellek/cold/warm/panel etkilerini birlikte değerlendir. Anahtar kapasite toplamı RAM sonucu değildir. Genel hedef tamamlanmadı;TEST kapalı,bağımsız kalite yok.

{summary['next_hypothesis']}
Onay P91-SCOPE-APPROVAL.md;ara raporlar dosyada.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P106.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P106.md')]=sha(ROOT/'DEVAM-NOKTASI-P106.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P106',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(PREV/'release-receipt.json'),diagnostic_receipt_sha256=sha(P105/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P106 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
