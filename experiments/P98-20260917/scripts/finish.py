from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P97,P94]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P97/'src/engine'/p.name))==['features.rs','ranking.rs']
 oracle=read(BASE/'results/feature-oracle.json');assert oracle['status']=='PASS' and oracle['cases']==5037 and oracle['error_cases']==7 and oracle['exact_crc_features']==466439 and oracle['exact_index_cases']==10060 and oracle['projection_cases']==10005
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
 summary=dict(feature_oracle=oracle,continuation_mode='experiment_completion',stage='P98',baseline_stage='P97',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_gate_runtime_numeric_source_unchanged=True,ranking_only_call_site_changed=True,ordered_feature_indices_exact=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Assess P98 against contemporaneous P97 across first, steady, panel and memory; retain only useful measured changes. Refresh diagnostic profile if needed, then target a remaining dominant cost such as cold provider serialization/parsing or canonical path/gate preparation. Preserve exact candidates, scores, IDs and f32. Completion-driven continuation only.')




 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P98 — Puanlayıcı için doğrudan özellik indeksleri

P97 temelinde features.rs ve ranking.rs değişti. Puanlayıcı kullanmadan attığı tam CRC dizilerini sıralatmak yerine aynı ham CRC değerlerinden doğrudan sıralı, tekil model indekslerini ister. Yerel ve bağlam indeksleri kendi aralıklarında kalır; f32 toplamının işlem sırası değişmez. Tam CRC listesi isteyen eski API aynı ortak ham üretimi kullanır ve aynı listeleri döndürür. Yeni önbellek yoktur.

Küme üzerinde aynı projeksiyonu uygulamak, projeksiyondan önce tekrarları silmekle aynı sonuç kümesini verir. Projeksiyon sonrası tekilleştirme, farklı CRC değerlerinin aynı model indeksine düşmesini de korur. 10005 sentetik kontrol boş listeler, tam tekrarlar, modulo çakışmaları ve yerel/bağlam ayrımını sınar. 5037 donmuş özellik örneğinde 7 hata,466439CRC ve10060 indeks karşılaştırması birebir eşittir.

2084 encode-only wire/ID ve full ID/wire/kayıpsızlık/P84 açılım;484 tam aday/puan/karar denetimi;48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite/tahliye ve Send+Sync geçti. Ranking değişikliği yalnız özellik API çağrısıdır. A1/runtime/gate/numeric kaynakları ve f32 ağırlıkları hash-identical. Aynı dondurulmuş sınıflandırıcı olasılıkları1e-5 içinde korunur. P21 seçimi değişmedi. Bunlar geliştirme/regresyon kontrolleridir; bağımsız doğruluk iddiası değildir, kapalı TEST kullanılmadı.

| Kol (baseline=P97) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3taze süreç/kol;ilk+20sıcak;ilk3=9 ve son6=18 ölçüm ortancası. Kollar seri ve dönüşümlü; ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi. P97/P98 sürekli sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f};P98/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84metin P97 ilk/tekrar {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f}s;P98 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}.

14metin sürekli sıcak native RSS/private: P97 {results['baseline']['native_rss_mib']:.3f}/{results['baseline']['native_private_commit_mib']:.3f}MiB;P98 {results['fast']['native_rss_mib']:.3f}/{results['fast']['native_private_commit_mib']:.3f}MiB.
84metin tekrar native RSS/private: P97 {panel['baseline']['rss_mib']:.3f}/{panel['baseline']['private_commit_mib']:.3f}MiB;P98 {panel['fast']['rss_mib']:.3f}/{panel['fast']['private_commit_mib']:.3f}MiB.
Host bellekleri ayrı JSON alanlarında. Tek ölçüm farkı bellek üstünlüğü değildir. 4MiB/1024cache sınırları aynıdır; panel tekrarı hâlâ önbellek kaçırır.

Bütün panel wire hashleri aynı:15940konum/77913byte. Daha az ana konum daha az toplam byte veya daha yüksek doğruluk anlamına gelmez. Genel BPE üstünlüğü kanıtlanmadı.

Önceki P97 kararı, ham süreç ortancaları/panel/bellek ve makbuz doğrulaması results/previous-assessment.json içinde: eşitlik geçti ve üç süreçte sıcak iyileşme görüldüğü için araştırma referansı olarak alındı; küçük panel kazancı veya bellek farkı genel üstünlük diye sayılmadı.

Deney completion-controller-v1 ile çalışır. Gerçek süreç bitişinden sonra aynı göreve devam mesajı eklenir; teslim kanıtı ayrı events/P98-20260917.json içindedir. Bu rapor teslimi varsaymaz. Eski heartbeat PAUSED. Yeni onay akışı yok.

Sonraki adım: {summary['next_hypothesis']}
"""
 note=f"""# P98 — Doğrudan özellik indeksi deneyi

Deney {BASE}. Önce autonomous-state.json ve completion-controller-v1/control.json/events/P98-20260917.json oku. enabled=false veya kullanıcı durdurduysa yeni iş başlatma. Çalışan ağır işi veya ele alınmış olayı çoğaltma. Deney tamamlanınca aynı göreve mesaj gelir; saat tabanlı heartbeat PAUSED. Yeni deneyin tamamını completion-controller-v1/controller.py run <yeni deney klasörü> ile başlat; kararını controller.py ack <olayID> <eylem> ile kaydet.

P97 üzerine features.rs ve ranking.rs: ortak ham CRC üretimi; tam CRC API korunur; puanlayıcı kullanılmayan tam CRC sıralamasını atlayıp yerel/bağlam dizilerini yerinde indekse projekte eder ve tekilleştirir. Ranking yalnız çağrı değişikliği; f32 toplam sırası birebir aynı. A1/runtime/gate/numeric/ağırlıklar hash-identical.5037özellik/7hata/466439CRC,10060indeks,10005projeksiyon kontrolü;2084metin/484audit/cache/Send+Sync geçti.

P97/P98 sıcak hız oranı {summary['steady_speedup_vs_baseline']:.3f};84tekrar {summary['panel_repeat_speedup_vs_baseline']:.3f};P98/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. İlk/sıcak/çeşitli-metin/bellek ham verisini birlikte değerlendir; varyantı otomatik kazanım sayma. Yeni bağımsız kalite yok; TEST açılmadı; genel hedef tamamlanmadı.

{summary['next_hypothesis']}
Açık onay P91-SCOPE-APPROVAL.md içinde; aynı kapsam için yeniden onay isteme. Eski makbuzlar ve kararlı P21 korunur; yeni sürümler V'de, ara sonuçlar dosyada.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P98.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P98.md')]=sha(ROOT/'DEVAM-NOKTASI-P98.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P98',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P97/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P98 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
