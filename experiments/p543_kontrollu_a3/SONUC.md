# P543 · İki A3 kolunun iç değerlendirmesi

İç değerlendirmede 7.053 örnekte A kolu 6.790, B kolu 6.794 eşleşme verdi. B kolunda 5 kazanım, 1 kayıp ve +4 net değişim var.
Belge bazında 5 belgede net artış, 1 belgede net düşüş var. Üç rolde A ile eski P21 iç ağırlıkları arasında 0 seçim farkı ölçüldü.
A2 eğitilmedi. Üretim ayarları ve P21 sabit kaldı. Otomatik seçim yapılmadı.

## Tam yol eşleşmeleri

| Grup | Konum | A | B | B kazancı | B kaybı | A ortalama log kaybı | B ortalama log kaybı |
|---|---:|---:|---:|---:|---:|---:|---:|
| İç değerlendirme | 7.053 | %96,271 | %96,328 | 5 | 1 | 0,123226 | 0,123428 |
| İki işaret | 105 | %93,333 | %94,286 | 1 | 0 | 0,163746 | 0,149720 |
| -madan / -meden | 16 | %87,500 | %87,500 | 0 | 0 | 0,185835 | 0,191992 |
| -CA | 89 | %94,382 | %95,506 | 1 | 0 | 0,159775 | 0,142120 |
| İşaretsiz | 6.943 | %96,327 | %96,370 | 4 | 1 | 0,122263 | 0,122678 |
| Yeni yazım | 1.210 | %90,248 | %90,331 | 1 | 0 | 0,358511 | 0,358865 |
| Sözlükteki yeni kök | 99 | %80,808 | %81,818 | 1 | 0 | 0,893836 | 0,890937 |
| A2 öğrenme rolü | 6.754 | %96,343 | %96,328 | 3 | 4 | 0,121456 | 0,121797 |
| Eşik rolü | 7.120 | %96,671 | %96,587 | 1 | 7 | 0,110788 | 0,111337 |
| 83 eski kayıp | 83 | %100,000 | %100,000 | 0 | 0 | 0,085911 | 0,087215 |
| 17 eski kazanım | 17 | %0,000 | %5,882 | 1 | 0 | 1,508508 | 1,501212 |
| 100 kontrol içinde işaretli | 14 | %78,571 | %78,571 | 0 | 0 | 0,286530 | 0,277314 |
| 100 kontrol içinde işaretsiz | 86 | %83,721 | %84,884 | 1 | 0 | 0,334463 | 0,335780 |
| Ortak çok adaylı kontrol | 699 | %95,994 | %96,137 | 1 | 0 | 0,109001 | 0,109673 |

Kazanım, A kaynakla uyuşmazken B’nin kaynakla eşleşmesidir. Kayıp bunun tersidir. 83 ve 17 sayıları önceki seçici ile P541 kuralının ayrıştığı iki kontrol grubunu ifade eder. Bu gruplar mevcut rollerde yer alır. Toplama ikinci kez eklenmez. 209 tek aday ayrı tutuldu.

Adayı erişilebilir çoklu örneklerde A3 seçimi ölçüldü. Kapalı TEST açılmadı. Aday eksiği, kabul doğruluğu, BPE ve dil modeli başarımı hakkında bu sonuçlardan çıkarım yapılamaz. Karşılaştırma daha önce kullanılmış iç verilerle sınırlıdır.

## Model kayıtları

- A kolunda 0 ek sütun ve 166 yineleme var. Optimizasyon 152.7 saniye sürdü. Model kaydı (yerel kayıt)
- B kolunda 20672 ek sütun ve 149 yineleme var. Optimizasyon 137.7 saniye sürdü. Model kaydı (yerel kayıt)

Aynı kabul riski karşılaştırması için her seçiciye bağlı ayrı bir A2 gerekir. Eski kapı bu modellere aktarılmadı.

## Ayrıntılar

- kontrol_100.tsv (yerel kayıt)
- panel_908.tsv (yerel kayıt)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- a2_plani.json (yerel kayıt)
- [result.json](runs/20261223T023458394706Z/result.json)
- [receipt.json](runs/20261223T023458394706Z/receipt.json)
