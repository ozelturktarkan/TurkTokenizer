from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');oracle=read(BASE/'results/feature-oracle.json');assert checks['status']==oracle['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 old=read(P86/'release-receipt.json')
 for rel,wanted in old['files_sha256'].items():assert sha(P86/rel)==wanted,('P86',rel)
 for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,('external',path)
 results={}
 for arm in ['baseline','fast','bpe']:
  rr=[read(BASE/'results'/f'benchmark-{arm}-{seed}.json') for seed in [8301,8302,8303]];warm=[x for r in rr for x in r['timings'][1:]]
  assert all(t['probability_max_error']<1e-5 for r in rr for t in r['timings'])
  results[arm]=dict(warm_total_seconds=st.median(x['total_seconds'] for x in warm),warm_encoding_seconds=st.median(x['encoding_seconds'] for x in warm),warm_ranking_phase_seconds=st.median(x['stats']['phase_seconds'][2] for x in warm) if arm!='bpe' else None,first_with_load_seconds=st.median(r['model_load_seconds']+r['tokenizer_load_seconds']+r['timings'][0]['total_seconds'] for r in rr),rss_mib=st.median(x['native']['rss_mib'] for x in warm) if arm!='bpe' else st.median(x['host']['rss_mib'] for x in warm),private_commit_mib=st.median(x['native']['private_commit_mib'] for x in warm) if arm!='bpe' else st.median(x['host']['private_commit_mib'] for x in warm),warm_samples=9,processes=3,positions=warm[0]['positions'],time_range_seconds=[min(x['total_seconds'] for x in warm),max(x['total_seconds'] for x in warm)])
 summary=dict(stage='P87',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),feature_oracle=oracle,validation=checks['counts'],benchmark=results,warm_speedup_vs_p86=results['baseline']['warm_total_seconds']/results['fast']['warm_total_seconds'],warm_time_ratio_vs_bpe=results['fast']['warm_total_seconds']/results['bpe']['warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,accuracy_superiority_demonstrated=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Profile and reduce per-transition allocation and repeated Unicode work in candidate generation; keep raw candidates and scores exact.')
 write(BASE/'summary.json',summary)
 report=f'''# P87 — Bağlam ve CRC32 tekrarlarının kaldırılması

P86 motorundaki özellik hesabı aynı CRC32 özelliklerini üretecek şekilde düzenlendi. Sözcük, komşular ve uzak bağlam önekleri her adayda yeniden normalize edilmiyor; bir sıralama çağrısında ortak hazırlanıyor. CRC32 önek durumu devam ettirilerek geçici birleştirilmiş metinler azaltılıyor. Kanonik yol ikinci kez ayrıştırılmıyor. Ağırlıklar, özellik sırası, f32 toplama, aday motoru, kabul kapısı ve P85 wire aynı.

## Doğrulama

{oracle['cases']} sentetik/gerçek özellik örneği, {oracle['exact_crc_features']} tam CRC özelliği eski kaynakla birebir aynı; {oracle['error_cases']} hatalı girdi durumu aynı reddi verdi. 2.084 metinde fiziksel ID/P85 wire/P84 geri açma/UTF-8 eşitliği; 484 tam aday-puan denetimi; 48 smoke ve 56 ek önbellek denetimi geçti. Bu, bağımsız kalite ölçümü değil, davranış koruma kanıtıdır.

## Aynı oturumdaki 14 yorum kıyaslaması

Üç süreç/kol, ilk + üç sıcak geçiş, dokuz sıcak örneğin ortancası. Aynı donmuş P85 basit araştırma sınıflandırıcısı; HF BPE aynı NumPy altyapısı. P86'nın tarihsel rapor süreleriyle karıştırılmamalıdır.

| Kol | Sıcak uçtan uca ms | Açılış + ilk sn | RSS MiB |
|---|---:|---:|---:|
| P86 güncel referans | {results['baseline']['warm_total_seconds']*1000:.3f} | {results['baseline']['first_with_load_seconds']:.3f} | {results['baseline']['rss_mib']:.2f} |
| P87 | {results['fast']['warm_total_seconds']*1000:.3f} | {results['fast']['first_with_load_seconds']:.3f} | {results['fast']['rss_mib']:.2f} |
| HF BPE | {results['bpe']['warm_total_seconds']*1000:.3f} | {results['bpe']['first_with_load_seconds']:.3f} | {results['bpe']['rss_mib']:.2f} |

P87/P86 sıcak hız oranı {summary['warm_speedup_vs_p86']:.3f}. P87 süresi BPE'nin {summary['warm_time_ratio_vs_bpe']:.3f} katı; hedef tamamlanmadı. İlk iki RSS satırı yalnız native Rust, BPE satırı NumPy modeli de içeren host sürecidir; bu sütun tek başına adil toplam bellek kıyası değildir. Ayrıntılı host/native değerler benchmark JSON dosyalarında. Eşlenmiş dosya sayfaları RSS içinde; sistem toplam RAM farkı ölçülmedi.

İşletim sistemi önbelleği temizlenmedi; ilk geçiş uygulama aday önbelleği boş demektir. 84 metinlik yeni hız iddiası yapılmadı. Bütün 2.084 wire girdisi P85 ile aynı olduğundan model girdileri korunur; yeni öğrenme/kalite optimizasyonu yapılmadı.

## Yeniden üretim

Kaynak `src/engine`; arayüz `src/main.rs`, yürütücü `bin/fast.exe`. P86 ile aynı CLI argümanları. Derleme rustc 1.95.0, opt-level=3, panic=abort, tek codegen unit. `src/feature_oracle.rs` doğrudan eski ve yeni özellik kaynaklarını karşılaştırır. `scripts/run.py` pilot, davranış doğrulaması ve karşılaştırmayı seri yürütür; sonuç dosyaları üzerine yazmayı reddeder. `pre-validation-freeze.json` ölçülen kaynakları sabitler. Eski sürümler değişmedi.

Kullanıcının sürekli deney talimatıyla sonraki aşamaya devam edilir. Ara rapor kullanıcıya sunulmaz; bu dosya araştırma kaydıdır.
'''
 (BASE/'REPORT.md').write_text(report,encoding='utf8')
 note=f'''# P87 — Özellik hesaplaması aynı sonuçla hızlandırıldı

Deney: `{BASE}`. Önce `autonomous-state.json` dosyasını oku: kullanıcı 16/17 Eylül gecesi sürekli deney, her deney için otomatik onay ve yalnız BPE üstünlüğü doğrulanınca bildirim istedi. Aktif hedef var; heartbeat `t-rktokenizer-bpe-deney-d-ng-s` 15 dakikada bir aynı göreve dönüyor. Ara başarıyı hedefin tamamlanması sayma. İstenen genel onay sandbox sınırlarını değiştirmez. Yerel bilgisayar ve uygulama açık olmalı.

P87, P86'nın `features.rs` ve `ranking.rs` kopyalarında bağlamı bir kez hazırlama, CRC32 öneklerini yeniden kullanma, kanonik yolu tek ayrıştırma değişikliklerini yaptı. Aday/puan/kabul/ID davranışı aynı. {oracle['cases']} özellik örneğinde {oracle['exact_crc_features']} CRC tam aynı; 2.084 metinde ID/wire/decode eşitliği, 484 tam denetim, 48 smoke, 56 ek önbellek denetimi geçti.

Üç süreç/kol dokuz sıcak örnek: güncel P86 {results['baseline']['warm_total_seconds']*1000:.3f} ms; P87 {results['fast']['warm_total_seconds']*1000:.3f} ms; BPE {results['bpe']['warm_total_seconds']*1000:.3f} ms. P87/P86 hız {summary['warm_speedup_vs_p86']:.3f}×. Tarihsel P86 değerleriyle doğrudan kıyaslama yapma. BPE hâlâ {summary['warm_time_ratio_vs_bpe']:.3f}× hızlı; kalite ve temsil maliyeti üstünlüğü kanıtlanmış değil. Yeni bağımsız kalite, kapalı TEST veya eğitim yok.

Sonraki anlamlı yön: aday üretimindeki kopyalama/Unicode dönüşümü maliyetlerini profille. `rules.apply` her geçişte `n.out()` kopyaları, `Row.surface_row()` String kopyaları ve `surface.phonetic -> unicode.lower` tekrarları içeriyor. Önce ölç, sonra değişmez aday/puan ve f32 sözleşmesini koruyarak ayrı P88'de sına. Henüz doğrulanmış kazanç sayma. Aktif süreç varsa çoğaltma. Eski dosyaları silme/taşıma; yeni deneyler V'de.
'''
 with (ROOT/'DEVAM-NOKTASI-P87.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P87.md')]=sha(ROOT/'DEVAM-NOKTASI-P87.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P87',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P86/'release-receipt.json'),public_default_changed=False,new_independent_accuracy_claim=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P87 sealed; continue P88 candidate profiling',active_process=None,next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),warm_speedup=summary['warm_speedup_vs_p86'],bpe_ratio=summary['warm_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()