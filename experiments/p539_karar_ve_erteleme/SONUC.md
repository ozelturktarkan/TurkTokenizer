# P539 · Dört grupta karar ve erteleme maliyeti

**P539 ortak koşulunda 6.981 kaynak eşleşmesi** (net +15). Önceki 6.966 eşleşmenin 6.966 tanesi korundu, 0 tanesi kaybedildi. İki eski kaybın 1 tanesi geri alındı. Geniş koşulun 15 ek kazanımından 14 tanesi alındı.

Ertelemeden önce 7.632 puanlanabilir tek öneride uyum %91,27 düzeyinden %91,47 düzeyine geldi. 651 tek öneri kaynakla uyuşmadı. Birden çok adayın bulunduğu 5.599 puanlanan seçimde uyum %88,37.

Kayıplar (yerel kayıt) · Kazanımlar (yerel kayıt) · 59 karar (yerel kayıt) · Tek öneri uyuşmazlıkları (yerel kayıt) · Erteleme (yerel kayıt)

## 59 konumdaki kaynak eşleşmeleri

Gruplar P538 öncesi ve sonrası kaynak uyumundan gelir. Karar algoritması grup etiketini görmez.

| Grup | Konum | P538 ortak | P538 geniş | Dar | Ortak | Geniş | İhtiyat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ortak kazanım | 31 | 31 | 31 | 31 | 31 | 31 | 31 |
| ortak kayıp | 2 | 0 | 0 | 0 | 1 | 1 | 2 |
| geniş ek kazanım | 15 | 0 | 15 | 4 | 14 | 15 | 14 |
| geniş ek kayıp | 11 | 11 | 0 | 11 | 11 | 9 | 11 |

## Ana dallarda koruma

Her koşul P538 ortak seçimiyle karşılaştırılır. İhtiyat sütunu çift gelecek okumasında eski yola dönmeyi ayrıca sınar. Kaynakla uyuşma, dilbilimsel doğruluğu tek başına kesinleştirmez.

| Koşul | Korunan | Kayıp | Kazanım | Net | Toplam | 31 koruma | 2 geri alım | 15 ek | 11 koruma | 59 dışı değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P538 ortak | 6.966 | 0 | 0 | 0 | 6.966 | 31 | 0 | 0 | 11 | 0 |
| P538 geniş | 6.955 | 11 | 15 | 4 | 6.970 | 31 | 0 | 15 | 0 | 0 |
| P537 ortak | 6.935 | 31 | 2 | -29 | 6.937 | 0 | 2 | 0 | 11 | 0 |
| Kök ve türetim | 6.966 | 0 | 3 | 3 | 6.969 | 31 | 1 | 2 | 11 | 0 |
| Nesne | 6.966 | 0 | 1 | 1 | 6.967 | 31 | 0 | 1 | 11 | 0 |
| Tür | 6.966 | 0 | 8 | 8 | 6.974 | 31 | 0 | 8 | 11 | 0 |
| Baş | 6.966 | 0 | 3 | 3 | 6.969 | 31 | 0 | 3 | 11 | 0 |
| P539 dar | 6.966 | 0 | 4 | 4 | 6.970 | 31 | 0 | 4 | 11 | 0 |
| P539 ortak | 6.966 | 0 | 15 | 15 | 6.981 | 31 | 1 | 14 | 11 | 0 |
| P539 geniş | 6.964 | 2 | 16 | 14 | 6.980 | 31 | 1 | 15 | 9 | 0 |
| İhtiyat | 6.966 | 0 | 16 | 16 | 6.982 | 31 | 2 | 14 | 11 | 0 |

## BPE’ye bırakma önerisinin maliyeti

Tablo, tek öneri kararları arasındaki ayrılıkları önceden kaydedip yalnız ölçümde erteleme varsayar. İlk iki satırda erteleme yoktur. Son iki satır aynı P539 seçimini kullanır. Uyum kalan puanlanabilir seçimlerdeki eşleşme oranıdır. Kapsam kalan puanlanabilir seçimlerin 7.632’ye oranıdır. Son sütun başlangıçtaki sabit 7.632 konumdan kaçının eşleşerek kaldığını gösterir.

| Senaryo | Kalan eşleşme | Kalan uyuşmazlık | Ertelenen eşleşme | Ertelenen uyuşmazlık | Ertelenen puan dışı | Uyum | Kapsam | Eşleşme / 7.632 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P538 ortak | 6.966 | 666 | 0 | 0 | 0 | %91,27 | %100,00 | %91,27 |
| P539 ortak | 6.981 | 651 | 0 | 0 | 0 | %91,47 | %100,00 | %91,47 |
| Yeni karar ayrılığı | 6.968 | 649 | 13 | 2 | 0 | %91,48 | %99,80 | %91,30 |
| Tüm karar ayrılıkları | 5.388 | 590 | 1.593 | 61 | 6 | %90,13 | %78,33 | %70,60 |

Birden fazla aday arasından tek seçim yapılan konumlar ayrıca karşılaştırıldı.

| Senaryo | Puanlanabilir | Kalan seçim | Eşleşme | Uyuşmazlık | Uyum | Kapsam |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P538 ortak | 5.599 | 5.599 | 4.933 | 666 | %88,11 | %100,00 |
| P539 ortak | 5.599 | 5.599 | 4.948 | 651 | %88,37 | %100,00 |
| Yeni karar ayrılığı | 5.599 | 5.584 | 4.935 | 649 | %88,38 | %99,73 |
| Tüm karar ayrılıkları | 5.599 | 3.945 | 3.355 | 590 | %85,04 | %70,46 |

11.613 ana konumda 3.933 çoklu öneri, 11 çelişki, 34 kaynak adayı eksiği bulunan tek öneri ve 3 diğer puan dışı tek öneri var. Bu gruplar tek öneri uyumunun paydasına girmez. Erteleme kaynak uyuşmazlığını düzeltmiş sayılmaz.

Yeni karar ayrılığı, P539 ortak yoluyla dar, geniş veya ihtiyat seçimlerinin ayrılmasıdır. Tüm karar ayrılıkları önceki sürümlerin farklı tek önerilerini de kapsar. Bu karşılaştırmada BPE kodlanmadı ve üretimdeki kabul kararı değişmedi. BPE yazımı taşır. Kök ve ek doğrulaması sağlamaz.

## Tam tarama ve eski kontroller

27.512 cümle, 364.498 birim, 295.907 uygun TRAIN konumu. Kural 5.828 etkin konumu karşılaştırır. 59 kararda iki farklı eski yol bulunur. Erteleme incelemesi dört ana dala aittir.

| Kapsam | Konum | P538 eşleşme | P539 eşleşme | Tek uyuşmazlık | Değişim | Kayıp | Çelişki | Sessiz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tümü | 295.907 | 7.805 | 7.820 | 997 | 15 | 0 | 100 | 282.710 |
| ana | 11.613 | 6.966 | 6.981 | 651 | 15 | 0 | 11 | 0 |
| K02.2 | 7.409 | 4.357 | 4.368 | 103 | 11 | 0 | 0 | 0 |
| K04.2 | 1.639 | 1.172 | 1.176 | 163 | 4 | 0 | 11 | 0 |
| K16.2 | 1.195 | 661 | 661 | 379 | 0 | 0 | 0 | 0 |
| K15.3 | 1.370 | 776 | 776 | 6 | 0 | 0 | 0 | 0 |
| diğer | 284.294 | 839 | 839 | 346 | 0 | 0 | 89 | 282.710 |
| etkin | 5.828 | 5.529 | 5.544 | 266 | 15 | 0 | 0 | 0 |
| etkin koruma | 5.529 | 5.529 | 5.529 | 0 | 0 | 0 | 0 | 0 |
| sabit koruma | 1.437 | 1.437 | 1.437 | 0 | 0 | 0 | 0 | 0 |
| aday eksiği | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| diğer açık | 385 | 0 | 0 | 385 | 0 | 0 | 0 | 0 |
| önceki açık | 373 | 0 | 0 | 373 | 0 | 0 | 0 | 0 |
| risk | 17 | 16 | 16 | 1 | 0 | 0 | 0 | 0 |
| eski kontrol | 6 | 4 | 4 | 2 | 0 | 0 | 0 | 0 |
| önceki kazanım | 19 | 19 | 19 | 0 | 0 | 0 | 0 | 0 |
| bağlam kontrolü | 9 | 6 | 8 | 1 | 2 | 0 | 0 | 0 |
| kaynak şüphesi | 152 | 0 | 0 | 152 | 0 | 0 | 0 | 0 |
| yeni kaynak yorumu | 4 | 3 | 3 | 1 | 0 | 0 | 0 | 0 |

Kontrol grupları kesişebilir. Önceki 152 ve yeni dört kaynak şüphesi ajan yorumudur. Kaynak etiketleri ve sayım yöntemi sabit tutuldu. Aşağıdaki sayaçlar eski kayıpları da içerir.

| Koşul | Kişi kaybı / 1.834 | Zarf kaybı / 41 | Risk / 257 | 17 içinde eşleşen |
| --- | ---: | ---: | ---: | ---: |
| P538 ortak | 0 | 10 | 2 | 16 |
| P538 geniş | 0 | 10 | 2 | 16 |
| P537 ortak | 0 | 10 | 2 | 16 |
| Kök ve türetim | 0 | 10 | 2 | 16 |
| Nesne | 0 | 10 | 2 | 16 |
| Tür | 0 | 10 | 2 | 16 |
| Baş | 0 | 10 | 2 | 16 |
| P539 dar | 0 | 10 | 2 | 16 |
| P539 ortak | 0 | 10 | 2 | 16 |
| P539 geniş | 0 | 10 | 2 | 16 |
| İhtiyat | 0 | 10 | 2 | 16 |

Koşu `20261222T232341950178Z` içinde 90 yapay sınama tamamlandı. Tarama 65.4 saniye, ölçüm 31.0 saniye sürdü.

Bu sonuç tekrarlı TRAIN denetimidir. Bağımsız genelleme ölçülmedi. Eğitim, kalibrasyon, etiket değişikliği ve otomatik aktarım yapılmadı.

## Koşu dosyaları

- izler.jsonl.gz (yerel kayıt)
- girdiler.json (yerel kayıt)
- kosullar.tsv (yerel kayıt)
- dallar.tsv (yerel kayıt)
- ana_11613.tsv (yerel kayıt)
- etkin_5828.tsv (yerel kayıt)
- odak_59.tsv (yerel kayıt)
- koruma_6966.tsv (yerel kayıt)
- ortak_kazanim_31.tsv (yerel kayıt)
- ortak_kayip_2.tsv (yerel kayıt)
- genis_ek_kazanim_15.tsv (yerel kayıt)
- genis_ek_kayip_11.tsv (yerel kayıt)
- eski_odak_310.tsv (yerel kayıt)
- genis_farki_26.tsv (yerel kayıt)
- eski_kazanim_19.tsv (yerel kayıt)
- ek_kazanim_16.tsv (yerel kayıt)
- kaynak_kontrol_6.tsv (yerel kayıt)
- kaynak_kuskusu_152.tsv (yerel kayıt)
- baglam_kontrol_9.tsv (yerel kayıt)
- kaynak_yorumu_4.tsv (yerel kayıt)
- puan_disi_18.tsv (yerel kayıt)
- gelecek_373.tsv (yerel kayıt)
- baslik_cifti_2.tsv (yerel kayıt)
- risk_17.tsv (yerel kayıt)
- etkin_koruma_5529.tsv (yerel kayıt)
- sabit_koruma_1437.tsv (yerel kayıt)
- diger_acik_385.tsv (yerel kayıt)
- odak_disi_acik_264.tsv (yerel kayıt)
- celiski_100.tsv (yerel kayıt)
- degisimler.tsv (yerel kayıt)
- kayiplar.tsv (yerel kayıt)
- gerekceler.tsv (yerel kayıt)
- hedefler.tsv (yerel kayıt)
- kontroller.json (yerel kayıt)
- [result.json](runs/20261222T232341950178Z/result.json)
- tum_degisimler.tsv (yerel kayıt)
- acik_kalan.tsv (yerel kayıt)
- kazanimlar.tsv (yerel kayıt)
- farkli_yanlis.tsv (yerel kayıt)
- odak_acik.tsv (yerel kayıt)
- aday_denetimi_59.tsv (yerel kayıt)
- odak_disi_degisimler.tsv (yerel kayıt)
- yol_ozeti.tsv (yerel kayıt)
- erteleme.tsv (yerel kayıt)
- erteleme_adresleri.tsv (yerel kayıt)
- tek_uyusmazliklar.tsv (yerel kayıt)
- tek_puan_disi.tsv (yerel kayıt)
- [receipt.json](runs/20261222T232341950178Z/receipt.json)
