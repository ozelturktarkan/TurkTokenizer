from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P91,P90]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert [p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P91/'src/engine'/p.name)]==['runtime.rs']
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
 summary=dict(stage='P92',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_p91=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_p91=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_ranker_gate_source_unchanged=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Investigate reuse of lowercase/capitalization/context-prefix preparation within each raw text group. Prove identical feature CRCs and f32 scores; no persistent sentence decision cache and no A1/gate change.')
 write(BASE/'summary.json',summary)
 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())

 report=f"""# P92 — Encode yolunda JSON tekrarları

P91 üzerine yalnız runtime.rs değişti. Encode-only cache isabetinde büyük aday JSON'u yeniden ayrıştırılmaz; hazırlanmış Candidate alanları ve search_complete kullanılır. Kabul edilen tek yolun fiziksel parçaları mevcut Candidate.preference JSON'undan okunur. Full/audit/public candidates eski tam JSON yolunu korur. Bağlam, özellik çıkarma, puanlama, f32 toplama ve kapı her çağrıda aynı kaynakla çalışır. A1/ranking/features/gate/numeric ve ağırlıklar aynı; seçili P21 değişmedi.

İlk fiziksel Part vektörü prototipi hiç derlenmedi veya ölçülmedi; src/prototype_physical altında korundu. Ölçüm öncesinde bu bilgi preference içinde zaten bulunduğu için ikinci depo kaldırıldı. effective-protocol.json ve results/pre-timing-design-refinement.json bu kararı kaydeder. Yeni search_complete/padding ve tüm kapasiteler 4 MiB/1024 payload sınırında sayılır. Gerçek RSS/private ayrıca ölçülür; allocator/VecDeque üst giderleri cache payload ile karıştırılmaz.

## Doğrulama

Her 2084 metin encode-only wire ve encode-only fiziksel ID yolundan geçti. Ayrıca önceki 2084 tam analiz/ID/wire/UTF8/P84 geri açma, 484 tam aday-puan-karar audit, 48 smoke, 56 cache kontrolü geçti. Ek 444 bağlam/bütçe örneğinde raw_encode ve audit eşitliği; 6 clear, 1100 kapasite/ID, cache0/tiny/normal/oversize/1024 tahliye denetimleri geçti. Runtime Send+Sync korunur. Model eğitilmedi; eski olasılıklar 1e-5 toleransı içinde aynı. Yeni bağımsız kalite yok; kapalı TEST kullanılmadı.

## Aynı oturum karşılaştırması

Üç süreç/kol; ilk + 20 sıcak tekrar. İlk üç sıcak 9, son altı 18 örneğin ortancası. OS dosya önbelleği temizlenmedi. Ortak Python/NumPy başlangıcı dışarıda; native tembel yüklemesi ilk encode içinde.

| Kol (baseline=P91) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
{table}

Sürekli sıcak P91/P92 hız oranı {summary['steady_speedup_vs_p91']:.3f}; P92/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}. Native ve host bellek ayrı JSON alanlarında; toplam RSS paylaşılan sayfaları iki kez sayabilir, sistem RAM farkı değildir.

84 metin: P91 ilk {panel['baseline']['first_seconds']:.3f} / tekrar {panel['baseline']['repeat_seconds']:.3f} sn; P92 ilk {panel['fast']['first_seconds']:.3f} / tekrar {panel['fast']['repeat_seconds']:.3f} sn. Tekrar hız oranı {summary['panel_repeat_speedup_vs_p91']:.3f}. Tekrar cache kaçırmaları {panel['baseline']['repeat_cache_misses']:.0f}/{panel['fast']['repeat_cache_misses']:.0f}. Her geçiş 15940 ana konum, 77913 wire baytı. Daha az konum, daha az byte veya daha yüksek kalite demek değildir. Genel BPE üstünlüğü kanıtlanmadı.

scripts/build.py tam derleyici argümanlarını, scripts/run.py seri akışı, pre-validation-freeze.json kaynak sabitlemesini kaydeder. P91/P90 makbuzları ve kararlı kilit doğrulandı. Kullanıcının açık onayı sürüyor; aynı onay tekrar istenmez.

Sonraki hipotez: aynı ham metin grubu içinde lower/capital/bağlam öneklerini tekrar hazırlamayı azaltmak. A3 özellik/CRC/indeks/f32 skorları bit düzeyinde aynı kalmalı; A1 ve kapı değişmez. Bağlam her istekte yeniden hesaplanır; kalıcı cümle kararı cache'lenmez. Bu henüz sonuç değildir.
"""
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 note=f"""# P92 — Encode-only JSON tekrarları azaltıldı

Deney {BASE}. Önce autonomous-state.json oku, çalışanı çoğaltma. Kullanıcı bekleyen kapsamı “onayla dostum tüm onayı baştan verdim ya zaten” yanıtıyla onayladı. P91-SCOPE-APPROVAL.md ve P91 scope-approval.json kaydı vardır. Heartbeat t-rktokenizer-bpe-deney-d-ng-s ACTIVE. Ara rapor yerine dosya kaydı; eski sürümler korunur, yeni deneyler V'de.

Yalnız runtime.rs değişti: encode-only cache isabetinde büyük aday JSON ayrıştırması yok; seçilen kabul yolunun parçaları mevcut preference JSON'undan okunur. Full/audit/public candidates aynı. search_complete ve tüm kapasiteler 4 MiB/1024 bütçede. Hiç derlenmeyen fiziksel Part depo prototipi arşivde. A1/ranking/features/gate/numeric ve ağırlıklar aynı.

2084 encode-only wire+ID, ayrıca 2084 full/484 audit/48 smoke/56 cache ve 444 bağlam/cache, 6 clear, 1100 kapasite/ID kontrolleri geçti. Son6 P91/P92 hız {summary['steady_speedup_vs_p91']:.3f}; 84 tekrar {summary['panel_repeat_speedup_vs_p91']:.3f}; P92/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. Genel hedef tamamlanmadı; yeni bağımsız kalite yok; TEST açılmadı.

Sonraki hipotez: metin grubu içinde yinelenen lower/capital/bağlam önek hazırlığını tekilleştirmek. A3 CRC/indeks/f32 skorları eskiyle aynı olmalı. A1 ve A2 kapısı aynı. Her istekte yeni bağlam hesaplanmalı; cümle kararını cache'leme. P87 özellik oracle örnekleri tekrar kullanılabilir; tam motor eşitliği de gerekir. P92 src/engine ve bin/fast.exe güncel araştırma referansıdır.
"""
 with (ROOT/'DEVAM-NOKTASI-P92.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P92.md')]=sha(ROOT/'DEVAM-NOKTASI-P92.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P92',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P91/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P92 sealed; next exact context-preparation hypothesis',active_process=None,next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_p91'],panel_speedup=summary['panel_repeat_speedup_vs_p91'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
