# P329 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P328](../p328_dusunurken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 742 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 4 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 161 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 4 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 36 yazım, 166 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki yazarken ve çizerken taraması. |
| P259 (yerel kayıt) | 3349. satırdaki iç değerlendirme kararı. |
| Yan karşılaştırmalar (yerel kayıt) | Üç yazar, bir yazarım, bir satırları ve eski kitabı düzeltmesinin kaydı. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| [Kartlar](desenler.json) | D450–D459 ve adresleri. |

## Yöntem

1. [P328 makbuzu](../p328_dusunurken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 742 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. Hedefler dışında 13 adreste P8 alanı soru işareti, P15 etiketi boş. 3.23.16/7 kitabı için P8 ile P12 aynı, P15 etiketi P15_REPAIR_CORRECTED_CONTEXT. P8 denetiminde original_gold alanı kullanıldı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. P328’deki dört hedefle bağlamlarını içeren 27 adres karşılaştırıldı. Yazarken için bütün cümle ve iki komşu kayıt, çizerken için en fazla üçer yakın sözcük ayrıldı. Yazar, yazarım, yazarı, yazarlar, yazarın, beş yaz- çekimi ve dört sol komşu yazımı ayrıca tarandı. Karakter aralıkları sıfır tabanlı, bitiş hariç. HTML vurguları UTF-16 ile kontrol edildi.
3. P322 (yerel kayıt) ve P328 (yerel kayıt) ana incelemeleriyle 742 adres arasında ortak konum yok. P23 (yerel kayıt) ile ortak adres yok. P250–P255 ve P259 makbuzları önceki arşiv üzerinden doğrulandı. Yeni karar koşusu yapılmadı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 36 yazım kontrol edildi. Bu 36 yazımda P21 değişiklik kaydı yok. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 166 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) 4875 çizer, 4887 çizmek, 11835 kalem, 17952 olay, 20662 satır, 25860 yaz (zaman adı), 25862 yazar (sıfat), 25866 yazı, 25880 yazmak, 27225 yazar. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki gruba bakıyor. P12 eşlemesinde (yerel kayıt) çiz, çizer, yaz ve yazar için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor.
8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtlarında yazarken yazımı için sırasıyla 1, 1, 0, 1 ve 0 tam eşleşme var. UD satırlarında çok sözcüklü gösterim tek yazım sayıldı. İç kayıt zaten TRAIN hedeflerinden biri. Kapalı TEST açılmadı.

## Kayıtlı koşular

| Aşama | Rapor | Veri | Makbuz |
|---|---|---|
| P250 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |
| P252 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p252_agreement_gate/runs/20261215T041314634584Z/receipt.json) |
| P253 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p253_cok_context/runs/20261215T050239990404Z/receipt.json) |
| P254 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p254_cok_crossfit/runs/20261215T053740284876Z/receipt.json) |
| P255 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/receipt.json) |
| P259 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p259_unseen_forms/runs/20261215T091030921930Z/receipt.json) |

Bütün yorumlar ajan taslağıdır. Yeni model çalıştırılmadı. Kayıtlı sonuçların ve çıktıların SHA-256 özetleri makbuzda saklandı.
