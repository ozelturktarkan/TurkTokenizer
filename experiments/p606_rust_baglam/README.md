# P606 · P601 bağlam adımları için Rust karşılaştırması

[BASLAT.cmd](BASLAT.cmd) Windows’ta yerel CPU ile çalışır. Projedeki P145 Python ortamını, rustc’yi ve P604’te doğrulanmış yerel Rust kaynakları ile veri dosyalarını kullanır. Eğitim, kalibrasyon, internet bağlantısı, kapalı TEST veya yayın adımı içermez.

## Akış

1. Başlatıcı P21 kilidini, P604 ve P605’in makbuzlarını, P601 model ve kural kimliklerini kontrol eder. P185, P561-A, P561-B ve bunlara bağlı A2 eşikleri sabittir.
2. [cevir.py](cevir.py) P601’in çağırdığı kural işlevlerini dosya olarak okur. Ürettiği Rust kaynağının [context_rules.rs](rust/context_rules.rs) ile eşitliğini doğrular. Kaynak satırları işlevlerin üstündedir. `k` kural dosyasını, `i` iz işlevlerini, `z` P601 sırasını gösterir. [values.rs](rust/values.rs) koleksiyon, karşılaştırma ve metin işlemlerini, [context.rs](rust/context.rs) fiziksel yol, sözcük ve kabul kararlarını uygular.
3. Geçici çalışma kopyası koşunun `build` dizininde derlenir. `--check` önceki Rust kontrollerini, adım sayısını, P591 tür ayrımını, P597 çoklu yol ve kilit koşullarını sınar. Hata olursa [durum kaydına](status.json) ve koşu dizinindeki `build/rustc.log` veya `rust.log` dosyasına bakılır.
4. Rust sürecine her satırda tek bir ham cümle iletilir. Seçimler ve token dizileri Rust içinde üretilir. P571 kabul rotası sabittir. P578’in aday havuzu, P595 ölçütlerinin P596 içindeki kullanımı, P597’nin kodlanabilir temsilci sırası ve son özel ad denetimi korunur. Her değişiklik aynı birimin mevcut adayına ve doğrulanmış fiziksel ID dizisine bağlıdır.
5. Python çıktıları 51 partide kapatır. Sonrasında P605 tabanını ve P601 kararlarını cümle, konum ve sıralı token kimlikleri üzerinden karşılaştırır. P601’in kaydettiği değişim adları, son kabul ve vetolar karşılaştırılır. P606 değişen ara anahtar ve dizileri de kaydeder. P601 arşivinde bulunmayan ara anahtarlar P606’nın kendi izinden denetlenir.
6. Yarım kalan koşuda başlatıcı aynı paketle yeniden açılırsa imzası doğrulanan partiler kullanılır. Tamamlanmış koşuda başlatıcı sonuç dizinini gösterir ve deneyi tekrarlamaz.

## Referans ölçüleri

| Ölçü | P601 |
|---|---:|
| DEV ve P225 cümlesi | 1.985 + 512 |
| Kaynak konumu | 23.478 + 4.972 |
| Ham metin aralığı | 65.129 |
| Sıralı token kimliği | 99.675 |
| Kanonik aday ve farklı fiziksel yol | 73.014 ve 75.176 |
| Doğru ve yanlış kabul | 22.259 ve 150 |
| Doğru tekil dizi | 21.680 / 21.781 |
| Geçerli çoklu yol | 581 / 586 |

P571’e göre 238 kazanımın 222’si yeni doğru dizi, 12’si sabit dizide değişen morfoloji, dördü çoklu yol kontrolüdür. 22.021 eski doğru, 21.458 eski doğru dizi, 27 engelleme ve 489 tarihsel eşleşme aynı adreslerde izlenir. 23.708 kabulün ikisi kaynak konumuyla birebir hizalanmaz. Bunlar ayrı denetlenir. Yanlış kabul grubunda 98 aday eksiği, 41 olası kaynak sorunu, altı açık bağlam ve beş çoklu yol vardır.

## Sonuçlar

[SONUC.md](SONUC.md) özet rapordur. [status.json](status.json) içindeki `run` dizininde `run.log`, `motor.json`, `iz_makbuzu.json`, `sonuclar.json`, `farklar.tsv.gz` ve `receipt.json` bulunur. Derleme veya işleme hatası çıkış kodu 1, tamamlanmış karşılaştırmadaki yapısal fark veya tolerans dışı puan çıkış kodu 2 üretir.

`exact` puanlar dahil tam eşitliği, `structural_match` kararları, yolları ve korumaları, `scores_close` ise 1e-12 mutlak toleransı gösterir. P605’teki küçük risk farkı tekrar görülürse rapora ayrıca girer. DEV ve P225 geliştirme ve regresyon panelleridir. Sürüm için bağımsız Rust paketi ve temiz kurulum denetimi ayrıca bekler.
