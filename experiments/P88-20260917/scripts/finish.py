from common import *
import statistics as st,datetime,shutil

def run():
 checks=read(BASE/'results/behavior-validation.json');edges=read(BASE/'results/edge-validation.json');assert checks['status']==edges['status']=='PASS'
 pre=read(BASE/'pre-validation-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in pre['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 old=read(P87/'release-receipt.json')
 for rel,wanted in old['files_sha256'].items():assert sha(P87/rel)==wanted,('P87',rel)
 for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,('external',path)
 results={}
 for arm in ['baseline','state','rows','fast','bpe']:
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
 summary=dict(stage='P88',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),validation=checks['counts'],edge_validation=edges,benchmark=results,panel=panel,first_encoding_speedup_vs_p87=results['baseline']['first_encoding_seconds']/results['fast']['first_encoding_seconds'],panel_repeat_speedup_vs_p87=panel['baseline']['repeat_seconds']/panel['fast']['repeat_seconds'],warm_time_ratio_vs_bpe=results['fast']['warm_total_seconds']/results['bpe']['warm_total_seconds'],public_default_changed=False,all_f32_arithmetic_unchanged=True,accuracy_superiority_demonstrated=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_hypothesis='P89 conservative necessary suffix predicate: reject only rows that cannot satisfy existing surface prefix conditions; preserve candidates, traversal and limits, explicitly distinguish work counters.')
 write(BASE/'summary.json',summary)
 table='\n'.join(f"| {arm} | {r['warm_total_seconds']*1000:.3f} | {r['first_encoding_seconds']:.3f} | {r['first_with_load_seconds']:.3f} | {r['rss_mib']:.2f} |" for arm,r in results.items())
 report=f'''# P88 — Aday üretiminde geçici kopyalar

P87 motorundaki iki kopyalama maliyeti ayrı ve birleşik kollarla ölçüldü. `state` geçişin Node alanlarını Cow ile ödünç alır, değişince veya kabul edilen Out oluşunca sahiplenir. `rows` değişmez morfoloji satırlarının String alanlarını ödünç alır. `fast` ikisini birleştirir. Adaylar, kurallar, sıra, arama sınırları, hata dalları, puanlar, f32 ve wire değişmedi. Deney dosyaları V diskinde; seçili P21 değişmedi.

## Doğrulama

2.084 metinde fiziksel ID, P85 wire, P84 geri açma ve UTF-8 eşitliği; 484 tam aday/puan/kabul denetimi; 48 smoke ve 56 önbellek denetimi geçti. Üç kolun her birinde ek 86 aday ve 32 tam altın analiz eşit. Kaynaklar karşılaştırmadan önce sabitlendi. Model yeniden eğitilmedi; eşit wire aynı model girdisini korur. Eski geliştirme sınıflandırıcısı olasılıkları 1e-5 toleransı içinde; kapalı TEST yok.

Profilde ilk 14 metinde 1.407 milyon Node.out ve 846.153 satır kopyası görüldü. Tanı zamanlayıcıları iç içe ve maliyetlidir; süreleri toplanmaz, gerçek hız sonucu sayılmaz.

## Aynı oturumda karşılaştırma

Her kol üç yeni süreçte; ilk + üç sıcak geçiş. Dokuz sıcak örneğin ortancası. Python/NumPy ortak başlangıcı dışarıda; işletim sistemi dosya önbelleği temizlenmedi.

| Kol | Sıcak uçtan uca ms | İlk kodlama sn | Yükleme + ilk sn | RSS MiB |
|---|---:|---:|---:|---:|
{table}

RSS native kollarda yalnız Rust motorunu, BPE'de NumPy modelini de içeren host sürecini gösterir; tek başına adil toplam bellek karşılaştırması değildir. Ayrıntılı host/native/private ölçümleri JSON dosyalarında. Eşlenmiş dosya sayfaları RSS'e dahildir; sistem genelindeki fiziksel RAM farkı ölçülmedi.

84 metin, üç süreç/kol, ilk ve tekrar geçiş: P87 ilk {panel['baseline']['first_seconds']:.3f} sn / tekrar {panel['baseline']['repeat_seconds']:.3f} sn; P88 ilk {panel['fast']['first_seconds']:.3f} sn / tekrar {panel['fast']['repeat_seconds']:.3f} sn. 4 MiB / 1024 giriş sınırı nedeniyle tekrar geçişi de aday önbellek kayıpları içerir. Her geçişte 15.940 konum ve 77.913 wire baytı aynı.

İlk 14 kodlama hız oranı {summary['first_encoding_speedup_vs_p87']:.3f}×; 84 tekrar hız oranı {summary['panel_repeat_speedup_vs_p87']:.3f}×. Sıcak uçtan uca P88/BPE süre oranı {summary['warm_time_ratio_vs_bpe']:.3f}. BPE'ye genel üstünlük kanıtlanmadı. Daha az konumun daha az byte veya daha yüksek bağımsız kalite anlamına geldiği iddia edilmiyor.

## Yeniden üretim ve devam

Rust 1.95.0, opt-level=3, panic=abort, codegen-units=1. `src/engine_fast` seçilen birleşik kol; `bin/fast.exe` aynı P87 CLI. Diğer kollar `engine_state`, `engine_rows`. `scripts/run.py` kenar doğrulaması, 2084 doğrulaması, 14 ve 84 kıyaslamalarını seri çalıştırır. `scripts/implement.py` ilk kaynak üretiminin kaydıdır; mevcut dizinleri yeniden üretmek için çalıştırılmaz. `pre-validation-freeze.json` kaynak/yürütücü sabitlemesini, `release-receipt.json` bitmiş deneyi belgeler.

Sonraki P89, mevcut prefix koşulunun gerekli bir alt koşuluyla imkansız ek satırlarını ucuz eleme hipotezini ayrı deneyde sınayacak. İnceleme; ünlü daralması, sıfır ekler ve özel TAM_IMP/COP_PRESENT dallarını kapsamalı. Sayaçlar değişirse iş miktarı sayacı ile anlamlı sonuçlar açıkça ayrılmalı. Kullanıcının sürekli deney talimatıyla devam edilir; ara rapor sunulmaz.
'''
 with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
 note=f'''# P88 — Aday üretiminde kopyaları azaltma

Deney `{BASE}`. Kullanıcı sürekli deney ve her deney için otomatik onay istedi; BPE'ye dürüst genel üstünlük sağlanmadan ara rapor gönderme. Aktif hedef ve 15 dakikalık heartbeat `t-rktokenizer-bpe-deney-d-ng-s` var. Önce V diskindeki `autonomous-state.json` dosyasını oku; aktif çalışanı çoğaltma. Yeni dosyalar V'de, eski sürümler korunur.

P88 `engine_fast` P87'deki Node/Row kopyalarını Cow ile azaltır. Aday/puan/ID/f32 aynı. 2084 ID/wire/decode, 484 tam audit, 48 smoke, 56 ek cache denetimi geçti; üç kolun her biri ek 86 aday / 32 tam analizde eşit. İlk 14 kodlama P87/P88 hız oranı {summary['first_encoding_speedup_vs_p87']:.3f}; 84 tekrar oranı {summary['panel_repeat_speedup_vs_p87']:.3f}. Sıcak toplam P88/BPE oranı {summary['warm_time_ratio_vs_bpe']:.3f}; genel hedef tamamlanmadı. Rapor ve ham ölçümler deney dizininde. Tarihsel sayılarla güncel süreleri karıştırma. Yeni bağımsız kalite yok, TEST açılmadı.

Sonraki P89: değişmez satırın ek yüzeyi hedefte bulunamıyorsa prefix kabulü mümkün mü? Boş ek, TAM_IMP, COP_PRESENT ve VERB+a/e daralma istisnalarını koruyan gerekli koşul geliştirilir. Tanı kolu her elenen dalı eski apply ile kontrol edip None doğrular; tam aday/puan eşitliği ayrıca aranır. Arama sırası ve bütçeleri değişmez. Tanı iş sayaçlarının değişimi açıkça kayıtlı olmalı. Henüz kabul edilmiş iyileştirme sayma. P88 kaynak `src/engine_fast`, ana program `src/main.rs`, ortak yardımcı `src/mapped_hybrid.rs`.
'''
 with (ROOT/'DEVAM-NOKTASI-P88.md').open('x',encoding='utf8') as f:f.write(note)
 external=dict(pre['external_files_sha256']);external[str(ROOT/'DEVAM-NOKTASI-P88.md')]=sha(ROOT/'DEVAM-NOKTASI-P88.md')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P88',status='COMPLETE',engineering='PASS',files_sha256=files,external_files_sha256=external,previous_receipt_sha256=sha(P87/'release-receipt.json'),public_default_changed=False,new_independent_accuracy_claim=False,bpe_overall_superiority_demonstrated=False))
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(last_completed=BASE.name,current_phase='P88 sealed; continue P89',active_process=None,next_action=summary['next_hypothesis'],updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),first_speedup=summary['first_encoding_speedup_vs_p87'],panel_speedup=summary['panel_repeat_speedup_vs_p87'],bpe_ratio=summary['warm_time_ratio_vs_bpe'],free_v_gib=shutil.disk_usage(BASE).free/2**30)),flush=True)
if __name__=='__main__':run()
