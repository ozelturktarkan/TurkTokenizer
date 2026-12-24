# P604 · Üç Rust kolu

[BASLAT.cmd](BASLAT.cmd) ile proje kökünden bağımsız olarak başlatılabilir. P145 Python 3.11 ortamı, rustc ve P603’te kayıtlı V sürücüsü gerekir. Ağ erişimi, model eğitimi, yeniden kalibrasyon, kapalı TEST veya yayın adımı yoktur.

## Çalışma sınırı

- `hazirla.py` P603 kaynak özetlerini ve P21 kilidini doğrular. P119 kaynaklarını yalnız koşunun `build` dizinine kopyalar. Sıralayıcıya B kolunun ek sütunları ve P185 için yeniden puanlama desteği eklenir. Özgün dosyalara yazılmaz.
- P561’in kayıtlı float32 ağırlıklarının baytları korunur. P562’nin sıklıkları iki kol için ortak, katsayılar ve kabul eşikleri her kola özeldir. P185, P21 sıklıklarını ve P180, P181, P184 ve P185 kararlarını kullanır.
- Rust işlemi satır başına yalnız bir JSON metin değeri alır. Ham metni böler, adayları üretir, üç A3 önerisini ve üç A2 kararını hesaplar, kimlikleri çıkarır ve her kolu geri çözer. Python modeli çağırmaz.
- Python tarafı verileri hazırlar, derlemeyi ve koşuyu yönetir. 51 partinin Rust izleri kapandıktan sonra her kolu kendi P563 kaydıyla eşler. Yarıda kesilirse aynı başlatıcı doğrulanmış partilerden devam eder.

## Karşılaştırma

| P563 referansı | DEV kimlikleri | P225 kimlikleri | Toplam |
|---|---:|---:|---:|
| P185 | 82.746 | 16.925 | 99.671 |
| P561-A ve P562-A | 86.505 | 17.585 | 104.090 |
| P561-B ve P562-B | 86.539 | 17.583 | 104.122 |

2.497 cümlede tüm birimler, sıralı kimlikler ve 28.450 kaynak konumu karşılaştırılır. Konum bazında kazanç ve kayıp ayrıca sayılır. P563 ham A3 puan vektörlerini saklamadı. P604 seçilen anahtar, fiziksel kimlikler, kanonik aday kümesi, fiziksel sıra özeti, sınırlar, kabul yolu, gerekçe, A2 puanı ve son token dizisini denetler. Sayısal fark için 1e−12 ayrı bir rapor eşiğidir. Tam eşleşme sıfır fark gerektirir.

`status.json` ilerlemeyi, `SONUC.md` özeti gösterir. `runs/<koşu>/` altında `run.log`, `build/rustc.log`, `rust.log`, `motor.json`, `iz_makbuzu.json`, `sonuclar.json`, `farklar.tsv.gz` ve `receipt.json` bulunur. Tamamlanan koşuda fark bulunabilir. `exact`, `structural_match` ve `scores_close` ayrı kaydedilir.

DEV ve P225 geliştirme verileridir. P571 birleştirmesi, P601’in sıralı kararları ve bağımsız Rust kurulumu bu aşamanın dışında kalır. v0.2.0-rc.2 yayını bekliyor.
