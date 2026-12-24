from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');oracle=read(BASE/'results/oracle-validation.json');build=read(BASE/'results/build.json');assert checks['status']==oracle['status']==build['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 old=read(P88/'release-receipt.json')
 for rel,wanted in old['files_sha256'].items():assert sha(P88/rel)==wanted,('P88',rel)
 for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,('external',path)
 results={}
 for arm in ['baseline','fast','bpe']:
  rr=[read(BASE/'results'/f'benchmark-{arm}-{seed}.json') for seed in [8301,8302,8303]];warm=[x for r in rr for x in r['timings'][1:]]
  assert all(t['probability_max_error']<1e-5 for r in rr for t in r['timings'])
  results[arm]=dict(warm_total_seconds=st.median(x['total_seconds'] for x in warm),warm_encoding_seconds=st.median(x['encoding_seconds'] for x in warm),first_encoding_seconds=st.median(r['timings'][0]['encoding_seconds'] for r in rr),first_with_load_seconds=st.median(r['model_load_seconds']+r['tokenizer_load_seconds']+r['timings'][0]['total_seconds'] for r in rr),rss_mib=st.median(x['native']['rss_mib'] for x in warm) if arm!='bpe' else st.median(x['host']['rss_mib'] for x in warm),private_commit_mib=st.median(x['native']['private_commit_mib'] for x in warm) if arm!='bpe' else st.median(x['host']['private_commit_mib'] for x in warm),warm_samples=9,processes=3,positions=warm[0]['positions'],time_range_seconds=[min(x['total_seconds'] for x in warm),max(x['total_seconds'] for x in warm)])
 panel={};digests=set()
 for arm in ['baseline','fast']:
  rr=[read(BASE/'results'/f'panel-{arm}-{i}.json') for i in range(3)]
  for r in rr:
   for x in r['runs']:digests.add(x['wire_sha256'])
  panel[arm]={name:st.median(r['runs'][index]['rpc_seconds'] for r in rr) for index,name in enumerate(['first_seconds','repeat_seconds'])}
  panel[arm].update(rss_mib=st.median(r['runs'][1]['memory']['rss_mib'] for r in rr),private_commit_mib=st.median(r['runs'][1]['memory']['private_commit_mib'] for r in rr),positions=15940,wire_bytes=77913)
 assert len(digests)==1
 summary=dict(stage='P89',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],oracle_validation=oracle,benchmark=results,panel=panel,first_encoding_speedup_vs_p88=results['baseline']['first_encoding_seconds']/results['fast']['first_encoding_seconds'],panel_repeat_speedup_vs_p88=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],warm_time_ratio_vs_p88=results['fast']['warm_total_seconds']/results['baseline']['warm_total_seconds'],warm_time_ratio_vs_bpe=results['fast']['warm_total_seconds']/results['bpe']['warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,accuracy_superiority_demonstrated=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='Profile warm ranking/feature extraction/codec encodability and JSON parsing. Prepare reusable immutable candidate descriptors if justified; context scores and decisions must still be recomputed.')
 write(BASE/'summary.json',summary)
 table='\n'.join(f"| {arm} | {r['warm_total_seconds']*1000:.3f} | {r['first_encoding_seconds']:.3f} | {r['first_with_load_seconds']:.3f} | {r['rss_mib']:.2f} |" for arm,r in results.items())
 report=f'''# P89 — İmkansız ek geçişlerini erken eleme

P88 üzerinde mevcut surface::prefix koşulunun gerekli bir alt koşulu kullanıldı. Sabit ek hedef içinde hiç bulunmuyorsa normal prefix eşleşmesi mümkün değildir. Boş ekler, TAM_IMP/COP_PRESENT kök varyantları ve VERB+a/e daralmasının dört ünlü ihtimali korunur. Ayrıntılı gerekçe ve hata kapsamı PROOF.md dosyasında.

Kurallar, adaylar, geçerli çocukların sırası, ziyaret edilen durumlar, arama bütçeleri, search_complete, puanlar, f32, ID ve wire korunur. Yapılmayan apply çağrılarını sayan iş sayaçları azalır; bunlar anlamsal sonuç eşitliği diye sunulmaz. Replay aynıdır. Seçili P21 değiştirilmedi.

## Doğrulama

Eski apply denetimi 2.084 metinde toplam {oracle['corpus_oracle_checked_transitions']:,} erken elenen geçişin gerçekten None olduğunu doğruladı. Eski dal Some veya hata döndürse deney duracaktı. Oracle ve üretim kolunun her birinde 86 ham analiz, 288 farklı bütçe analizi, 86 aday grubu ve 32 tam altın analiz sabit P82 özetleriyle aynı. Ham analiz özeti visited_nodes ve search_complete içerir; iş sayaçları içermez.

Üretim kolunda ayrıca 2.084 fiziksel ID/P85 wire/P84 geri açma/UTF-8 eşitliği; 484 tam aday-puan-kabul denetimi; 48 smoke ve 56 cache denetimi geçti. Rust testleri tüm donmuş satırlar ve sentetik kökler üzerinde gerçek surface::prefix kabulünün filtreden geçtiğini ve statik MID hata biçimlerini kontrol eder. Sayılar unit-r1-console.log içindedir. İlk test, devre dışı VOICE_CAUS_STACK gösterim satırını yürütülebilir sanarak başarısız oldu; MID biçim kontrolü gerçek by_class satırlarına sınırlandı. Üretim kodu değişmedi; ilk log ve kaynak results/test-correction.json ile korunur. Model yeniden eğitilmedi; eski sınıflandırıcının olasılıkları 1e-5 toleransı içinde. Bağımsız kalite iddiası yok, TEST kullanılmadı.

## Aynı oturumda karşılaştırma

Üç süreç/kol, ilk + üç sıcak geçiş. Sıcak sütun dokuz örneğin ortancası; OS dosya önbelleği temizlenmedi. Ortak Python/NumPy başlangıcı dışarıda.

| Kol | Sıcak uçtan uca ms | İlk kodlama sn | Yükleme + ilk sn | RSS MiB |
|---|---:|---:|---:|---:|
{table}

RSS native kollarda yalnız Rust motoru, BPE'de NumPy modelini de içeren host sürecidir; tek başına adil toplam RAM kıyası değildir. Eşlenmiş dosya sayfaları RSS içinde; sistem toplam fiziksel RAM farkı ölçülmedi. Tüm host/native/private kayıtlar ham JSON'da.

84 metin, üç süreç/kol: P88 ilk {panel['baseline']['first_seconds']:.3f} sn / tekrar {panel['baseline']['repeat_seconds']:.3f} sn; P89 ilk {panel['fast']['first_seconds']:.3f} sn / tekrar {panel['fast']['repeat_seconds']:.3f} sn. Tekrar da 4 MiB / 1024 giriş sınırı nedeniyle aday önbellek kayıpları içerir. Her geçiş 15.940 ana konum, 77.913 wire baytı üretir.

İlk kodlama P88/P89 hız oranı {summary['first_encoding_speedup_vs_p88']:.3f}×; panel tekrar oranı {summary['panel_repeat_speedup_vs_p88']:.3f}×. Sıcak P89/P88 süre oranı {summary['warm_time_ratio_vs_p88']:.3f}; bu değer 1 üstündeyse sıcak yolda gerileme vardır ve toplam iyileşme diye saklanmaz. Sıcak uçtan uca P89/BPE süre oranı {summary['warm_time_ratio_vs_bpe']:.3f}. Daha az konum, daha az byte veya daha iyi kalite demek değildir; genel BPE üstünlüğü kanıtlanmadı.

## Tekrarlama ve devam

`src/engine` ve `src/main.rs`; `scripts/build.py` Rust 1.95.0 opt-level3, panic abort, codegen-units1 ile fast ve suffix_oracle kollarını derler. `scripts/run.py` ilk seri akışı, `scripts/resume.py` test kapsam düzeltmesinden sonraki tamamlanan akışı gösterir. Sonuçlara yazarken mevcut dosyanın üzerine yazmayı reddeder. `pre-validation-freeze.json` kaynakları ölçüm öncesinde sabitler. Eski P88 makbuzunun bütün dosyaları yeniden doğrulandı.

Sonraki P90 önce aynı derleme seçenekleriyle P88 yeniden derleme kontrolünü yapmalı; sıcak farkın derleme/yerleşim kaynaklı olup olmadığını ayırmalı. Ardından sıcak çalışmadaki özellik çıkarma, codec uygunluğu ve JSON maliyetini profillemeli; bağlamdan bağımsız aday bilgisinin hazırlanmasını araştırmalı. Aday/puan/kapı kararı korunur. Ara rapor kullanıcıya sunulmaz; sürekli deney talimatı yürürlükte.
'''
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 note=f'''# P89 — İmkansız ek geçişleri

Deney `{BASE}`. Önce `V:\\TurkTokenizer\\Deneyler\\autonomous-state.json` dosyasını oku. Kullanıcı kesintisiz deney, her deney için otomatik onay ve yalnız doğrulanmış genel BPE üstünlüğünde bildirim istedi. Aktif hedef ve 15 dakikalık heartbeat `t-rktokenizer-bpe-deney-d-ng-s` var. Aktif çalışanı çoğaltma. Yeni dosyalar V'de; eski sürümler korunur.

P89 mevcut prefix koşulundan gerekli ek görünümü filtresi türetti; sıfır ek, TAM_IMP/COP_PRESENT ve VERB+a/e daralma istisnaları korunur. {oracle['corpus_oracle_checked_transitions']:,} elenen eski apply dalı None verdi. 86 ham / 288 bütçe / 86 aday / 32 tam analiz iki kolda sabit özetlerle aynı. 2084 ID/wire/decode, 484 audit, 48 smoke, 56 cache denetimi geçti. İş sayaçları daha az apply nedeniyle değişir; ziyaret edilen durum, bütçe, aday, puan, ID/f32 değişmez. Gerekçe PROOF.md içinde.

İlk 14 kodlama P88/P89 hız oranı {summary['first_encoding_speedup_vs_p88']:.3f}; 84 tekrar {summary['panel_repeat_speedup_vs_p88']:.3f}. Sıcak toplam P89/BPE {summary['warm_time_ratio_vs_bpe']:.3f}. Genel hedef tamamlanmadı; yeni bağımsız kalite yok. Kapalı TEST kullanılmadı. Seçili P21 aynı.

Sıcak P89/P88 oranı {summary['warm_time_ratio_vs_p88']:.3f}; sıcak gerilemeyi saklama. Sonraki P90 önce P88 aynı derleme seçenekleriyle yeniden derleme kontrolünü yapmalı. Sonra sıcak özellik çıkarma, codec uygunluğu ve JSON ayrıştırmasını profille. Değişmez aday tanımlarını önceden hazırlamak hipotezi sınanabilir; bağlama bağlı puanlar ve kapı her seferinde yeniden hesaplanmalı. `src/engine` P89 motorudur, `bin/fast.exe` aynı P85 wire arayüzü. Hash makbuzunu koru; eski kaynakları düzenleme. Karşılaştırmaları aynı oturumda ve seri yürüt.
'''
 with (ROOT/'DEVAM-NOKTASI-P89.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P89.md')]=sha(ROOT/'DEVAM-NOKTASI-P89.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P89',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P88/'release-receipt.json'),public_default_changed=False,new_independent_accuracy_claim=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P89 sealed; continue P90 warm-path profiling',active_process=None,next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),first_speedup=summary['first_encoding_speedup_vs_p88'],panel_speedup=summary['panel_repeat_speedup_vs_p88'],bpe_ratio=summary['warm_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
