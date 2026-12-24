from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P95,P94]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert [p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P95/'src/engine'/p.name)]==['features.rs']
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
 summary=dict(feature_oracle=oracle,continuation_mode='experiment_completion',stage='P96',baseline_stage='P95',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_baseline=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_baseline=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_ranker_gate_source_unchanged=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Use P94 diagnostic results and P95 measurements to choose next experiment. Search dominates cold input; descriptor construction/CRC/sort and gate dominate warm input. Investigate one immutable derived preparation or allocation reduction at a time. Maintain exact candidate/score/ID/f32 behavior, charged cache bounds, independent quality discipline and frozen receipts.')


 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f"""# P96 — Deskriptörleri geçici String oluşturmadan hashleme

P95 temelinde yalnız features.rs değişti. Aynı deskriptör dizgileri ödünç alınan parçalar üzerinden artımlı CRC ile hesaplanır; PATH/M/MM ayırıcıları aynıdır. Son sıralama, tekilleştirme, indeksler ve f32 toplama değişmedi. Kalıcı cache veya model değişikliği yok; A1/ranking/runtime/gate/numeric aynı. P21 seçimi korunur.

5037 donmuş örnekte 7 hata ve466439 CRC birebir aynı. Hem eski extract hem grup prepare yolu oracle ile karşılaştırıldı.2084 encode/full/ID/wire/roundtrip,484 fullaudit,48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite ve Send+Sync geçti. Olasılıklar1e-5 içinde aynı; model eğitilmedi,kapalıTEST açılmadı.

| Kol (baseline=P95) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
{table}

3 taze süreç/kol,ilk+20tekrar; ilk3=9,son6=18 örnek ortancası. Ortak Python/NumPy başlangıcı dışarıda; OS önbelleği temizlenmedi. Sürekli sıcak P95/P96 {summary['steady_speedup_vs_baseline']:.3f}; P96/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}.84metin ilk/tekrar: P95 {panel['baseline']['first_seconds']:.3f}/{panel['baseline']['repeat_seconds']:.3f}s; P96 {panel['fast']['first_seconds']:.3f}/{panel['fast']['repeat_seconds']:.3f}s. Tekrar hız oranı {summary['panel_repeat_speedup_vs_baseline']:.3f}.
Bütün wire hashleri aynı;15940ana konum,77913byte. Native RSS/private vehost ölçümleri summary.json içinde ayrı; cachepayload gerçekRSS değildir. Genel BPE üstünlüğü/yeni bağımsız kalite kanıtlanmadı.

## Tamamlanmaya bağlı yürütme

Kullanıcı deney biter bitmez yeni optimizasyon istedi. Eski15dakikalık heartbeat PAUSED. Bu deney completion-controller-v1/controller.py tarafından çalıştırılır. Gerçek çocuk işlem bitişi ve doğrulanmış makbuzdan sonra aynı göreve tek devam mesajı eklenir. Sonucu yorumlayıp sonraki hipotezi hazırlayan yine bu görevdir; yeni ajan/görev yoktur. Teslim kanıtı controller events/P96-20260917.json içindedir. Bu rapor işlem bitmeden yazıldığı için mesajın teslim edildiğini varsaymaz.

Bir sonraki adım: {summary['next_hypothesis']} Kazanç varsa koru, gerileme varsa önceki araştırma referansına dön; kötü sonucu silme. Her yeni scripts/run.py akışını completion-controller-v1/controller.py run <deney> ile başlat. Zamanlayıcı kurma.
"""
 note=f"""# P96 — Deskriptör CRC ve tamamlanmaya bağlı devam

Deney {BASE}. Önce autonomous-state.json, completion-controller-v1/control.json ve events/P96-20260917.json dosyalarını oku.15dakikalık eski heartbeat PAUSED. Kullanıcının son talimatı deney biter bitmez sonuca göre yeni optimizasyon: completion-controller-v1/controller.py run <yeni deney klasörü> kullan. Bu sarmalayıcı scripts/run.py bittiğinde makbuzu doğrular, aynı göreve codex queue ile tek devam ekler. Zamanlayıcıya dönüş yok. Yeni alt ajan/görev yok. Kullanıcı durdurursa control.json enabled=false; hedef tamamlandı varsayma.

Açık onay P91-SCOPE-APPROVAL.md ve P91 scope-approval.json içinde. Aday/kural/skor/ID/f32 ve kararlı P21 korunur; yeni deneyler V'de. Ara sonuçlar yerel, genel doğrulanmış BPE üstünlüğünde kullanıcıya bilgi.

P95 üzerine yalnız features.rs, geçici deskriptör String/Vec yerine parçalı CRC.5037örnek/7hata/466439CRC ve2084metin/full/ID/wire/484audit/cache/Send+Sync geçti. P95/P96 sürekli sıcak {summary['steady_speedup_vs_baseline']:.3f}; panel {summary['panel_repeat_speedup_vs_baseline']:.3f}; P96/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. Genel hedef tamamlanmadı; bağımsız kalite yok, TEST açılmadı.

Sonucu değerlendir ve P97 hipotezini seç. P94profilinde ilk girdi search/provider, sıcak girdide descriptor/CRC/sort/gate ağırdı. Bir değişikliği bir seferde sına; sonucun kötü olmasını saklama. Eski kaynak ve makbuzları değiştirme.
"""
 write(BASE/'summary.json',summary)
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 with (ROOT/'DEVAM-NOKTASI-P96.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P96.md')]=sha(ROOT/'DEVAM-NOKTASI-P96.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P96',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P95/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P96 sealed; completion controller queues next decision',active_process=None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_baseline'],panel_speedup=summary['panel_repeat_speedup_vs_baseline'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
