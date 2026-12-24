from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P98,P94]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P98/'src/engine'/p.name))==['json.rs']
 oracle=read(BASE/'results/json-oracle.json');manifest=read(BASE/'fixtures/json-cases-manifest.json');assert oracle['status']=='PASS' and oracle['cases']==manifest['cases']==7062 and oracle['byte_comparisons']==oracle['roundtrips']==14124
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
 summary=dict(json_oracle=oracle,continuation_mode='experiment_completion',stage='P100',baseline_stage='P98',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_ranker_gate_runtime_numeric_source_unchanged=True,json_parser_and_leaf_quoting_unchanged=True,compact_and_spaced_bytes_exact=True,allocation_capacities_may_change=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Assess P100 against contemporaneous P98 on cold, warm, diverse-text timing, memory and cache density. Retain only useful measured changes. Refresh dominant-stage profile or remove another measured provider serialization/parsing cost without changing candidates, scores, IDs or f32. Do not infer overall BPE superiority from reused development measurements. Completion-driven continuation only.')





 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P100 — JSON kapsayıcılarını tek çıktı tamponunda birleştirme

P99 yalnız karşılaştırma aracının derleme hatasıyla başarısız oldu; P100 aynı hipotezi düzeltilmiş araçla P98'e karşı sınar. P99 başarısızlık makbuzu korunur. P98 temelinde yalnız json.rs çıktı yazma yöntemleri değişti. İç içe diziler ve nesnelerde her alt dizgeyi Vec içinde biriktirip join/format ile tekrar kopyalamak yerine aynı çıktı tamponuna eklenir. Yaprak dizgilerin kaçış fonksiyonu, sayı metni, BTree anahtar sırası, virgül/iki nokta boşlukları ve parser aynıdır. A1/ranking/features/runtime/gate/numeric kaynakları ve f32 ağırlıkları hash-identical; P21 seçimi korunur.

7062 JSON değerinde kompakt ve boşluklu olmak üzere14124 bayt eşitliği ve14124 parse dönüş kontrolü geçti. Donmuş5037 özellik kaydı yanında sentetik Unicode/kontrol karakterleri, boş ve derin kapsayıcılar, uzun değerler ve sayı yazımı örnekleri vardır. Bu doğruluk kontrolü morfolojik kalite ölçümü değildir.

2084 encode-only wire/ID ve full ID/wire/kayıpsızlık/P84 açılım;484tam aday/puan/karar;48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite/tahliye ve Send+Sync geçti. Aynı dondurulmuş sınıflandırıcı olasılıkları1e-5 içinde korunur. Kapalı TEST açılmadı; yeni bağımsız kalite iddiası yoktur.

| Kol (baseline=P98) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3taze süreç/kol;ilk+20sıcak;ilk3=9 ve son6=18 ölçüm ortancası. Kollar seri ve dönüşümlü; ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi.
P98/P100 sürekli sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f};P100/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84metin P98 ilk/tekrar {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f}s;P100 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}.

14metin sıcak native RSS/private: P98 {results['baseline']['native_rss_mib']:.3f}/{results['baseline']['native_private_commit_mib']:.3f}MiB;P100 {results['fast']['native_rss_mib']:.3f}/{results['fast']['native_private_commit_mib']:.3f}MiB.
84metin tekrar native RSS/private: P98 {panel['baseline']['rss_mib']:.3f}/{panel['baseline']['private_commit_mib']:.3f}MiB;P100 {panel['fast']['rss_mib']:.3f}/{panel['fast']['private_commit_mib']:.3f}MiB.
Host bellekleri ayrı JSON alanlarında.

Önemli ölçüm sınırı: çıktı baytları aynı olsa da dönen String kapasitesi değişebilir. Mevcut runtime gerçek kapasiteyi saymaya devam eder; 4MiB/1024 sınırları aynıdır. Dolayısıyla toplam süre farkı daha ucuz birleştirme yanında önbellek yoğunluğundan da etkilenebilir; saf serileştirme kazancı diye sunulmaz.
84tekrarda P98 hit/miss {panel['baseline']['repeat_cache_hits']:.0f}/{panel['baseline']['repeat_cache_misses']:.0f};P100 {panel['fast']['repeat_cache_hits']:.0f}/{panel['fast']['repeat_cache_misses']:.0f}. Tam payload/prepared/serialized/entry verileri summary.json ve ham kayıtlardadır. Sentetik JSON kapasite toplamları gerçek süreç RAM ölçümü değildir.

Bütün panel wire hashleri aynı:15940konum/77913byte. Daha az konum daha az toplam byte veya daha yüksek doğruluk anlamına gelmez. Genel BPE üstünlüğü kanıtlanmadı.

P98 değerlendirmesi results/previous-assessment.json içinde: bütün süreç sıcak ortancaları iyileştiği ve tam eşitlik korunduğu için araştırma referansı olarak alındı; panelde bir eşleştirilmiş koşu geriledi ve zamanlar kaydı. Bu nedenle küçük panel/ilk/bellek farklarından genel üstünlük çıkarılmadı.

Deney completion-controller-v1 ile çalışır. Gerçek süreç bitişi aynı göreve devam mesajı üretir; teslim kanıtı ayrı events/P100-20260917.json içindedir. Bu rapor teslimi varsaymaz. Eski heartbeat PAUSED; yeni onay akışı yok.
Sonraki adım: {summary['next_hypothesis']}
"""
 note=f"""# P100 — JSON birleştirme deneyi

Deney {BASE}. Önce autonomous-state.json ve completion-controller-v1/control.json/events/P100-20260917.json oku. enabled=false veya kullanıcı durdurduysa yeni iş başlatma. Çalışan ağır işi veya ele alınmış olayı çoğaltma. Deney bitişi aynı göreve mesaj verir; saat tabanlı heartbeat PAUSED. Yeni deneyin tamamını completion-controller-v1/controller.py run <yeni klasör> ile başlat; kararını controller.py ack <olayID> <eylem> ile kaydet.

P98 üzerine yalnız json.rs dump yöntemleri: kapsayıcıların iç içe String/Vec/join kopyaları yerine ortak çıktı tamponu. Parser/sayı yazımı/yaprak kaçışı aynı;7062değer/14124bayt eşitliği/14124roundtrip. A1/features/ranking/runtime/gate/numeric/f32 ağırlıkları hash-identical.2084metin/484audit/cache/Send+Sync geçti.

String kapasitesi değişebildiği için önbellek yoğunluğu da değişebilir; gerçek kapasite sayımı ve4MiB/1024 sınırları korunur. Ham payload/hit/miss/bellek alanlarını birlikte değerlendir, saf serileştirme kazancı diye sayma.
P98/P100 sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f};84tekrar {summary['panel_repeat_speedup_vs_baseline']:.3f};P100/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. TEST kapalı; bağımsız kalite yok; genel hedef tamamlanmadı.

{summary['next_hypothesis']}
Açık kapsam onayı P91-SCOPE-APPROVAL.md içindedir; yeniden onay isteme. Eski makbuzlar ve kararlı P21 korunur; deneyler V'de, ara raporlar dosyada.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P100.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P100.md')]=sha(ROOT/'DEVAM-NOKTASI-P100.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P100',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P98/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P100 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
