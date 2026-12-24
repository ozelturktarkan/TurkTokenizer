import sys,statistics,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p82_common import *
def stat(xs):return dict(median=statistics.median(xs),minimum=min(xs),maximum=max(xs),samples=xs)
def arm(label):
 rows=[read(p) for p in sorted((BASE/"results").glob(f"benchmark-{label}-[0-9]*.json"))]
 assert len(rows)==3 and all(r["status"]=="PASS" for r in rows)
 return dict(first_14_s=stat([r["phases"][0]["total_seconds"] for r in rows]),warm_28_s=stat([sum(p["total_seconds"] for p in r["phases"][1:]) for r in rows]),load_s=stat([r["loaded"]["load_seconds"] for r in rows]),rss_first_mib=stat([r["phases"][0]["info"]["memory"]["working_set_bytes"]/2**20 for r in rows]),rss_warm_mib=stat([r["phases"][-1]["info"]["memory"]["working_set_bytes"]/2**20 for r in rows]),private_first_mib=stat([r["phases"][0]["info"]["memory"]["private_bytes"]/2**20 for r in rows]),peak_mib=stat([r["phases"][-1]["info"]["memory"]["peak_working_set_bytes"]/2**20 for r in rows]),process_counts=[len(r["inventory"]["processes"]) for r in rows],python_dll_counts=[r["inventory"]["python_dlls"] for r in rows],cache_after_first=rows[0]["phases"][0]["info"]["cache"])
old=arm("p81");new=arm("v1")
reg=read(BASE/"results/regression-v1-all-summary.json")
long=read(BASE/"results/encode-v1-all-summary.json")
for r in [reg,long,read(BASE/"results/package-check.json"),read(BASE/"results/library-v1.json"),read(BASE/"results/documentation-check.json")]:assert r["status"]=="PASS"
assert all(new[k]["median"]<old[k]["median"] for k in ["rss_first_mib","first_14_s","warm_28_s"])
prior=read(P81/"summary.json")
same=[];changed=[];added=[]
for p in sorted((BASE/"src").glob("*.rs")):
 previous=P81/"src"/p.name
 if not previous.exists():added.append(p.name)
 elif sha(p)==sha(previous):same.append(p.name)
 else:changed.append(p.name)
assert set(changed)=={"lexicon.rs","lib.rs","main.rs","runtime.rs","tables.rs"},changed
assert not any("mod metrics;" in (BASE/"src"/n).read_text() for n in ["main.rs","lib.rs"])
write(BASE/"results/source-audit.json",dict(status="PASS",P81_unchanged=same,P81_modified=changed,P82_added=added,metrics_module_linked=False,notes="metrics.rs is preserved development instrumentation but absent from the final module graph. Search, rules, ranker, gate, codec and model data remain identical to P81.",weights_sha256=sha(DATA/"weights-f32.bin")))
summary=dict(stage="P82",status="PASS",accepted=True,created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),benchmark=dict(P81=old,P82=new),ratios=dict(first_speedup=old["first_14_s"]["median"]/new["first_14_s"]["median"],warm_speedup=old["warm_28_s"]["median"]/new["warm_28_s"]["median"],rss_reduction_percent=100*(1-new["rss_first_mib"]["median"]/old["rss_first_mib"]["median"])),
 full_regression=dict(documents=reg["documents"],occurrences=reg["occurrences"],full_result_candidate_score_decision_ids_utf8_equal=True,peak_mib=reg["samples"][-1]["info"]["memory"]["peak_working_set_bytes"]/2**20),
 full_encode=dict(documents=long["documents"],final_rss_mib=long["final"]["memory"]["working_set_bytes"]/2**20,peak_mib=long["final"]["memory"]["peak_working_set_bytes"]/2**20),
 historical_P81_full_encode=prior["packaged_encode"],historical_P81_regression=prior["regression"],shared_data_path=str(DATA),data_copied=False,python_in_runtime=False,f32_packing=False,closed_test_used=False,new_independent_accuracy_claim=False,public_python_loader_changed=False,binary_sha256=sha(BASE/"bin/turktokenizer-v1.exe"),P81_reference_receipt_sha256=sha(P81/"release-receipt.json"))
write(BASE/"summary.json",summary)
def t(x):return f"{x:.2f}".replace(".",",")
def med(a,k):return t(a[k]["median"])
report=f"""# P82 — daha hızlı, daha az bellek kullanan Rust çalışma zamanı

## Sonuç

P82 kabul edildi: aynı oturumda tekrar ölçülen P81'e göre ilk kodlama **{t(summary['ratios']['first_speedup'])} kat**, sıcak kodlama **{t(summary['ratios']['warm_speedup'])} kat** hızlı; ilk 14 metinden sonraki tüm uygulama RSS'si **%{t(summary['ratios']['rss_reduction_percent'])} daha düşük**. Bütün davranış kontrolleri geçti.

## Aynı oturumda P81 / P82

| Ölçüm — üç yeni sürecin ortancası | P81, 8 MiB aday önbelleği | P82, 4 MiB aday önbelleği |
|---|---:|---:|
| İlk 14 metni kodlama | {med(old,'first_14_s')} sn | {med(new,'first_14_s')} sn |
| Aynı metinlerin iki sıcak turu, toplam 28 kodlama | {med(old,'warm_28_s')} sn | {med(new,'warm_28_s')} sn |
| İlk 14 sonrası tüm uygulama RSS | {med(old,'rss_first_mib')} MiB | {med(new,'rss_first_mib')} MiB |
| Sıcak turlar sonrası RSS | {med(old,'rss_warm_mib')} MiB | {med(new,'rss_warm_mib')} MiB |
| Açılış | {med(old,'load_s')} sn | {med(new,'load_s')} sn |

Koşu sırası P81, P82, P82, P81, P81, P82. Aynı donmuş 14 metin, aynı model dosyaları ve ID kontrolleri kullanıldı. Her uygulama tek Rust süreci; Python DLL'si/alt süreci yok. Dış fixture doğrulama aracı uygulama dışında kalır ve model hesabı yapmaz.

Kodlama isteği/yanıt aktarımı süreye dahil, decode ve sonuç kontrolleri hariç. Açılış ayrı ölçüldü; 16 model dosyasının SHA-256 kontrolünü içerir. İşletim sistemi dosya önbelleği temizlenmedi, çalışma kümesi yapay olarak küçültülmedi. RSS fiziksel çalışma kümesi anlık görüntüsüdür; tepe değerleri ve min/max örnekler summary.json içinde. Bunlar yerel geliştirme/regresyon ölçümleridir.

## İki değişiklik

1. **Küçük okumaları önbelleğe alma.** Her model tablosu/lexeme dosyası en fazla sekiz adet 4 KiB sayfa tutar. Konum değişimi mantıksal imleci günceller; sayfa bellekteyse tekrar işletim sistemi okuması yapılmaz. 13 dosya için sayfa verisi üst sınırı 416 KiB; yönetim bilgileri ayrıca yer kaplar. Dosyalar değişmez ve açılışta hash kontrolünden geçer.
2. **Kullanılmayan metin kapasitesini kaldırma.** Aday önbelleğinin JSON metinleri String yerine Box<str> ile tam uzunlukta tutulur. Geliştirme ölçümünde P81'in 3,20 MiB içerik için yaklaşık 6,46 MiB ayırdığı görüldü. Aynı 964 aday kümesi P82'de yaklaşık {t(new['cache_after_first']['payload_bytes']/2**20)} MiB ücretlendirilen alana sığıyor; 4 MiB sınır yeterli. Girdi sayısı sınırı 1.024 olarak kaldı.

Bu iki değişiklik f32 bitlerine, model aritmetiğine veya dil kurallarına dokunmaz. Yeni bir sıkıştırma formatı/harici bağımlılık yok. Profil sayaçları son uygulamanın modül ağacından çıkarıldı.

Geliştirme amaçlı eş profillerde 491.754 tablo araması 7,85 saniyeden 1,08 saniyeye indi. Bu süre tablo arama kodunu ve okumayı birlikte ölçer; yalnız fiziksel disk bekleme süresi veya ayrıntılı CPU örnekleme profili değildir. Geliştirme sonuçları resmi karşılaştırmanın yerine kullanılmadı.

## Uzun kullanım ve bellek sınırları

- Yeni P82 ile aynı süreçte 2.084 belgeyi yalnız encode/decode: son RSS **{t(summary['full_encode']['final_rss_mib'])} MiB**, tepe **{t(summary['full_encode']['peak_mib'])} MiB**.
- Bütün adayları/puanları/tam sonuçları döken P82 doğrulaması: tepe **{t(summary['full_regression']['peak_mib'])} MiB**.
- P81'in önceki makbuzlu aynı uzun kodlama deneyinde tepe **{t(prior['packaged_encode']['peak_rss_mib'])} MiB**, ayrıntılı doğrulamada **{t(prior['regression']['peak_rss_mib'])} MiB** idi. Bu iki P81 uzun deney bu oturumda yeniden çalıştırılmadı.

4 MiB toplam uygulama RAM kotası değildir. Ağırlıklar, sonuç nesneleri, geçici çalışma alanı, disk sayfaları ve bellek ayırıcının ek alanı ayrıca yer kaplar. Tam uygulama için <10 MiB veya tüm girdilerde sabit bir tepe değeri iddia edilmiyor. Aday önbelleğini çok küçültmek yeniden hesaplamayı artırabilir.

## Doğrulama

- **2.084/2.084 belge ve {reg['occurrences']} sözcük karşılaşması:** tam sonuç, bütün adaylar, bütün A3 puanları, kararlar, ID'ler ve UTF-8 geri dönüş P59/P56 referanslarıyla eşit. Kanonik özetler float bitlerini ve tuple/list ayrımını kapsar.
- Her belgede hızlı encode, tam analiz ID'leriyle eşleşti; ayrıca 2.084 belge yalnız encode/decode yolundan geçti.
- 12 küçük tam sonuç; 32 uç tam sonuç; 86 ham analiz; 86 aday kümesi; 288 arama bütçesi; 14 bayt geri dönüşü; 15 geçersiz ID; 14 JSON kontrolü.
- Yeni sayfa okuyucusu 12.000 okuma/sayfa sınırı/tampon değiştirme/EOF durumunda normal File ile eşit; başarısız negatif/taşan konum ve boş okuma kontrolleri geçti.
- Rust kütüphanesi ve örneği doğrudan çevrimdışı rustc ile derlendi, encode/decode/analyze eşitliği geçti. Kaynak Cargo manifesti dış crate gerektirmez.
- Teslim exe'si temiz PATH/geçersiz PYTHONHOME ortamında 12 tam sonuçla doğrulandı; yalnız bir Rust süreci ve sıfır Python DLL'si gözlendi.
- PowerShell kullanım örneklerinin sözdizimi ve Unicode/JSONL çağrıları doğrulandı.

Aday motoru, arama bütçeleri, ID'ler, sözlük/ek kuralları, sınırlar, BPE ve A2/A3 aritmetiği değişmedi. Kaynak farkları results/source-audit.json içinde. Kapalı TEST açılmadı, yeni eğitim yapılmadı; yeniden kullanılan veriler bağımsız morfolojik doğruluk kanıtı sayılmıyor. P80 sınıflandırma sonuçları tarihsel sonuç olarak kalıyor.

## Teslim ve disk alanı

V diskinde başlangıçta yaklaşık 87 MiB boş alan vardı. 94,35 MiB model dosyası kopyalanmadı; P82 mevcut **{DATA}** dosyalarını hash doğrulamasıyla salt okunur kullanır. Eski P81 veya başka kullanıcı dosyası silinmedi.

- [Paket kullanımı](release/TurkTokenizer-P82/README.md)
- [Rust kaynak API'si](src/runtime.rs), [Rust örneği](examples/roundtrip.rs), [P82 derleme betiği](build-p82.ps1)
- [Ölçüm özeti](summary.json), [donmuş protokol](protocol-v1.json), [nihai makbuz](release-receipt.json)

Eski Python load_selected girişini değiştirmedik; yeni sürüm exe veya turktokenizer_p82 Rust kütüphanesidir. Yeni kaynak/derleme/geçici/sonuç dosyaları V diskindedir; C diskinde yalnız yeni DEVAM-NOKTASI-P82.md devam notu tutulur. Kaynakta protocol-v1 kapsamındaki build.ps1 P81'den devralınan hazırlık kopyasıdır; paylaşılan veri yolunu doğru gösteren teslim betiği build-p82.ps1'dir.
"""
(BASE/"REPORT.md").write_text(report,encoding="utf8")
(BASE/"README.md").write_text("# TürkTokenizer P82\n\nP21/P78/P81 davranışını koruyan Rust çalışma zamanı.\n\n- [Ölçüm ve doğrulama](REPORT.md)\n- [Paketin kullanımı](release/TurkTokenizer-P82/README.md)\n- [Rust API örneği](examples/roundtrip.rs)\n\nModel dosyaları P81/data klasöründen salt okunur paylaşılır; V diskinde yeni model kopyası oluşturulmadı. Çalıştırırken paket belgesindeki --data yolunu kullanın.\n",encoding="utf8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
