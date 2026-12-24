# P339 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P336](../p336_ken_pattern_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 384 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | Üç hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 45 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | Üç etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 41 yazım, 176 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki uçarken taraması. |
| P259 (yerel kayıt) | İlgili birim bulunmadığı için sıfır kayıt. |
| Yan kayıtlar (yerel kayıt) | Sekiz komşu, dokuz düşünmeden adresi ve 13 yüzey eşleşmesi. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 19 sıfat köklü konum için adres karşılaştırması. |
| Sıradaki kayıtlar (yerel kayıt) | 120 ad ve 19 sıfat köklü konum için karşılaştırma listesi. |
| Sıfat dizini (yerel kayıt) | P337–P339 için 19 adres ve kaynak bağlantıları. |
| [Kartlar](desenler.json) | D550–D559 ve adresleri. |

## Yöntem

1. [P338 makbuzu](../p338_acarken_archive/receipt.json), [P337 makbuzu](../p337_gecerken_archive/receipt.json), üç adres (yerel kayıt) ve [P336 makbuzu](../p336_ken_pattern_archive/receipt.json) doğrulandı. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 384 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. 384 adresin tamamında ilk etiket korundu.

2. P15 TRAIN (yerel kayıt) içinde 364.498 konum Türkçe küçük harf ve NFC ile eşlendi. Ana cümlelere ek olarak sırasıyla 2, 3 ve 4 yakın cümle alındı. Uçar, uçarım, uçarsın, uçarız, uçarsınız, uçarlar, uçtu, uçuyordu, uçmaya, havalandı, sürtündü, düşünüyordum, düşünmeden, durabilmek, olanaksızdı ile ken harfleriyle biten sözcüklerden önceki doğru ve üzerinde arandı. Uçar çevresinde her iki yönde en çok dört, diğer karşılaştırmalarda üç komşu saklandı.

3. P336 (yerel kayıt) içinden 9, 26, 65, 92, 112 ve 113 numaralı örnekler, P337 (yerel kayıt) ile P338 (yerel kayıt) içinden 16 sıfat köklü konum alındı. Bu 22 kaydın üçü 384 TRAIN adresi arasında zaten var. P23 (yerel kayıt) ile adres örtüşmesi yok. P262 (yerel kayıt) ve P263 (yerel kayıt) kayıtları düşünmeden karşılaştırması için kullanıldı. Önceki etiket kararları yeniden sayılmadı.

4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 41 yazım için kayıt bulundu. Sol komşu olarak gelen virgül için üst önbellekte kayıt bulunmadı. Altı yazımda P21 değişiklik dosyası kullanıldı. Uçakta 700, gerçekleşirken 2020, geçerken 2171, uçak 3724, uçar 3730 ve uçarken 3733. satırda. İlk kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 176 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) uçar 24676, uçmak 24682 ve 24683. satırlarda. [P11](../early/P011/morphology_p11.py) Aor ile AorPart olaylarını ayırıyor. P12 eşlemesinde (yerel kayıt) uç ve uçar için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor. Üç hedefte de kayıtlı anahtarlarla önbellek uyuşuyor.

8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtları için P338’in doğrulanmış önek taraması (yerel kayıt) kullanıldı. Tam uçarken için sırasıyla 0, 0, 0, 1 ve 0 eşleşme var. BOUN cümlesi ve satırları kaynaktan ayrıca okundu. 16–17 tek yüzey. P259 birimlerinde uçarken eşleşmesi yok. Kapalı TEST açılmadı.

9. Birleşik arşivde P339’a bağlı 404 konum var. 384 TRAIN, daha önceki 19 ek adres ve bir BOUN TRAIN yüzeyi. 103 adres P338 arşivinde zaten vardı. Öbek aralıkları sıfır tabanlı Unicode konumlarıdır ve bitiş hariçtir. 404 vurgunun UTF-16 birimleri, 559 kartın ve 609 hızlı filtrenin sayıları doğrulandı.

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
