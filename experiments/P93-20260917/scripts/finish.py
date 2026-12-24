from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P92,P91]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P92/'src/engine'/p.name))==['features.rs','ranking.rs','runtime.rs']
 oracle=read(BASE/'results/feature-oracle.json');assert oracle['status']=='PASS' and oracle['cases']==5037 and oracle['error_cases']==7 and oracle['exact_crc_features']==466439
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
 summary=dict(stage='P93',baseline_stage='P92',feature_oracle=oracle,status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_gate_numeric_source_unchanged=True,ranker_arithmetic_unchanged=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Inspect whether context reuse improves representative workloads. Keep or reject based on measurements; then profile remaining unchanged-score work (candidate path parsing/descriptors and local CRC preparation), without assuming success.')

 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P93 — Metin grubu bağlam hazırlığı

P92 araştırma motoru temelidir. Özellik hazırlığında her ham metin grubu için küçük harfli metin, ilk-harf büyük/küçük bilgisi, noktalama ve iki BAG CRC öneki bir kez hesaplanır. Grup, ilk morfolojik birim gerektiğinde tembel oluşturulur ve o istek bitince bırakılır. Kalıcı bağlam veya karar önbelleği yok. Her konum aynı pencere, uzaklık, noktalama durdurması, BOS/EOS, CRC ve sıralamayı kullanır.

features.rs yeni Group/prepare_group_at yolunu ekler; eski prepare/extract korunur. ranking.rs yalnız hazırlık kaynağını seçen ortak gövdeye ayrıldı; aday sırası, bağlayıcı seçim, özellik indeksi, f32 toplama ve kanıt/olasılık işlemleri aynı. runtime.rs bağlamı her grup için tembel hazırlar. A1, A2 gate, numeric ve ağırlıklar hash-identical. P21 seçimi değişmedi.

## Doğrulama

P92 özellik oracle karşılaştırmasında 5037 örnek, 7 hata ve 466439 CRC özelliği birebir aynı. Test yeni group -> prepare_group_at yolunu doğrudan çalıştırır; eski extract eşitliği de kontrol edilir. Unicode, Türkçe I/İ, birleşen işaretler, NUL, emoji, BOS/EOS, noktalama, boş/malformed yollar ve yanlış indeks örnekleri içerir. Önceden dondurulmuş P87 örnekleridir; bağımsız kalite sınaması değildir.

2084 encode-only wire ve fiziksel ID; ayrıca 2084 full ID/wire/kayıpsızlık/P84 açılım, 484 tam aday/skor/karar audit, 48 smoke, 56 cache kontrolü geçti. 444 tekrarlı bağlam/bütçe, 6 clear, 1100 kapasite/ID ve 1024 tahliye kontrolleri geçti. Runtime Send+Sync. Model eğitilmedi; eski olasılıklar 1e-5 içinde aynı; kapalı TEST açılmadı.

## Ölçüm

| Kol (baseline=P92) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
{table}

Her kolda 3 taze süreç; ilk + 20 sıcak tekrar. İlk3 için 9, son6 için 18 örnek ortancası. Ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi; tembel native yükleme ilk encode içindedir. Seri çalışır ve 14-metin kolları dönüşümlüdür.

Sürekli sıcak baseline/P93 hız oranı {summary['steady_speedup_vs_baseline']:.3f}; P93/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.
84 metin P92 ilk/tekrar {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f} sn; P93 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f} sn. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}. Wire özetleri aynı: 15940 ana konum, 77913 byte.

4 MiB/1024 aday cache sınırı aynıdır. Group Vec/String geçici tahsisleri aday cache payload hesabının parçası değildir; gerçek native RSS/private JSON'da ölçülür. Host ve native bellek ayrı; RSS toplamı paylaşılan sayfaları iki kez sayabilir ve sistem RAM farkı değildir. Genel BPE üstünlüğü veya yeni bağımsız kalite kanıtlanmadı.

## İzlenebilirlik

scripts/build.py derleyici argümanlarını, effective-protocol.json ölçüm öncesi hipotezi, pre-validation-freeze.json kaynakları ve girdileri kaydeder. P92/P91 makbuzları yeniden doğrulandı. Kullanıcının açık kapsam onayı kayıtlı; aynı onay tekrar istenmez. Önceki sürümler korunur.

Sonraki adım: hız/bellek sonuçlarını birlikte değerlendir; kalan maliyetleri ölçerek aday yol ayrıştırması/deskriptör ve yerel CRC tekrarına bak. Skor/kural/ID ve f32 davranışını koru. Bu henüz bir sonraki deneyin sonucu değildir.
"""
 note=f"""# P93 — Grup bağlam hazırlığı

Deney: {BASE}. Önce V:\\TurkTokenizer\\Deneyler\\autonomous-state.json ve çalışan PID'yi kontrol et; ağır işi çoğaltma. Kullanıcı “onayla dostum tüm onayı baştan verdim ya zaten” ile bekleyen kapsamı açıkça onayladı. P91-SCOPE-APPROVAL.md ve P91 scope-approval.json kayıtları geçerli. Heartbeat ACTIVE, ara sonuçlar yerel dosyada; kullanıcı genel BPE üstünlüğü olunca bilgilendirme istiyor.

P92 üzerine features.rs/ranking.rs/runtime.rs değişti: metin grubu lower/capital/BAG öneklerini istek içinde bir kez hazırlar. Kalıcı karar cache yok. A1/gate/numeric/ağırlıklar aynı. Eski özellik API'si korunur.

5037 oracle örneği, 7 hata ve 466439 CRC birebir aynı. 2084 encode-only wire/ID, full ID/wire/roundtrip, 484 audit, cache/Send+Sync kontrolleri geçti. Son6 P92/P93 hız {summary['steady_speedup_vs_baseline']:.3f}; panel tekrar {summary['panel_repeat_speedup_vs_baseline']:.3f}; P93/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. native/private ve host ölçümleri summary.json içinde ayrı. Geçici grup bellek maliyeti cache payload'a dahil değildir. Daha az token konumu tüm model/byte maliyetinin düşük olduğu anlamına gelmez.

Genel hedef tamamlanmadı; tekrar kullanılan geliştirme verisi bağımsız kalite sayılmaz. Kapalı TEST yok. Sonraki deneyi metriklere göre seç: kalan aday yolu/deskriptör/yerel CRC tekrarlarını profille. Hiçbir başarımı varsayma; yeni deney yeni klasörde.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P93.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P93.md')]=sha(ROOT/'DEVAM-NOKTASI-P93.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P93',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P92/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P93 sealed; inspect metrics and profile next unchanged-score hypothesis',active_process=None,next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
