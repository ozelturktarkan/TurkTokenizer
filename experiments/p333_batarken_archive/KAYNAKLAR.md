# P333 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P332](../p332_donerken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 452 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 3 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 72 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 3 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 45 yazım, 160 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki batarken ve çekerken taraması. |
| P250 (yerel kayıt) | 142 ve 149. satırlarda P185, P248 ve P249 için kayıtlı DEV kararları. |
| Yan karşılaştırmalar (yerel kayıt) | İki kişi adı olasılığı, batmadan için iki yol, P14 ve P23 geçmişi. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| [Kartlar](desenler.json) | D490–D499 ve adresleri. |

## Yöntem

1. [P332 makbuzu](../p332_donerken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 452 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. Beş yan konumda P8 ikinci alanı soru işareti, P15 etiketi boş. P8 alanı original_gold ile karşılaştırıldı. Tek fark 3.138.89/5 ışığını için önceden kaydedilmiş P14-REVIEW-14 düzeltmesi. İlk ve sonraki etiketler saklandı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. P332’deki üç hedefle bağlamlarını içeren 19 adres karşılaştırıldı. Batarken için tam cümle ve komşu kayıtlar, çekerken için iki yanda en fazla üçer sözcük ayrıldı. Güneş, güneşin, kalkan ve bat- biçimleri ayrıca karşılaştırıldı. Batar, batarım ve batarlar tam yazımları bulunmadı. Karakter aralıkları sıfır tabanlı, bitiş hariç. HTML vurguları UTF-16 ile kontrol edildi.
3. P332 (yerel kayıt) ve P322 (yerel kayıt) ana kararları ile 452 TRAIN adresi arasında ortak konum yok. P23 (yerel kayıt) için 3.312.1/12 Asım, 196 numaralı eski kayıt. Üç hedefle kesişme yok. P250–P255 ve P259 makbuzları önceki arşiv üzerinden doğrulandı. Kayıtlı seçimler okundu. Yeni karar koşusu yapılmadı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 45 yazım kontrol edildi. Gecenin, uğrayabileceğiniz ve çekerken için P21 değişiklik dosyasındaki 1938, 3742 ve 4813. satırlar kullanıldı. İlk kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 160 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) 2522 batar, 2543 batmak, 4516 çeker, 4547 çekmek, 8838 gökyüzü, 9127 gün, 9152 güneş, 11664 kadeh, 11877 kalkan, 11882 kalkmak, 27073 kadeh ve 33158 Güneş. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki gruba bakıyor. P12 eşlemesinde (yerel kayıt) çek, çeker, bat ve batar için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor.
8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtlarında batarken yazımı için sırasıyla 0, 0, 2, 0 ve 0 tam eşleşme var. İki DEV örneği aynı belgeden. P250’de belge, konum, metin ve kayıtlı kaynak anahtarı ile eşleştirildi. Kapalı TEST açılmadı.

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
