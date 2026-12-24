import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p82_common import *
s=read(BASE/"summary.json");assert s["accepted"]
o=s["benchmark"]["P81"];n=s["benchmark"]["P82"]
def t(v):return f"{v:.2f}".replace(".",",")
text=f"""# P82 — Rust çalışma zamanı optimizasyonu tamamlandı

Kullanıcı P81'in ardından devam etmeyi istedi. Aynı davranışı koruyarak bellek ve süre maliyetini azaltan P82 kabul edildi. P21/P78/P81 aday kuralları, arama bütçeleri, 345.127 ID, sözlük/ek temsili, sınırlar, BPE, A2/A3 modelleri ve f32 ağırlıkları değişmedi. Bit paketleme, kuantizasyon veya eğitim yok.

## Dosyalar ve giriş

Çalışma: V:\\TurkTokenizer\\Deneyler\\P82-20260916
Rapor: REPORT.md
Uygulama: release/TurkTokenizer-P82/bin/turktokenizer.exe
Kullanım: release/TurkTokenizer-P82/README.md
Rust API: src/lib.rs, src/runtime.rs; crate turktokenizer_p82
Kaynak derleme: build-p82.ps1; çevrimdışı rustc, dış crate yok.
Kimlik: P82-STANDALONE-RUST-v1

V diskinde başlangıçta yaklaşık 87 MiB boşluk vardı. Model kopyası oluşturulmadı. P82 --data ile **V:\\TurkTokenizer\\Deneyler\\P81-20260916\\data** dosyalarını salt okunur paylaşır; P81 klasörünü silme veya model dosyalarını değiştirme. Bu model bağımlılığı paket/protocol/receipt içinde kayıtlıdır. Python gerekmez; eski turktokenizer.load_selected hâlâ eski kararlı Python girişidir.

## İki değişiklik

- 13 model dosyasında dosya başına en fazla 8 x 4 KiB okuma sayfası. Toplam sayfa verisi üst sınırı 416 KiB; yönetim bilgileri ayrıca.
- Aday önbelleğindeki kullanılmayan String kapasitesi kaldırıldı; ham anahtar ve JSON metni Box<str> ile tutulur. Varsayılan 4 MiB, en fazla 1.024 girdi. Sıkıştırma/özel bit biçimi yok.
- Profilde 491.754 tablo araması 7,85 -> 1,08 sn. Bu tablo kodu+okuma ölçümüdür; sadece fiziksel disk beklemesi iddiası değil. Profil sayaçları final modül ağacından çıkarıldı; src/metrics.rs tarihçe olarak durur ve linklenmez.
- Search/rules/ranker/gate/codec aritmetiği P81 ile byte eşit. Kaynak farkları results/source-audit.json içinde.

## Yeni karşılaştırma

Aynı oturumda aynı 14 metin; her sürüm için üç süreç. Sıra P81, P82, P82, P81, P81, P82. P81 8 MiB, P82 4 MiB aday önbelleği.

| Ölçüm, ortanca | P81 | P82 |
|---|---:|---:|
| İlk 14 kodlama | {t(o['first_14_s']['median'])} sn | {t(n['first_14_s']['median'])} sn |
| 28 sıcak kodlama | {t(o['warm_28_s']['median'])} sn | {t(n['warm_28_s']['median'])} sn |
| İlk 14 sonrası tüm uygulama RSS | {t(o['rss_first_mib']['median'])} MiB | {t(n['rss_first_mib']['median'])} MiB |

P82 yalnız encode/decode 2.084 belge: son RSS {t(s['full_encode']['final_rss_mib'])} MiB, tepe {t(s['full_encode']['peak_mib'])} MiB.
Tam aday/puan dökümüyle ayrıntılı doğrulama: tepe {t(s['full_regression']['peak_mib'])} MiB.
P81'in önceki uzun kodlama/ayrıntılı doğrulama tepe değerleri 23,17 / 58,07 MiB tarihsel ölçümlerdi; bu oturumda yalnız 14 metinlik P81 karşılaştırması tekrarlandı.

Açılış ayrı, kodlama JSONL aktarımı dahil; decode/ID doğrulaması süre dışında. OS dosya önbelleği temizlenmedi, çalışma kümesi küçültülmedi. 4 MiB aday önbelleği tüm RAM sınırı değildir; <10 MiB veya her girdide sabit tepe iddiası yok.

## Doğrulama ve kapanış

2.084/2.084 belge, {s['full_regression']['occurrences']} sözcük karşılaşması: tam sonuç, adaylar, bütün puanlar, kararlar, ID'ler ve UTF-8 geri dönüş eşit. Float bitleri özetlere dahil. Her belgede hızlı encode tam analiz ID'leriyle eşit. Ayrı uzun encode/decode geçişi de 2.084/2.084 geçti.

12 küçük sonuç, 32 uç tam sonuç, 86 ham analiz, 86 aday kümesi, 288 arama bütçesi, 14 bayt geri dönüşü, 15 geçersiz ID, 14 JSON kontrolü; bozuk model reddi, Unicode CLI, temiz PATH/geçersiz PYTHONHOME, tek süreç/sıfır Python DLL'si geçti. Sayfa okuyucusunun 12.000 okuma/sınır/EOF testi geçti. Rust rlib ve örnek çevrimdışı rustc ile derlenip doğrulandı. Paket/PowerShell örnekleri test edildi.

56 kaynak/fixture/betikin protocol-v1.json özeti korundu. build.ps1 bu protokoldeki P81 hazırlık kopyasıdır; teslim için doğru paylaşılan veri yolunu gösteren build-p82.ps1 kullanılır. release-receipt.json P82 teslimini ve bu devam notunu kapsar. P56, C kaynakları ve P69–P81 makbuzlu dosyaları tekrar doğrulandı.

Kapalı TEST açılmadı; yeni bağımsız doğruluk veya yeni eğitim sonucu iddiası yok. Python yalnız eski eğitim/etiketleme/dışa aktarma ve karşılaştırma araçlarında kaldı; Rust uygulaması onları çağırmıyor.

Sonraki deneyde P82 makbuzlu dosyalarını değiştirme; yeni sürüm klasörü aç. Bütün yeni deney/derleme/geçici dosyaları V diskinde tut. Kullanıcı istemeden eski aday-kuralı geliştirme döngüsüne veya f32 bit paketlemeye dönme.
"""
(SOURCE/"DEVAM-NOKTASI-P82.md").write_text(text,encoding="utf8")
print("P82 CONTINUATION WRITTEN")
