# P337 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P336](../p336_ken_pattern_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 942 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 13 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 101 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 13 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 60 yazım, 263 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki geçerken taraması. |
| P259 (yerel kayıt) | 315. satırda 1.18.29/3 gişeden geçerken için kayıtlı iç değerlendirme kararı. |
| Yan kayıtlar (yerel kayıt) | İki geçer sıfatı, GEÇER, darağacından, iki Güllü ve kadının. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 19 sıfat köklü konum için adres karşılaştırması. |
| Sıradaki kayıtlar (yerel kayıt) | Üç açarken hedefi ve daha sonra ele alınacak üç uçarken adresi. |
| [Kartlar](desenler.json) | D530–D539 ve adresleri. |

## Yöntem

1. [P336 makbuzu](../p336_ken_pattern_archive/receipt.json), 19 adres (yerel kayıt) ve [P335’in temel veri özetleri](../p335_koyarken_archive/receipt.json) doğrulandı. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 942 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. 942 adresin tamamında ilk etiket korundu.

2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. 13 geçerken konumunda tam cümle ve seçilen yakın cümleler alındı. Araştırılan karşılaştırmalar geçer, geçerim, geçerler, önlerinden, önünden, yanından, yanlarından, gişeden, darağacından, aradan, Güllü, kırmızıda ve ilk, birinci ya da ikinci sözlerini izleyen devre biçimleri. Geçerim ve geçerler bulunmadı. Yalın geçer için her yanda en çok dört, diğer karşılaştırmalar ve açarken için üç komşu alındı.

3. P336’dan (yerel kayıt) sekiz önceki örneğin adresleri D536’ya bağlandı. Bunlar ana 13 adresin ve P337’deki 942 TRAIN konumunun dışında. P23 (yerel kayıt) içindeki 52 numaralı eski hata 3.50.81/3 GEÇER sözcüğüne ait. Kaynakta geç- fiili seçilmiş.

4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 60 yazım kontrol edildi. Dokuz yazımda P21 değişiklik dosyası kullanıldı. Geçerken 2171, açarken 975 ve uçarken 3733. satırda. İlk kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 263 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) geçer için 8488. satırdaki ad ve 8489. satırdaki sıfat ile 8505. satırdaki geçmek karşılaştırıldı. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ile AorPart olaylarını ayırıyor. P12 eşlemesinde (yerel kayıt) geç, geçer, aç ve açar için ek şablon bulunmadı. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor.

8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtlarında geçerken için sırasıyla 1, 1, 0, 2 ve 1 eşleşme var. UD sayıları işaretli yüzey satırlarına ait. BOUN’da sağında boşluk olan tek örnek var. Başlığın sonundaki GEÇERKEN, SpaceAfter=No işaretli. Bileşenler ikinci bir eşleşme sayılmadı. Açarken ve uçarken önekleri de hizalama dosyasında ayrı saklandı. Yeni skor üretilmedi. Kapalı TEST açılmadı.

9. Arşivdeki 954 adres, 942 TRAIN konumu, önceki sekiz örnek, bir CALIB ve üç UD yüzey kaydından oluşuyor. İç değerlendirme kaydı zaten ana grupta. Öbek aralıkları Unicode karakterlerine göre sıfır tabanlı ve bitiş hariç. HTML vurguları UTF-16 birimleriyle denetlendi. P250–P255 ve P259 makbuz zinciri korundu.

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
