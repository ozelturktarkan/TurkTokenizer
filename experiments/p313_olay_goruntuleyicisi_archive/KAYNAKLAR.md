# P313 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P312](../p312_ekran_okuyucusu_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 27 hedef ile dört bağlantılı sözcüğün P8 satır numaraları, seçimleri ve seçenekleri. |
| Tarama (yerel kayıt) | İki ad, cümle içi ilişkiler ve karşılaştırma kümeleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 273 TRAIN adresi, P15 etiketleri, kayıtlı P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 74 cümle ve gerekçeleriyle 26 ana ad, bir uzun ad. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 24 yazılış, 66 fiziksel yolun parçaları, kural satırları ve sözlük kimlikleri. |
| Geçmiş (yerel kayıt) | P299’un 16 Olayı kaydı ve P300’ün aynı hedef cümlelerdeki yedi olayları kaydı. |
| Hizalama taraması (yerel kayıt) | İç, CALIB, DEV, BOUN ve IMST TRAIN karşılaştırması. |
| [Kartlar](desenler.json) | D290–D299 ve ilgili adresler. |

## Yöntem

1. [P312 makbuzu](../p312_ekran_okuyucusu_archive/receipt.json) ve D289’daki 27 konum doğrulandı. P8 veri makbuzu (yerel kayıt) 2.1 belgesini TRAIN olarak gösteriyor. İlk kaynakta (yerel kayıt) 27 son sözcüğün yanında “Kapanma”, “Olayı”, “günlüğünü” ve “günlüğünde” incelendi. P8 okuyucusunun (yerel kayıt) kullandığı seçim alanı ve tekilleştirilmiş seçenekler P15 ile karşılaştırıldı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda Türkçe küçük harf, NFC ve iki kesme türü eşlenerek görüntüleyici başlangıcı arandı. 27 konumun tümü 2.1 belgesinde. Her hedefin bir önceki ve bir sonraki TRAIN satırıyla birlikte 74 farklı cümle saklandı. Cümle içi bağlantılarda 127 ayrı konum var. Sözcük ve karakter indisleri sıfır tabanlı. Unicode aralıklarında bitiş hariç. HTML vurguları UTF-16 birimleriyle doğrulandı.
3. TRAIN genelinde sonu kesme ardından ndeki veya ndaki olan 51 konumun 14’ü bu belgede. Aynı belgede güvenlik, olay veya sistem sözcüğünden sonra günlü ile başlayan 48 konum ile Kapanma Olayı ve Olay İzleyicisi karşılaştırmaları eklendi. Kümeler örtüşüyor. 273 adresin P23 (yerel kayıt) ile kesişimi yok. P299 (yerel kayıt) ve P300 (yerel kayıt) kayıtları kendi makbuzlarından doğrulandı. 2.1.1819/17 önceki arşiv ve cümle dökümünde mevcut, 273 adresin dışında. Eski öneriler yeni düzeltme sayılmadı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) üzerinden doğrulanan 24 yazılışın hiçbiri değişiklik listesinde yok. [P11](../early/P011/candidates_p11.py) ve [P21](../early/P021/surface_candidates_p21.py) kaynaklarında özel ad kökü ve kesmenin yeri ayrıca denetleniyor. [Tür denetimi](../early/P011/typed_candidates_p11.py) son adayları süzüyor. Başlangıçtaki analizlerin sayısı ve sonuçtaki yollar kayıtlı. Başlangıçtaki tüm izler saklanmadığından elenen her yol için özel bir açıklama çıkarılmadı. Fiziksel adayların kök ve ek yüzeyleri sözlük kimliklerinden doğrulandı. LAYOUT parçasındaki kesme için ayrı bir kök veya ek kimliği atanmadı.
7. [P11](../early/P011/morphology_p11.py) ve [P12](../early/P012/morphology_p12.py) kaynak yolları ile eşleme listesi (yerel kayıt) incelendi. Görüntüle, görüntüleyici veya günlük için ayrıca P12 şablonu yok. Boşluk kodu (yerel kayıt) ve üstveri hazırlığı (yerel kayıt) aday ve hedef ayrımı için okundu. Kayıtlı analiz, fiziksel yol ve tekilleştirilen anahtar sayıları ayrı verildi. “İlkesi’ndeki” yazılışında aynı anahtar için birden fazla fiziksel yol bulunduğundan örnek tabloda eşleşen ilk yol kullanıldı. Diğerleri dökümde saklanıyor.
8. İç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde görüntüleyici ile başlayan bir yüzey bulunmadı. UD parçaları birleştirilmedi. Sonuç bir geliştirme incelemesidir. Kapalı TEST açılmadı.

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
