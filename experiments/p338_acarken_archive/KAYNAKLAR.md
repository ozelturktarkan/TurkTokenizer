# P338 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P336](../p336_ken_pattern_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 557 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | Üç hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 73 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | Üç etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 38 yazım, 143 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki açarken taraması. |
| P259 (yerel kayıt) | İlgili birim bulunmadığı için sıfır kayıt. |
| Yan kayıtlar (yerel kayıt) | İki çıkını, bir paket ve üç kilidi için bağlamsal okuma. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 19 sıfat köklü konum için adres karşılaştırması. |
| Sıradaki kayıtlar (yerel kayıt) | Üç uçarken hedefi ve kayıtlı adayları. |
| [Kartlar](desenler.json) | D540–D549 ve adresleri. |

## Yöntem

1. [P337 makbuzu](../p337_gecerken_archive/receipt.json), altı adres (yerel kayıt) ve [P336 makbuzu](../p336_ken_pattern_archive/receipt.json) doğrulandı. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 557 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. 557 adresin tamamında ilk etiket korundu.

2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum Türkçe küçük harf ve NFC ile tarandı. Ana cümlelere ek olarak sırasıyla 3, 7 ve 3 komşu cümle alındı. Karşılaştırmalar açar, açarım, açarlar, çıkını, ceplerimi, boşaltırken, paket, kilidi, aradığını, aldıktan, kapatırken, duyulabiliyordu ve uçarken biçimlerini kapsıyor. Açar için her iki yanda en çok dört, diğer karşılaştırmalarda üç komşu kaydedildi. Açarım ve açarlar bulunmadı.

3. P336’dan (yerel kayıt) 28, 91, 102, 106, 116 ve 117 numaralı konumlar D546’ya bağlandı. 557 TRAIN adresiyle veya ana hedeflerle örtüşmüyorlar. P23 (yerel kayıt) ile ortak adres bulunmadı.

4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 38 yazım kontrol edildi. Beş yazımda P21 değişiklik dosyası kullanıldı. Açacak 960, açar 973, açarken 975, ceplerimi 1450, uçarken 3733. satırda. İlk kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 143 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) açar 158, açmak 186, uçar 24676, uçmak 24682 ve 24683. satırlarda. [P11](../early/P011/morphology_p11.py) Aor ile AorPart olaylarını ayırıyor. P12 eşlemesinde (yerel kayıt) aç, açar, uç ve uçar için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor. Boşluk dökümünde (yerel kayıt) aynı kök metninin farklı türle bulunması ROOT_POS_GAP ayrımına giriyor. Üç hedefin de araması tam.

8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtlarında tam açarken için sırasıyla 0, 0, 0, 1 ve 0 eşleşme var. BOUN cümlesinde (yerel kayıt) 4–5 yüzeyi bir kez sayıldı. Uçarken ayrı işaretlendi. Yeni skor üretilmedi. Kapalı TEST açılmadı.

9. 564 adresin 557’si TRAIN konumu, altısı P336 örneği, biri BOUN TRAIN yüzeyi. 67 adres P337 arşivinde zaten vardı. Öbek aralıkları sıfır tabanlı Unicode konumlarıdır ve bitiş hariçtir. HTML vurguları UTF-16 birimleriyle denetlendi. P250–P255 ve P259 makbuz zinciri korundu.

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
