# P309 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P308](../p308_acin_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | On hedef, cümle içi bağlantılar, 42 aile örneği ve karşılaştırma adresleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 245 TRAIN adresi, P15 kaynak etiketleri, mevcut P21 aday üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 36 cümle, on ad öbeğinin sınırları ve hâl yorumları. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 29 yazılış, 66 kayıtlı yolun parçaları ve kural satırları. |
| Hizalama taraması (yerel kayıt) | Düzenleyici ile başlayan yazılışların iç, CALIB, DEV ve dış TRAIN karşılaştırmaları. |
| [Kartlar](desenler.json) | D250–D259 ve ilgili adresler. |

## Yöntem

1. [P308 makbuzu](../p308_acin_archive/receipt.json) ve D249’daki adresler doğrulandı. P15 TRAIN (yerel kayıt) içinde 364.498 konum tarandı. Türkçe küçük harf ve NFC dönüşümünden sonra düz veya sağ kıvrımlı kesme öncesindeki “düzenleyicisi” yüzeyi ile önceki üç sözcük eşleştirildi. İlk üç sözcük “Grup İlkesi Nesne” olunca on adres bulundu. Özgün yazılış ve sözcük sınırları korundu. Her hedef için aynı belgede iki önceki ve iki sonraki satırdan bir bağlam alındı. Ortak adresler tekilleştirildi. İndisler sıfır tabanlı, Unicode aralıklarında bitiş hariç. HTML vurguları UTF-16 birimlerinde denetlendi.
2. Düzenleyici ile başlayan 51 yüzey konumu, hedeflerin içinde yer aldığı 42 Düzenleyicisi konumunu kapsıyor. 31 belirtme örneğinin hemen sağındaki sözcükler ve hedef cümlelerdeki ilişkili konumlar ayrıca saklandı. Kaynak etiketi boş “Düzenleyici’nde” satırı yalnız karşılaştırmadır.
3. TRAIN genelinde kesme içeren ve kaynak etiketinde +Agt+, +Prop+ ile +P3sg+ bulunan 104 örnek seçildi. Aynı teknik belgedeki Yöneticisi ve Sihirbazı adlarının Prop ve P3sg içeren belirtme, ilgi ve bulunma örnekleri de karşılaştırıldı. Kümeler örtüşüyor. Tekilleştirilmiş 245 TRAIN adresi P23 (yerel kayıt) ile kesişmiyor.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) üzerinden doğrulanan 29 yazılışın hiçbiri değişiklik listesinde yok. [P11](../early/P011/candidates_p11.py) ve [P21](../early/P021/surface_candidates_p21.py) kaynaklarında özel ad kökü ve kesmenin yeri ayrıca denetleniyor. [Tür denetimi](../early/P011/typed_candidates_p11.py) son adayları süzüyor. Başlangıçtaki analizlerin sayısı ve sonuçtaki yollar kayıtlı. Başlangıçtaki tüm izler saklanmadığından elenen her yol için özel bir açıklama çıkarılmadı. Fiziksel adayların kök ve ek yüzeyleri sözlük kimliklerinden doğrulandı. LAYOUT parçasındaki kesme için ayrı bir kök veya ek kimliği atanmadı.
7. İç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde düzenleyici ile başlayan biçim bulunmadı. Eski koşuların makbuzları önceki arşiv bağlantıları için korundu. Kapalı TEST kullanılmadı. İnceleme geliştirme içindir.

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
