"""Summarize sealed-source validation and measurements without editing prior stages."""
import sys,statistics,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p81_common import *
def stats(values):
 return dict(median=statistics.median(values),minimum=min(values),maximum=max(values),samples=values)
def profile(name):
 rows=[read(p) for p in sorted((BASE/"results").glob(f"benchmark-v1-*-{name}.json"))]
 assert len(rows)==3 and all(r["status"]=="PASS" for r in rows)
 return dict(
  first_14_encode_s=stats([r["phases"][0]["total_seconds"] for r in rows]),
  warm_28_encode_s=stats([sum(p["total_seconds"] for p in r["phases"][1:]) for r in rows]),
  load_s=stats([r["loaded"]["load_seconds"] for r in rows]),
  rss_after_first_14_mib=stats([r["phases"][0]["info"]["memory"]["working_set_bytes"]/2**20 for r in rows]),
  rss_after_warm_28_mib=stats([r["phases"][-1]["info"]["memory"]["working_set_bytes"]/2**20 for r in rows]),
  private_after_first_14_mib=stats([r["phases"][0]["info"]["memory"]["private_bytes"]/2**20 for r in rows]),
  peak_rss_mib=stats([r["phases"][-1]["info"]["memory"]["peak_working_set_bytes"]/2**20 for r in rows]),
  process_counts=[len(r["inventory"]["processes"]) for r in rows],python_dll_counts=[r["inventory"]["python_dlls"] for r in rows])
old=read(P80/"summary.json")
reg=read(BASE/"results/regression-v1-all-summary.json")
pkg=read(BASE/"results/packaged-runtime.json")
edges=read(BASE/"results/edges-v1.json")
library=read(BASE/"results/library-check.json")
assert all(r["status"]=="PASS" for r in [reg,pkg,edges,library])
profiles={k:profile(k) for k in ["default8","memory2"]}
legacy=old["benchmark"]["p78"]
default=profiles["default8"]
unchanged=[];modified=[];added=[]
for p in sorted((BASE/"src").glob("*.rs")):
 reference=P79/"src"/p.name
 if not reference.exists():added.append(p.name)
 elif sha(p)==sha(reference):unchanged.append(p.name)
 else:modified.append(p.name)
assert set(modified)=={"main.rs","search.rs","tables.rs"},modified
runtime_source="\n".join(p.read_text(encoding="utf8") for p in (BASE/"src").glob("*.rs"))
for marker in ["std::process::Command","Command::new(","pyo3","Py_Initialize"]:
 assert marker not in runtime_source,marker
write(BASE/"results/source-audit.json",dict(status="PASS",P79_unchanged=unchanged,P79_modified=modified,P81_added=added,changes=dict(main="Standalone CLI and JSONL host replaces component-only transport.",search="Only search/replay visibility promoted to pub; frozen search behavior retained.",tables="Bounded upper-node cache and small buffered disk reads; no data/model change."),no_python_embedding_or_child_launch_markers=True,weight_sha256=sha(BASE/"data/weights-f32.bin")))
summary=dict(status="PASS",stage="P81",implementation="P81-STANDALONE-RUST-v1",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
 reference="P21 stable behavior / P78",binary_sha256=sha(BASE/"bin/turktokenizer-v1.exe"),protocol_sha256=sha(BASE/"protocol-v1.json"),
 benchmark=profiles,historical_P80_P78=legacy,
 ratios=dict(rss_reduction_percent=100*(1-default["rss_after_first_14_mib"]["median"]/legacy["total_rss_after_first_14_mib"]["median"]),first_encode_speedup=legacy["first_14_encode_s"]["median"]/default["first_14_encode_s"]["median"],warm_encode_speedup=legacy["warm_28_encode_s"]["median"]/default["warm_28_encode_s"]["median"]),
 regression=dict(documents=reg["documents"],word_occurrences=reg["occurrences"],full_result_candidate_score_decision_ids_utf8_equal=True,peak_rss_mib=reg["samples"][-1]["info"]["memory"]["peak_working_set_bytes"]/2**20),
 packaged_encode=dict(documents=pkg["documents"],final_rss_mib=pkg["final_encode"]["memory"]["working_set_bytes"]/2**20,peak_rss_mib=pkg["final_encode"]["memory"]["peak_working_set_bytes"]/2**20,python_dlls=pkg["inventory_after"]["python_dlls"],process_count=len(pkg["inventory_after"]["processes"])),
 edge_cases=edges["counts"],rust_library_check=True,python_in_runtime=False,weights_packed=False,model_data_bytes=read(BASE/"results/data-manifest.json")["bytes"],new_independent_accuracy_claim=False,closed_test_used=False,stable_python_loader_changed=False,
 historical_token_totals=old["token_totals"],historical_classification_means=old["classification_means"],classification_retrained_in_P81=False)
write(BASE/"summary.json",summary)
def tr(x,d=2):return f"{x:.{d}f}".replace(".",",")
def v(profile,key):return profile[key]["median"]
table=f"""| Ölçüm | P78 hibrit, P80 ölçümü | P81 Rust, 8 MiB önbellek | P81 Rust, 2 MiB önbellek |
|---|---:|---:|---:|
| İlk 14 metin sonrası tüm uygulama RSS | {tr(v(legacy,'total_rss_after_first_14_mib'))} MiB | {tr(v(default,'rss_after_first_14_mib'))} MiB | {tr(v(profiles['memory2'],'rss_after_first_14_mib'))} MiB |
| İlk 14 metni kodlama | {tr(v(legacy,'first_14_encode_s'))} sn | {tr(v(default,'first_14_encode_s'))} sn | {tr(v(profiles['memory2'],'first_14_encode_s'))} sn |
| Aynı metinlerin iki sıcak turu, toplam 28 kodlama | {tr(v(legacy,'warm_28_encode_s'))} sn | {tr(v(default,'warm_28_encode_s'))} sn | {tr(v(profiles['memory2'],'warm_28_encode_s'))} sn |
| Model açılışı | {tr(v(legacy,'load_s'))} sn | {tr(v(default,'load_s'))} sn | {tr(v(profiles['memory2'],'load_s'))} sn |
| Uygulama süreç sayısı | 3 | 1 | 1 |
"""
report=f"""# P81 — Python gerektirmeyen tam Rust çalışma zamanı

## Sonuç

Metin -> sınırlar -> adaylar/projeksiyon -> A3 sıralama -> A2 kabulü -> morfoloji/BPE ID'leri -> geri çözümleme akışı tek Rust sürecine taşındı. P78/P21 davranışı referans alındı. Python yorumlayıcısı, Python DLL'si, PyO3 veya Python alt süreci yok. 345.127 ID, kurallar, modeller ve ham f32 ağırlıkları korundu.

Bağımsız paket: [Kullanım belgesi](release/TurkTokenizer-P81/README.md). Kaynak/API: [runtime.rs](src/runtime.rs), [lib.rs](src/lib.rs). Kullanıcı yeni exe'yi veya Rust kütüphanesini çalıştırır; eski Python load_selected hâlâ eski kararlı giriştir.

## Aynı 14 metinle kaynak kullanımı

{table}
Her sütunda üç ayrı sürecin ortancası. İki Rust profilinin altı koşusu sıralı ve karışık düzende yürütüldü. Ölçüm çalışma kümesi (RSS) anlık görüntüsüdür; tepe bellek değildir. Eski P78 sütunu makbuzlu P80 çalışmasından gelir; aynı oturumda yeniden çalıştırılmadı. Donanım/işletim sistemi koşulları nedeniyle bu oranlar yaklaşık yerel karşılaştırmalardır.

Varsayılan Rust uygulaması bu ölçümde RSS'yi yaklaşık **%{tr(summary['ratios']['rss_reduction_percent'],1)} azalttı**, ilk kodlamayı **{tr(summary['ratios']['first_encode_speedup'])} kat**, sıcak kodlamayı **{tr(summary['ratios']['warm_encode_speedup'])} kat** hızlandırdı.

P80'de sözü edilen 173,70 MiB, üçüncü koşudaki Python sürecinin tüm çalışma kümesiydi; yalnız boş yorumlayıcının maliyeti değildi. Python + native + konsol süreçleri birlikte 190 MiB idi. P81 sütunları uygulamanın tamamını kapsar. Fixture doğrulaması yapan dış test aracının belleği uygulamaya dahil edilmez: uygulama bu araç olmadan da çalışır, model/karar hesaplamasını ona yaptırmaz.

İlk karşılaşma sürelerine kodlama isteği ve JSONL aktarımı dahil, ID/doğrulama/decode kontrolü hariçtir. Açılış ayrı ölçüldü; açılış 16 veri dosyasının SHA-256 doğrulamasını içerir. İşletim sisteminin dosya önbelleği temizlenmedi; “ilk” işletim sistemi disk önbelleğinin soğuk olduğu anlamına gelmez. Çalışma kümesi yapay olarak küçültülmedi.

8 MiB varsayılanı tekrar eden girdilerde avantaj sağladığı için seçildi. 2 MiB seçeneği daha az bellek kullanır fakat aynı girdileri daha sık yeniden hesaplar. Bu seçenekler toplam RAM kotası değildir. Min/max/ham örnekler [summary.json](summary.json) ve results/benchmark-v1-*.json dosyalarında kayıtlıdır.

## Uzun kullanım ve tepe bellek

- Paketlenmiş exe ile 2.084 metnin tamamı aynı süreçte encode/decode edildi. Son RSS: **{tr(summary['packaged_encode']['final_rss_mib'])} MiB**; bu çalışmanın işletim sistemi tepe RSS değeri: **{tr(summary['packaged_encode']['peak_rss_mib'])} MiB**.
- Bütün adayları, puanları ve ayrıntılı analiz nesnelerini üreten ağır doğrulama koşusunda tepe RSS: **{tr(summary['regression']['peak_rss_mib'])} MiB**.
- 14 metinlik üç koşunun en yüksek tepe RSS'si: 8 MiB profilde **{tr(default['peak_rss_mib']['maximum'])} MiB**, 2 MiB profilde **{tr(profiles['memory2']['peak_rss_mib']['maximum'])} MiB**.

Tam uygulamanın <10 MiB olduğu iddia edilmiyor. Uzun veya çok aday üreten metinler çalışma alanını, ayrıntılı analiz ise sonuç nesnelerini büyütebilir. Sınırlı aday önbelleği bu geçici alanların sınırı değildir. Model verileri diskte {tr(summary['model_data_bytes']/2**20)} MiB'dir; bütün dosyalar RAM'e yüklenmez.

## Davranış doğrulaması

**2.084/2.084 belge ve {reg['occurrences']} sözcük karşılaşması geçti.** Orijinal P59 izleri/P56 ID'leriyle tam sonuç nesnesi, adaylar, bütün model puanları, kararlar, seçilen ID'ler ve UTF-8 geri dönüş eşit. Kanonik nesne özeti kayan noktalı değerlerin bitlerini de kapsar. Ham JSON nesne anahtar sırası için byte eşitliği iddia edilmez.

Her belgede hızlı encode API'si tam analiz ID'leriyle ayrıca eşleştirildi. Paketlenmiş exe aynı 2.084 belgeyi temiz PATH/PYTHONHOME ortamında yeniden geçti. Öncesinde ve sonrasında Windows süreç/modül envanteri yalnız bir Rust süreci, sıfır Python DLL'si ve sıfır uygulama alt süreci gösterdi. İkinci geçiş hız karşılaştırması değildir.

Ek kontroller:

- 12 küçük tam sonuç ve 32 uç durum tam sonucu.
- 86 ham analiz, 86 aday kümesi, 288 arama bütçesi durumu.
- 14 ham bayt geri dönüşü, 15 geçersiz ID ve 14 JSON sınır kontrolü.
- Bozuk model dosyasının açılışta reddedilmesi, önbellek temizleme, doğrudan Unicode CLI.
- Dış crate bağımlılığı olmadan çevrimdışı Cargo derlemesi; Rust kütüphanesinde encode/decode/analyze eşitliği.

Bunlar yeniden kullanılan geliştirme/regresyon verileridir. Kapalı TEST açılmadı, yeni bağımsız doğruluk iddiası veya eğitim yapılmadı. P80 duygu sınıflandırması sonuçları tarihsel olarak geçerlidir; bu aşamada sınıflandırıcılar tekrar eğitilmedi. Girdilerin ID'leri değişmediği için taşıma yeni bir dilsel doğruluk artışı iddiası taşımaz.

## Ne değişti?

P79'un doğruluğu daha önce doğrulanmış arama/replay kaynakları devralındı; başarısız performans varsayımı devralınmadı. Kaynak farkı kaydı [source-audit.json](results/source-audit.json) içinde. P79'dan gelen {len(unchanged)} Rust dosyası byte eşit; main.rs yeni uygulama girişi, search.rs yalnız görünürlük değişimi, tables.rs küçük üst düğüm arama önbelleği içeriyor. Yeni Rust katmanları JSON sınırı, projeksiyon/kanonik adaylar, tüm çalışma akışı, bütünlük kontrolü ve kütüphane API'sini tamamlıyor.

Tablolar diskten okunur; her tablo en fazla 127 üst arama düğümünü ve küçük bir okuma tamponunu tutar. Aday önbelleği tam ham sözcük anahtarıyla, en fazla 1.024 girdilik LRU düzenindedir. Yalnız ID isteyen çağrılar bütün cümlenin açıklama nesnelerini biriktirmez.

f32 dosyası değişmedi: {sha(BASE/'data/weights-f32.bin')}. Bit paketleme, kuantizasyon veya yeniden eğitim yok.

## Teslim ve kayıtlar

- [Taşınabilir paket](release/TurkTokenizer-P81/README.md): Windows x64 exe + data; Python betiği içermez.
- [Rust kütüphane örneği](examples/roundtrip.rs), [Cargo.toml](Cargo.toml), [derleme betiği](build.ps1).
- [Donmuş protokol](protocol-v1.json), [tam regresyon özeti](results/regression-v1-all-summary.json), [paket doğrulaması](results/packaged-runtime.json).
- [Nihai makbuz](release-receipt.json): yeni sonuçlar ve önceki sürümlerin korunma kontrolü.

Windows x64 derlemesi bu makinede doğrulandı; başka işletim sistemleri için hazır ikili sunulmuyor. Model ve API uyumluluğu incelenen sözleşmeyle sınırlıdır; bu çalışma evrensel girdiler üzerinde matematiksel eşdeğerlik ispatı değildir.

Bütün yeni kaynak, model kopyası, derleme, geçici ve sonuç dosyaları V diskindedir. C diskinde yalnız yeni DEVAM-NOKTASI-P81.md devam kaydı vardır. Eğitim/etiketleme ve eski doğrulama araçları tarihsel Python kaynaklarında korunur; teslim edilen çıkarım uygulaması bunları çağırmaz.
"""
(BASE/"REPORT.md").write_text(report,encoding="utf8")
(BASE/"README.md").write_text("# TürkTokenizer P81\n\nTam Rust çalışma zamanı hazır. Python olmadan çalışır; P21/P78 davranışını korur.\n\n- [Sonuçlar ve ölçüm sınırları](REPORT.md)\n- [Bağımsız paketin kullanımı](release/TurkTokenizer-P81/README.md)\n- [Rust kütüphane örneği](examples/roundtrip.rs)\n- [Ham özet](summary.json)\n\nYeni çalışma V diskinde tutuldu. Eski kararlı Python girişinin yerini otomatik değiştirmez; paketteki exe veya Rust kütüphanesi kullanılır.\n",encoding="utf8")
print(json.dumps(dict(ratios=summary["ratios"],benchmark=profiles,regression=summary["regression"],packaged_encode=summary["packaged_encode"]),ensure_ascii=False,indent=2))
