# P541 · 146 kararda baş, yüklem ve kaynak incelemesi

Ortak koşulda **6.982 / 7.632 eşleşme** ve 650 uyuşmazlık var. 6.981 eşleşmenin 6.981 tanesi korundu. 1 kazanım, 0 kayıp ve 0 farklı uyuşmazlığa geçiş var. Odak dışı değişim sayısı 0.

Genel kapanış tamamlandı. Sonraki karşılaştırma için öneri **ek41**. Bu kayıt üretime aktarılmadı. A1, A2 veya A3 eğitimi yapılmadı.

[Genel kapanış](KAPANIS.md) · 146 karar (yerel kayıt) · Kayıplar (yerel kayıt) · Kazanımlar (yerel kayıt) · 100 işaret (yerel kayıt) · Kontrol (yerel kayıt)

## P539’a göre tek öneriler

| Koşul | Korunan | Kayıp | Kazanım | Farklı yanlış | Net | Toplam | Uyum | K16.2 / 1.040 | Odak dışı değişim |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ek39 | 6.981 | 0 | 0 | 0 | +0 | 6.981 | %91,47 | 661 | 0 |
| ek40 | 6.941 | 40 | 5 | 1 | -35 | 6.946 | %91,01 | 626 | 0 |
| dar41 | 6.981 | 0 | 1 | 0 | +1 | 6.982 | %91,48 | 662 | 0 |
| ek41 | 6.981 | 0 | 1 | 0 | +1 | 6.982 | %91,48 | 662 | 0 |
| genis41 | 6.977 | 4 | 1 | 0 | -3 | 6.978 | %91,43 | 658 | 0 |

P539 ortak yolunu ek39, P540 ortak yolunu ek40 gösterir. P541’de dar41, ek41 ve genis41 aynı değişiklikleri farklı kanıt düzeyleriyle sınar. Kapanış önerisi yalnız önceden belirlenen ek41 koşulunu ek39 ile karşılaştırır. Ek eşleşme, sıfır kayıp, sıfır farklı yanlış, sıfır yeni seçici zararı, odak dışı değişiklik olmaması ve eski kontrol sayaçlarının korunması birlikte aranır.

## Dört grubun eşleşmeleri

| Grup | Adres | ek39 | ek40 | dar41 | ek41 | genis41 |
|---|---:|---:|---:|---:|---:|---:|
| ortak kayıp | 40 | 40 | 0 | 40 | 40 | 36 |
| ortak kazanım | 5 | 0 | 5 | 1 | 1 | 1 |
| farklı yanlış | 1 | 0 | 0 | 0 | 0 | 0 |
| güçlü niteleme incelemesi | 100 | 0 | 0 | 0 | 0 | 0 |
| odak | 146 | 40 | 5 | 41 | 41 | 37 |
| karşılaştırma | 894 | 621 | 621 | 621 | 621 | 621 |
| puanlı gelecek | 1.040 | 661 | 626 | 662 | 662 | 658 |
| odak dışı koruma | 6.941 | 6.941 | 6.941 | 6.941 | 6.941 | 6.941 |
| Pencere başına eşit ağırlık | 144 | 39 | 5 | 40 | 40 | 36 |

P540’ın 40 kaybından 40 tanesinde P539 eşleşmesi korundu. Beş P540 kazanımının 1 tanesi kaldı. Aynı pencere iki kez geçtiğinde son satır her kayda yarım ağırlık verir. Pencereler aynı cümlenin veya belgenin tekrarı olarak kabul edilmedi.

## Komşu kanıtları

İşaretler örtüşebilir. Çokluk ve geniş zaman çakışması, aynı komşunun iki olası çözümlemesidir.

| Grup | Ad ve fiil veya niteleyici ve fiil | Çokluk ve geniş zaman | Zamir veya soru | İlişki adı | Açık baş | Dolaylı soru |
|---|---:|---:|---:|---:|---:|---:|
| ortak kayıp | 21 | 7 | 3 | 11 | 18 | 0 |
| ortak kazanım | 3 | 2 | 0 | 1 | 2 | 1 |
| farklı yanlış | 1 | 0 | 0 | 0 | 1 | 0 |
| güçlü niteleme incelemesi | 42 | 10 | 2 | 3 | 58 | 0 |

## Tür ve kök sınırı

İlk üç grupta P539 ile P540 yolları, son grupta P539 ile kaynak yolu karşılaştırılır.

| Grup | Kök veya başlangıç türü | Aynı ek adları, farklı tür | Ek dizisi |
|---|---:|---:|---:|
| ortak kayıp | 0 | 27 | 13 |
| ortak kazanım | 0 | 3 | 2 |
| farklı yanlış | 0 | 1 | 0 |
| güçlü niteleme incelemesi | 2 | 41 | 57 |

100 inceleme kaydının 1 tanesinde her iki yol nitelemeyle sonuçlanırken kök veya başlangıç türü ayrışıyor. “Güçlendirecek” için ad kökünden fiile geçiş bu grupta. Kaynak rolü dağılımı adlaşma 41 · niteleme 1 · sözlük 1 · yüklem 57. Kaynak şüphesi doğrulanmış etiket hatası sayılmadı.

## Aynı P540 işaretleriyle erteleme maliyeti

Her seçenek için aynı P539 yollarında kaydedilen P540 işaretleri kullanılır. Gerçek BPE kodlaması ve kabul kapısı çalıştırılmadı. Bir uyuşmazlığı ertelemek eşleşme sayılmaz.

| Koşul | Erteleme | Ertelenen eşleşme | Ertelenen uyuşmazlık | Bırakılan yeni kazanım | Kalan eşleşme | K16.2 uyum | Kapsam | Sabit 1.040 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ek39 | yok | 0 | 0 | 0 | 661 | %63,56 | %100,00 | %63,56 |
| ek39 | karşı kanıt | 40 | 6 | 0 | 621 | %62,47 | %95,58 | %59,71 |
| ek39 | çatışma dahil | 54 | 8 | 0 | 607 | %62,07 | %94,04 | %58,37 |
| ek39 | zayıf bağ dahil | 276 | 91 | 0 | 385 | %57,21 | %64,71 | %37,02 |
| ek41 | yok | 0 | 0 | 0 | 662 | %63,65 | %100,00 | %63,65 |
| ek41 | karşı kanıt | 41 | 5 | 1 | 621 | %62,47 | %95,58 | %59,71 |
| ek41 | çatışma dahil | 55 | 7 | 1 | 607 | %62,07 | %94,04 | %58,37 |
| ek41 | zayıf bağ dahil | 277 | 90 | 1 | 385 | %57,21 | %64,71 | %37,02 |

## Tam tarama ve yan etkiler

| Kapsam | Konum | P539 | P541 ortak | Tek uyuşmazlık | Değişim | Çelişki | Önerisiz |
|---|---:|---:|---:|---:|---:|---:|---:|
| tümü | 295.907 | 7.820 | 7.821 | 996 | 1 | 100 | 282.710 |
| ana | 11.613 | 6.981 | 6.982 | 650 | 1 | 11 | 0 |
| K02.2 | 7.409 | 4.368 | 4.368 | 103 | 0 | 0 | 0 |
| K04.2 | 1.639 | 1.176 | 1.176 | 163 | 0 | 11 | 0 |
| K16.2 | 1.195 | 661 | 662 | 378 | 1 | 0 | 0 |
| K15.3 | 1.370 | 776 | 776 | 6 | 0 | 0 | 0 |
| diğer | 284.294 | 839 | 839 | 346 | 0 | 89 | 282.710 |
| aday eksiği | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| çoklu kontrol | 152 | 0 | 0 | 0 | 0 | 0 | 0 |
| P539 odak | 59 | 57 | 57 | 2 | 0 | 0 | 0 |
| P539 kazanım | 15 | 15 | 15 | 0 | 0 | 0 | 0 |
| kaynak şüphesi | 152 | 0 | 0 | 152 | 0 | 0 | 0 |
| yeni kaynak yorumu | 4 | 3 | 3 | 1 | 0 | 0 | 0 |

Koşu `20261223T010302296418Z` içinde 75 yapay sınama geçti. Tarama 68.1 saniye, ölçüm 23.7 saniye sürdü.
Tekrarlı TRAIN ölçümüdür. Bağımsız doğruluk ve dil modeli başarımı ölçülmedi.

## Koşu dosyaları

- izler.jsonl.gz (yerel kayıt)
- girdiler.json (yerel kayıt)
- kosullar.tsv (yerel kayıt)
- dallar.tsv (yerel kayıt)
- ana_11613.tsv (yerel kayıt)
- odak_146.tsv (yerel kayıt)
- etkin_1043.tsv (yerel kayıt)
- koruma_6981.tsv (yerel kayıt)
- eski_kayip_40.tsv (yerel kayıt)
- eski_kazanim_5.tsv (yerel kayıt)
- eski_farkli_1.tsv (yerel kayıt)
- niteleme_100.tsv (yerel kayıt)
- karsilastirma_894.tsv (yerel kayıt)
- sabit_koruma_6941.tsv (yerel kayıt)
- aday_eksigi_3.tsv (yerel kayıt)
- coklu_152.tsv (yerel kayıt)
- gelecek_1040.tsv (yerel kayıt)
- dis_koruma_6320.tsv (yerel kayıt)
- karsilastirma_koruma_621.tsv (yerel kayıt)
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
- [result.json](runs/20261223T010302296418Z/result.json)
- tum_degisimler.tsv (yerel kayıt)
- acik_kalan.tsv (yerel kayıt)
- kazanimlar.tsv (yerel kayıt)
- farkli_yanlis.tsv (yerel kayıt)
- odak_disi_degisimler.tsv (yerel kayıt)
- aday_denetimi_1040.tsv (yerel kayıt)
- yol_146.tsv (yerel kayıt)
- tek_uyusmazliklar.tsv (yerel kayıt)
- tek_puan_disi.tsv (yerel kayıt)
- risk_ozeti.tsv (yerel kayıt)
- pencereler_144.tsv (yerel kayıt)
- kaynak_incelemesi.tsv (yerel kayıt)
- gecisler.tsv (yerel kayıt)
- dal_denetimi_62.tsv (yerel kayıt)
- isaret_denetimi_98.tsv (yerel kayıt)
- kapanis.json (yerel kayıt)
- [KAPANIS.md](KAPANIS.md)
- [receipt.json](runs/20261223T010302296418Z/receipt.json)
