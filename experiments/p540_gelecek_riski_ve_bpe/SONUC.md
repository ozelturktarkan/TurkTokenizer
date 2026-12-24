# P540 · Gelecek zamanı, sıfat-fiil ve erteleme maliyeti

Ortak koşulda **6.946 / 7.632 eşleşme** var. Uyum %91,01. 6.981 eski eşleşmenin 6.941 tanesi korundu. 5 kazanım, 40 kayıp, 1 farklı yanlışa geçiş ve 0 odak dışı değişim var. 1.040 odak konumunda 414 uyuşmazlık kaldı.

27.512 cümle ve 295.907 uygun TRAIN konumu yeniden karşılaştırıldı. Bu ölçüm kaynak uyumunu gösterir. Fiili A2 kabulü, A3 puanı veya BPE kullanım oranı ölçülmedi.

Kayıplar (yerel kayıt) · Kazanımlar (yerel kayıt) · Odak dışı (yerel kayıt) · 1.040 yol (yerel kayıt) · Erteleme (yerel kayıt) · Erteleme adresleri (yerel kayıt)

## Koruma ve yeni öneriler

| Koşul | Korunan | Kayıp | Kazanım | Farklı yanlış | Toplam | Odak dışı değişim | Eski sayaçlar aynı |
|---|---:|---:|---:|---:|---:|---:|---|
| P539 | 6.981 | 0 | 0 | 0 | 6.981 | 0 | Evet |
| Dar | 6.974 | 7 | 1 | 0 | 6.975 | 0 | Evet |
| Ortak | 6.941 | 40 | 5 | 1 | 6.946 | 0 | Evet |
| Geniş | 6.790 | 191 | 66 | 5 | 6.856 | 1 | Evet |

Kayıpsız ek eşleşme ölçütünü geçen yeni koşul yok. P539 karşılaştırma olarak korunuyor.
Bu ölçüt eski eşleşme kaybı, farklı yanlışa geçiş, puan dışı değişiklik, yeni seçici zararı veya kontrol sayacı değişimi olmadan kazanım ister. Otomatik aktarım yok.

## Dört grubun kaynak eşleşmeleri

| Grup | Konum | P539 | Dar | Ortak | Geniş |
|---|---:|---:|---:|---:|---:|
| Sıfat-fiil önerisi ve çekimli gelecek kaynağı | 241 | 0 | 0 | 1 | 38 |
| Sıfat-fiil önerisi ve adlaşmış kaynak | 110 | 0 | 0 | 3 | 27 |
| Diğer uyuşmazlık | 28 | 0 | 1 | 1 | 1 |
| Koruma | 661 | 661 | 654 | 621 | 470 |
| Odak | 1.040 | 661 | 655 | 626 | 536 |
| Sabit koruma | 6.320 | 6.320 | 6.320 | 6.320 | 6.320 |

Başlangıçta güçlü niteleme kanıtına rağmen farklı bir kaynak rolü bulunan 100 konum ayrı incelemeye (yerel kayıt) ayrıldı. Bunlar otomatik inceleme işaretleridir. Kaynaklar ve paydalar değişmedi.

## BPE’ye dönüş varsayımı

Her satır aynı koşulun ertelemesiz önerilerine göre değerlendirilir. Ertelenen uyuşmazlığa düzeltme puanı verilmez. Eski koruma sütunu P539’daki 6.981 eşleşmeden hem korunup hem ertelenmeyenleri sayar. Son sütundaki payda 7.632’de sabittir. Sıfır paydada çizgi kullanılır.

| Koşul | Erteleme | Ertelenen eşleşme | Ertelenen uyuşmazlık | Puan dışı erteleme | Eski koruma | Kalan eşleşme | Kalan uyuşmazlık | Uyum | Kapsam | Eşleşme / 7.632 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P539 | yok | 0 | 0 | 0 | 6.981 | 6.981 | 651 | %91,47 | %100,00 | %91,47 |
| P539 | karşı kanıt | 40 | 6 | 0 | 6.941 | 6.941 | 645 | %91,50 | %99,40 | %90,95 |
| P539 | çatışma | 54 | 8 | 0 | 6.927 | 6.927 | 643 | %91,51 | %99,19 | %90,76 |
| P539 | zayıf bağ | 276 | 91 | 1 | 6.705 | 6.705 | 560 | %92,29 | %95,19 | %87,85 |
| Dar | yok | 0 | 0 | 0 | 6.974 | 6.975 | 657 | %91,39 | %100,00 | %91,39 |
| Dar | karşı kanıt | 33 | 5 | 0 | 6.941 | 6.942 | 652 | %91,41 | %99,50 | %90,96 |
| Dar | çatışma | 47 | 7 | 0 | 6.927 | 6.928 | 650 | %91,42 | %99,29 | %90,78 |
| Dar | zayıf bağ | 269 | 90 | 1 | 6.705 | 6.706 | 567 | %92,20 | %95,30 | %87,87 |
| Ortak | yok | 0 | 0 | 0 | 6.941 | 6.946 | 686 | %91,01 | %100,00 | %91,01 |
| Ortak | karşı kanıt | 0 | 0 | 0 | 6.941 | 6.946 | 686 | %91,01 | %100,00 | %91,01 |
| Ortak | çatışma | 14 | 2 | 0 | 6.927 | 6.932 | 684 | %91,02 | %99,79 | %90,83 |
| Ortak | zayıf bağ | 236 | 85 | 1 | 6.705 | 6.710 | 601 | %91,78 | %95,79 | %87,92 |
| Geniş | yok | 0 | 0 | 0 | 6.790 | 6.856 | 776 | %89,83 | %100,00 | %89,83 |
| Geniş | karşı kanıt | 0 | 0 | 0 | 6.790 | 6.856 | 776 | %89,83 | %100,00 | %89,83 |
| Geniş | çatışma | 14 | 2 | 0 | 6.776 | 6.842 | 774 | %89,84 | %99,79 | %89,65 |
| Geniş | zayıf bağ | 85 | 24 | 0 | 6.705 | 6.771 | 752 | %90,00 | %98,57 | %88,72 |

### Ortak koşulda ertelemenin maliyeti

- **Karşı kanıt** ile odaktaki uyuşmazlıkların %0,00 kadarı erteleniyor. 0 eski eşleşme ve 0 yeni kazanım dışarıda kalıyor. Ertelenen puanlanabilir uyuşmazlık yok.
- **Çatışma** ile odaktaki uyuşmazlıkların %0,48 kadarı erteleniyor. 14 eski eşleşme ve 0 yeni kazanım dışarıda kalıyor. 7,00 eşleşme / uyuşmazlık.
- **Zayıf bağ** ile odaktaki uyuşmazlıkların %20,53 kadarı erteleniyor. 236 eski eşleşme ve 0 yeni kazanım dışarıda kalıyor. 2,78 eşleşme / uyuşmazlık.

| Ortak koşul | Erteleme | Kalan seçim | Eşleşme | Uyuşmazlık | Uyum | Kapsam |
|---|---|---:|---:|---:|---:|---:|
| odak | yok | 1.040 | 626 | 414 | %60,19 | %100,00 |
| odak | karşı kanıt | 1.040 | 626 | 414 | %60,19 | %100,00 |
| odak | çatışma | 1.024 | 612 | 412 | %59,77 | %98,46 |
| odak | zayıf bağ | 719 | 390 | 329 | %54,24 | %69,13 |
| çok aday | yok | 5.599 | 4.913 | 686 | %87,75 | %100,00 |
| çok aday | karşı kanıt | 5.599 | 4.913 | 686 | %87,75 | %100,00 |
| çok aday | çatışma | 5.583 | 4.899 | 684 | %87,75 | %99,71 |
| çok aday | zayıf bağ | 5.278 | 4.677 | 601 | %88,61 | %94,27 |
| tek aday | yok | 2.033 | 2.033 | 0 | %100,00 | %100,00 |
| tek aday | karşı kanıt | 2.033 | 2.033 | 0 | %100,00 | %100,00 |
| tek aday | çatışma | 2.033 | 2.033 | 0 | %100,00 | %100,00 |
| tek aday | zayıf bağ | 2.033 | 2.033 | 0 | %100,00 | %100,00 |

Üç politika iç içedir. Sayıları toplanmaz. Karşı kanıtta tek güçlü rakip, çatışmada ayrıca yarışan okumalar veya kişi uyuşmazlığı, zayıf bağda ayrıca düşük destekli yol ve sözlük belirsizliği izlenir. K16.2’de üç kaynak adayı eksiği puan dışıdır. 152 çoklu öneri ayrı tutulur.

## Ortak koşulda tam tarama

| Kapsam | Konum | P539 eşleşme | Eşleşme | Uyuşmazlık | Değişim | Çelişki | Sessiz |
|---|---:|---:|---:|---:|---:|---:|---:|
| tümü | 295.907 | 7.820 | 7.785 | 1032 | 46 | 100 | 282.710 |
| ana | 11.613 | 6.981 | 6.946 | 686 | 46 | 11 | 0 |
| K16.2 | 1.195 | 661 | 626 | 414 | 46 | 0 | 0 |
| K02.2 | 7.409 | 4.368 | 4.368 | 103 | 0 | 0 | 0 |
| K04.2 | 1.639 | 1.176 | 1.176 | 163 | 0 | 11 | 0 |
| K15.3 | 1.370 | 776 | 776 | 6 | 0 | 0 | 0 |
| diğer | 284.294 | 839 | 839 | 346 | 0 | 89 | 282.710 |
| önceki açık | 373 | 0 | 4 | 369 | 5 | 0 | 0 |
| ek açık | 6 | 0 | 1 | 5 | 1 | 0 | 0 |
| aday eksiği | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| çoklu kontrol | 152 | 0 | 0 | 0 | 0 | 0 | 0 |
| önceki odak | 59 | 57 | 57 | 2 | 0 | 0 | 0 |
| önceki kazanım | 15 | 15 | 15 | 0 | 0 | 0 | 0 |
| kaynak şüphesi | 152 | 0 | 0 | 152 | 0 | 0 | 0 |
| yeni kaynak yorumu | 4 | 3 | 3 | 1 | 0 | 0 | 0 |

Eski sayaçlar önceki kayıpları da içerir. Kontrol grupları kesişebilir.

| Koşul | Kişi kaybı / 1.834 | Zarf kaybı / 41 | Risk / 257 | Eşleşme / 17 |
|---|---:|---:|---:|---:|
| P539 | 0 | 10 | 2 | 16 |
| Dar | 0 | 10 | 2 | 16 |
| Ortak | 0 | 10 | 2 | 16 |
| Geniş | 0 | 10 | 2 | 16 |

Koşu `20261223T000234701658Z` içinde 82 yapay sınama geçti. Tarama 67.1 saniye, ölçüm 21.7 saniye sürdü.
Tekrarlı TRAIN verisidir. Bağımsız doğruluk iddiası yok. Eğitim, kalibrasyon, etiket değişikliği, üretime aktarım ve gerçek BPE kodlaması yapılmadı.

## Koşu dosyaları

- izler.jsonl.gz (yerel kayıt)
- girdiler.json (yerel kayıt)
- kosullar.tsv (yerel kayıt)
- dallar.tsv (yerel kayıt)
- ana_11613.tsv (yerel kayıt)
- odak_1040.tsv (yerel kayıt)
- etkin_1043.tsv (yerel kayıt)
- koruma_6981.tsv (yerel kayıt)
- cekimli_241.tsv (yerel kayıt)
- adlasmis_110.tsv (yerel kayıt)
- diger_28.tsv (yerel kayıt)
- etkin_koruma_661.tsv (yerel kayıt)
- sabit_koruma_6320.tsv (yerel kayıt)
- puan_disi_3.tsv (yerel kayıt)
- coklu_152.tsv (yerel kayıt)
- gelecek_373.tsv (yerel kayıt)
- ek_acik_6.tsv (yerel kayıt)
- onceki_odak_59.tsv (yerel kayıt)
- kazanim_15.tsv (yerel kayıt)
- kaynak_kuskusu_152.tsv (yerel kayıt)
- kaynak_yorumu_4.tsv (yerel kayıt)
- risk_17.tsv (yerel kayıt)
- diger_acik_272.tsv (yerel kayıt)
- celiski_100.tsv (yerel kayıt)
- degisimler.tsv (yerel kayıt)
- kayiplar.tsv (yerel kayıt)
- gerekceler.tsv (yerel kayıt)
- hedefler.tsv (yerel kayıt)
- kontroller.json (yerel kayıt)
- [result.json](runs/20261223T000234701658Z/result.json)
- tum_degisimler.tsv (yerel kayıt)
- acik_kalan.tsv (yerel kayıt)
- kazanimlar.tsv (yerel kayıt)
- farkli_yanlis.tsv (yerel kayıt)
- odak_disi_degisimler.tsv (yerel kayıt)
- aday_denetimi_1040.tsv (yerel kayıt)
- erteleme.tsv (yerel kayıt)
- erteleme_adresleri.tsv (yerel kayıt)
- tek_uyusmazliklar.tsv (yerel kayıt)
- tek_puan_disi.tsv (yerel kayıt)
- risk_ozeti.tsv (yerel kayıt)
- kaynak_incelemesi.tsv (yerel kayıt)
- [receipt.json](runs/20261223T000234701658Z/receipt.json)
