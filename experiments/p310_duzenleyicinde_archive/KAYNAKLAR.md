# P310 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P309](../p309_duzenleyicisi_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | Üç TRAIN satırının sözcüğü, etiket alanı ve tekilleştirilmiş adayları. |
| Tarama (yerel kayıt) | Üç hedef, adın on bir kullanımı, bağlam ve karşılaştırma adresleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 247 TRAIN adresi, P15 kaynak etiketleri, mevcut P21 aday üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 25 cümle, üç araç adı, dört çözümleme yorumu ve uygulanmayan yazım varsayımı. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 16 yazılış, 63 kayıtlı yolun parçaları ve kural satırları. |
| Hizalama taraması (yerel kayıt) | P309’un düzenleyici ile başlayan yazılışlar için iç, CALIB, DEV ve dış TRAIN taraması. |
| [Kartlar](desenler.json) | D260–D269 ve ilgili adresler. |

## Yöntem

1. [P309 makbuzu](../p309_duzenleyicisi_archive/receipt.json) ve D259’daki üç adres doğrulandı. P8 veri makbuzunda (yerel kayıt) 2.1 belgesi TRAIN’e ait. İlk kaynakta (yerel kayıt) yalnız bu adreslere karşılık gelen 111866, 146236 ve 203321. satırların alanları incelendi. P8 okuyucusu (yerel kayıt) ikinci alandaki soru işaretini boş etiket olarak okuyor. Etiketler ve tekilleştirilen seçenekler P15 ile karşılaştırıldı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda Türkçe küçük harf ve NFC dönüşümüyle düzenleyici başlangıcı arandı. 51 konumun 42’si kesmeden önce veya sözcük sonunda “düzenleyicisi” biçimini taşıyor. “Grup İlkesi Nesne” sonrasındaki 11 kayıt, aynı belgedeki bu üç sözcüğü izleyen konumların tümüyle eşleşti. Aramada iki kesme türü eşlendi. Kaynakta yazım ve sınırlar korundu. Kısa kaydın iki yanından altışar, diğerlerinin iki yanından sırasıyla ikişer ve üçer TRAIN satırı alındı. İndisler sıfır tabanlı. Unicode aralıklarında bitiş hariç. HTML vurguları UTF-16 birimlerinde denetlendi.
3. 2.1 belgesinde kesme sonrası nde veya nda ile biten 69 konum seçildi. Bunların 28’i kesme öncesi cisi, cısı, cusu veya cüsü ile biten ve etiketinde +Agt+ bulunan örnekler. Kısa son karşılaştırmasında ci, cı, cu, cü ile ç’li karşılıkları kullanıldı. Kesmesiz karşılaştırma için cide, cıda, cuda veya cüde ile biten +Agt+ etiketli 14 örnek alındı. 31 “görüntülenen” konumu ve varsa bir önceki sözcük eklendi. Solda etiketi +Loc ile bitenler ayrıca sayıldı. P309’daki 52 kesmeli Yöneticisi kaydı korundu. Kümeler örtüşüyor. Tekilleştirilmiş 247 TRAIN adresi P23 (yerel kayıt) ile kesişmiyor.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) üzerinden doğrulanan 16 yazılışın hiçbiri değişiklik listesinde yok. [P11](../early/P011/candidates_p11.py) ve [P21](../early/P021/surface_candidates_p21.py) kaynaklarında özel ad kökü ve kesmenin yeri ayrıca denetleniyor. [Tür denetimi](../early/P011/typed_candidates_p11.py) son adayları süzüyor. Başlangıçtaki analizlerin sayısı ve sonuçtaki yollar kayıtlı. Başlangıçtaki tüm izler saklanmadığından elenen her yol için özel bir açıklama çıkarılmadı. Fiziksel adayların kök ve ek yüzeyleri sözlük kimliklerinden doğrulandı. LAYOUT parçasındaki kesme için ayrı bir kök veya ek kimliği atanmadı.
7. P309’un makbuzla doğrulanan taramasında iç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde düzenleyici ile başlayan biçim bulunmadı. Eski koşuların makbuzları önceki arşiv bağlantıları için korundu. Kapalı TEST kullanılmadı. İnceleme geliştirme içindir.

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
