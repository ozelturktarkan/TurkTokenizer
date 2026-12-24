from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P102,P101,P94]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P102/'src/engine'/p.name))==['lib.rs','search.rs','search_state.rs']
 oracle=read(BASE/'results/node-oracle.json');assert oracle['status']=='PASS' and oracle['node_fields']==12 and oracle['counts']['wire_documents']==2084 and all(x>0 for x in oracle['corpus_checks'].values())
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
 summary=dict(node_oracle=oracle,continuation_mode='experiment_completion',stage='P103',baseline_stage='P102',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,rule_ranker_gate_runtime_numeric_source_unchanged=True,per_call_node_scratch=True,all_twelve_node_values_exact=True,raw_search_work_counters_exact=True,json_source_unchanged=True,allocation_capacities_may_change=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Assess P103 exact Node reuse and contemporaneous P102/BPE cold/warm/panel/memory tradeoff. Retain only if measured benefit justifies scratch complexity. If useful, investigate the larger remaining rule expansion/transition cost one hypothesis at a time; P101 nested times are diagnostic, not additive. Keep P102 as fallback, frozen candidate/score/ID/f32 contracts and closed TEST. Continue through completion controller.')






 cache_equal=[]
 for seed in [8301,8302,8303]:
  a=read(BASE/'results'/f'benchmark-baseline-{seed}.json')['timings'];b=read(BASE/'results'/f'benchmark-fast-{seed}.json')['timings']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 for i in range(3):
  a=read(BASE/'results'/f'panel-baseline-{i}.json')['runs'];b=read(BASE/'results'/f'panel-fast-{i}.json')['runs']
  cache_equal.extend(x['stats']['candidate_cache']==y['stats']['candidate_cache'] for x,y in zip(a,b))
 summary.update(candidate_cache_statistics_equal=all(cache_equal),cache_comparisons=len(cache_equal),diagnostic_basis='P101')
 assert len(cache_equal)==69
 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P103 — Arama içinde geçici Node belleğini yeniden kullanma

P102 temelinde search/search_state değişti: her search/replay çağrısına bir owned Node scratch eklenir; her kullanımda on iki alan mevcut State değerleriyle tamamen yenilenir. String ve dış Vec kapasiteleri çağrı içinde korunur. Arama sırası, sınırlar, filtre, kurallar, adaylar, puanlar, ID ve f32 hesapları değişmez. lib.rs yalnız cfg(node_oracle) tanı girişini ekler; üretim main.rs aynıdır.

Hipotez P101 arama/expansion maliyeti ve kaynakta her ziyaretin yeni Node oluşturmasından gelir. Node oluşturma süresi ayrıca ölçülmemiştir; toplam iç süreler toplanmaz. P102'nin üç eşleşmiş panel tekrarında küçük iyileşme ve tam eşitlik korunmuştur; sıcak farkı belirsizdir. Önceki ham inceleme results/previous-assessment.json içindedir.

Ayrı tanı derlemesi her Node'u değişmeyen State::node ile alan alan assert eder. 2084 metinde {oracle['corpus_checks']['total']} karşılaştırma, {oracle['corpus_checks']['reused']} gerçek tampon yeniden kullanımı, {oracle['corpus_checks']['grew']} büyüme ve {oracle['corpus_checks']['shrank']} küçülme yolu çalıştı. 86 raw, 288 sınır bütçesi, 86 aday ve 32 tam kenar analizi üç kolda (P102/tanı/P103) aynı; eski donmuş P21 özetleri de korunur. Raw arama iş sayaçları ve canlı history ömürleri de karşılaştırılmıştır. Tanı süreleri performans sonucu değildir; üretim ikilisinde sayaçlar/assert oracle yoktur.

Normal 2084 encode-only ve full ID/wire/UTF8/P84 açılım; 484 tam aday/puan/karar; 48 smoke, 56 cache audit; 444 bağlam/bütçe, 6 clear, 1100 kapasite/tahliye ve Send+Sync geçti. Aynı donmuş sınıflandırıcı olasılıkları 1e-5 içinde. Veriler tekrar kullanılan geliştirme/regresyon verisidir; kapalı TEST açılmadı.

| Kol (baseline=P102) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3 taze süreç/kol; ilk+20 sıcak; erken 9 ve son 18 gözlem ortancası. Kollar seri ve dönüşümlü; ortak Python/NumPy başlangıcı dışarıda. OS dosya önbelleği temizlenmedi.
P102/P103 sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f}; P103/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84 metin ilk/tekrar P102 {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f}s, P103 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}.

14 metin sıcak native RSS/private P102 {results['baseline']['native_rss_mib']:.3f}/{results['baseline']['native_private_commit_mib']:.3f}MiB; P103 {results['fast']['native_rss_mib']:.3f}/{results['fast']['native_private_commit_mib']:.3f}MiB.
84 metin tekrar native RSS/private P102 {panel['baseline']['rss_mib']:.3f}/{panel['baseline']['private_commit_mib']:.3f}MiB; P103 {panel['fast']['rss_mib']:.3f}/{panel['fast']['private_commit_mib']:.3f}MiB.
Scratch en büyük geçici kapasiteyi çağrı sonuna kadar tutabilir; çağrıdan sonra düşer. Kalıcı yeni önbellek yoktur. İşlem/host belleği ayrı ham alanlardadır; daha az tahsis otomatik RAM kazancı sayılmaz.

69 ölçümde candidate cache sayaç/payload eşitliği: {summary['candidate_cache_statistics_equal']}. 4MiB/1024 sınırı ve hesaplama kodu aynıdır. Panel wire hashleri aynı: 15940 konum/77913 byte; 14 metinde 755 konum/3850 byte. BPE 14 metinde 798 konum/3192 byte. Daha az konum, daha az toplam byte veya ücretsiz ek çözümleme anlamına gelmez. BPE'ye genel üstünlük ve bağımsız doğruluk artışı kanıtlanmadı.

Sonraki adım: {summary['next_hypothesis']}
Gerçek süreç bitişi completion controller ile aynı göreve devam olayı üretir. Teslim kanıtı events/P103-20260917.json içindedir; rapor teslimi varsaymaz. Heartbeat PAUSED; kullanıcı kapsam onayı geçerlidir.
"""
 note=f"""# P103 — Çağrı içinde Node tamponu

Deney {BASE}. Önce completion-controller-v1/control.json, autonomous-state.json ve events/P103-20260917.json oku. enabled=false veya kullanıcı durdurduysa başlatma; aktif işi/işlenmiş olayı çoğaltma. Yeni deneyi controller.py run <klasör> ile, ardından önceki olayı controller.py ack <olay> <eylem> ile kaydet. Saat tabanlı akış yok; aynı görev, alt ajan yok.

P102 üzerine search/search_state per-call Node scratch; lib.rs yalnız cfg tanı. Eski node() alan oracle olarak korunur. 2084 metinde {oracle['corpus_checks']['total']} on iki alan eşitliği, büyüyen/küçülen yeniden kullanım; raw/bütçe/aday/edge gold ve iş sayaçları eşit. Normal 2084/484/cache/Send+Sync doğrulandı. Rules/ranking/gate/runtime/json/feature/numeric/f32 kaynakları aynı. Kalıcı yeni cache yok, geçici kapasite çağrı sonuna kadar kalabilir.

P102/P103 sıcak {summary['steady_speedup_vs_baseline']:.3f}; panel tekrar {summary['panel_repeat_speedup_vs_baseline']:.3f}; P103/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. Ham eşleşmiş süreçleri, ilk/sıcak/panel ve belleği birlikte incele. Genel hedef tamamlanmadı; eski veri geliştirme/regresyon, kapalı TEST kullanılmadı. Default P21 ve önceki makbuzlar korundu.

{summary['next_hypothesis']}
P101 src/profile yalnız tanı içindir. Kapsam onayı P91-SCOPE-APPROVAL.md; aynı onayı tekrar isteme. Ara raporlar dosyada.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P103.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P103.md')]=sha(ROOT/'DEVAM-NOKTASI-P103.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P103',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P102/'release-receipt.json'),diagnostic_receipt_sha256=sha(P101/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P103 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
