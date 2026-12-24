from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');cache=read(BASE/'results/cache-validation.json');scope=read(BASE/'results/source-scope.json');assert checks['status']==cache['status']==scope['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 for version in [P89,P90]:
  old=read(version/'release-receipt.json')
  for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
  for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 assert [p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P89/'src/engine'/p.name)]==['runtime.rs']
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
 summary=dict(stage='P91',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],cache_validation=cache['counts'],source_changes=scope['changed'],benchmark=results,panel=panel,steady_speedup_vs_p89=results['baseline']['steady_warm_total_seconds']/results['fast']['steady_warm_total_seconds'],panel_repeat_speedup_vs_p89=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],steady_time_ratio_vs_bpe=results['fast']['steady_warm_total_seconds']/results['bpe']['steady_warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,a1_ranker_gate_source_unchanged=True,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Evaluate whether avoiding repeated candidate JSON parsing in encode-only path can save the remaining warm cost while preserving full/audit output and accounting for every retained cache field. Keep this within runtime layer; no A1/scorer/gate change.')
 write(BASE/'summary.json',summary)
 table='\n'.join(f"| {arm} | {r['early_warm_total_seconds']*1000:.3f} | {r['steady_warm_total_seconds']*1000:.3f} | {r['first_with_load_seconds']:.3f} |" for arm,r in results.items())
 report=f'''# P91 — Runtime aday hazırlığının yeniden kullanımı

Kullanıcı bekleyen özel kapsam onayına “onayla dostum tüm onayı baştan verdim ya zaten” yanıtını verdi; scope-approval.json ve proje P91-SCOPE-APPROVAL.md kaydı vardır. Otomatik devam yeniden etkinleştirildi.

P89 motorunun yalnız runtime.rs dosyası değişti. Değişmez Candidate alanları Arc içinde yeniden kullanılır. Public candidates çağrısı yeni codec hazırlığını tetiklemez; hazırlık eski process yolunun aynı noktasında tembel çalışır. Bağlam/özellik çıkarma, sıralama, f32 toplama, kapı ve karar her seferinde yeniden hesaplanır. A1 arama/kural/projection, ranking, features, gate, numeric ve ağırlıklar aynı. JSON cache ayrıştırması bu aşamada aynıdır. Runtime Send+Sync derleme kontrolü geçti.

## Bellek sözleşmesi

Ek Vec kapasitesi, dört String'in kapasitesi ve Arc veri/kontrol bloğu aynı 4 MiB/1024 giriş payload bütçesine dahil. Öğe bu bütçeye sığmazsa yalnız JSON kaydı tutulur; hazırlanmış aday geçici kullanılır. Cache muhasebesi allocator ve VecDeque boş kapasite üst giderlerini kapsayan toplam süreç RAM'i değildir. Gerçek RSS/private commit ayrıca ölçülür. Önceki çalışma penceresindeki farka dayanarak bütçe gizlice artırılmadı.

## Davranış doğrulaması

2.084 metinde fiziksel ID, P85 wire, P84 geri açma ve UTF-8 eşitliği; 484 tam aday/puan/karar denetimi; 48 smoke ve 56 ek cache denetimi geçti. Ek 444 farklı bağlam/bütçe audit, 6 clear sonrası audit, 1.100 kapasite/ID kontrolü geçti. Cache0, 1/128/4096/65536/4194304 bayt, tek büyük öğe fallback, 1024 giriş tahliyesi kontrol edildi. Model eğitilmedi; sabit sınıflandırıcı olasılıkları 1e-5 toleransı içinde aynı. Bağımsız kalite iddiası yok; kapalı TEST açılmadı.

## Aynı oturum karşılaştırması

Her kol üç süreç; ilk + 20 sıcak tekrar. İlk üç sıcak toplam dokuz, son altı toplam 18 örnek. İki pencere de raporlanır. P90 tanısı kısa pencerenin sistem yerleşimine duyarlı olduğunu göstermişti; bu protokol ölçümden önce sabitlendi.

| Kol | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
{table}

Sürekli sıcak P89/P91 hız oranı {summary['steady_speedup_vs_p89']:.3f}×; P91/BPE süre oranı {summary['steady_time_ratio_vs_bpe']:.3f}×. OS dosya önbelleği temizlenmedi. Ortak Python/NumPy başlangıcı hariçtir; native tembel yüklemesi ilk kodlamanın içindedir. Native ve host RSS/private ayrı JSON alanlarındadır; toplam RSS paylaşılan sayfaları iki kez sayabilir ve sistem toplam RAM farkı değildir.

84 metin üç süreç/kol: P89 ilk {panel['baseline']['first_seconds']:.3f} / tekrar {panel['baseline']['repeat_seconds']:.3f} sn; P91 ilk {panel['fast']['first_seconds']:.3f} / tekrar {panel['fast']['repeat_seconds']:.3f} sn. Tekrar hız oranı {summary['panel_repeat_speedup_vs_p89']:.3f}×. Tekrar cache kaçırmaları P89 {panel['baseline']['repeat_cache_misses']:.0f}, P91 {panel['fast']['repeat_cache_misses']:.0f}; ek hazırlık alanlarının tahliye etkisi saklanmaz. Her panel geçişi 15.940 ana konum ve 77.913 wire baytı. Daha az konumun daha az byte veya daha iyi bağımsız kalite olduğu iddia edilmez. Genel BPE üstünlüğü sağlanmadı.

Kaynak src/engine, çalıştırıcı bin/fast.exe; scripts/build.py tam rustc argümanlarını kaydeder. scripts/run.py seri denetim ve ölçüm akışıdır; pre-validation-freeze.json kaynakları ölçüm öncesinde sabitler. P89/P90 makbuzları ve kararlı seçili kilit doğrulandı. Sonraki hipotez yalnız runtime encode yolunda tekrar JSON ayrıştırmasını azaltmak; full/audit çıktıları, bağlam kararları ve bellek muhasebesi korunmalıdır. Bu yeni hipotez henüz sonuç değildir.
'''
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 note=f'''# P91 — Açık onay alındı; runtime Candidate cache doğrulandı

Deney `{BASE}`. Önce autonomous-state.json oku; aktif çalışanı çoğaltma. Kullanıcı 17 Eylül'de özel onay sorusuna “onayla dostum tüm onayı baştan verdim ya zaten” dedi. P91-SCOPE-APPROVAL.md ve scope-approval.json yetkiyi kaydeder; aynı onayı yeniden isteme. Heartbeat t-rktokenizer-bpe-deney-d-ng-s ACTIVE; kullanıcı BPE üstünlüğü/gerçek engel dışında ara rapor istemiyor. Yeni dosyalar V'de, eski makbuzlar korunur.

Yalnız runtime.rs değişti. Candidate alanları Arc ile yeniden kullanılır; bellek kapasitesi aynı 4 MiB/1024 bütçeye dahil. JSON ayrıştırması, A1/kural/arama, ranking/features/gate/numeric ve ağırlıklar aynı. Bağlam kararı cache'lenmez. 2084 ID/wire/UTF8, 484 audit, 48 smoke, 56 cache denetimi; ek 444 bağlam/cache audit, 6 clear, 1100 kapasite/ID testi geçti. Send+Sync korunur. İlk+20 sıcak protokolde ilk3 ve son6 ayrı kaydedildi.

Son6 P89/P91 hız {summary['steady_speedup_vs_p89']:.3f}; 84 tekrar {summary['panel_repeat_speedup_vs_p89']:.3f}; P91/BPE süre {summary['steady_time_ratio_vs_bpe']:.3f}. Panel cache kaçırmaları {panel['baseline']['repeat_cache_misses']:.0f}/{panel['fast']['repeat_cache_misses']:.0f}; tahliye maliyetini gizleme. Genel BPE üstünlüğü yok, yeni kalite yok, TEST açılmadı. Seçili P21 aynı.

Sonraki hipotez: encode-only çalışma yolunda tekrar JSON ayrıştırmasını azaltmak. Yalnız runtime katmanı; full/audit çıktısı, sıralama/kapı ve tüm adaylar aynı. Ek retained veri yine aynı bütçeye dahil edilmeli; artan tahliye varsa raporlanmalı. Önce P91 sonuçlarını değerlendir; planı kanıt gibi sunma.
'''
 with (ROOT/'DEVAM-NOKTASI-P91.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P91.md')]=sha(ROOT/'DEVAM-NOKTASI-P91.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P91',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P90/'release-receipt.json'),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P91 sealed; next approved runtime optimization hypothesis',active_process=None,next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),steady_speedup=summary['steady_speedup_vs_p89'],panel_speedup=summary['panel_repeat_speedup_vs_p89'],bpe_ratio=summary['steady_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
