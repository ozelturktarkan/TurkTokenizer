# P311 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P310](../p310_duzenleyicinde_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 52 P8 TRAIN satırının sözcüğü, seçimi ve tekilleştirilmiş seçenekleri. |
| Tarama (yerel kayıt) | 52 ana konum, 378 aile örneği, cümle içi ilişkiler ve diğer araç adları. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 545 TRAIN adresi, P15 kaynak etiketleri, kayıtlı P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 144 cümle, 52 gerekçeli değerlendirme, ad sınırları, diğer hâllerle bağlantılar. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 14 yazılış, 12 fiziksel yol, P12 şablonu ve kod satırları. |
| Hizalama taraması (yerel kayıt) | İç değerlendirme, CALIB, DEV, BOUN ve IMST TRAIN içindeki yönetici ailesi. |
| [Kartlar](desenler.json) | D270–D279 ile adresleri. |

## Yöntem

1. [P310 makbuzu](../p310_duzenleyicinde_archive/receipt.json) ve D269’daki 52 adres doğrulandı. P8 veri makbuzunda (yerel kayıt) 2.1 belgesi TRAIN’e ait. İlk kaynakta (yerel kayıt) yalnız bu 52 sözcüğün alanları incelendi. P8 okuyucusunun (yerel kayıt) kullandığı ikinci alan ile P15’teki ilk, P12 ve son etiketlerin eşitliği doğrulandı. Aday dizileri tekilleştirildi ve sıralandı. Bu sıra bir öncelik taşımıyor.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda Türkçe küçük harf, NFC ve iki kesme türü eşlenerek yönetici başlangıcı arandı. Üç hedef yazılışla eşleşen adreslerin tamamı P310 listesindeydi. Ad sınırı, cümleler okunarak önceki sözcük ile kesme öncesindeki Yöneticisi olarak belirlendi. Kesmesiz kontrollerde önceki sözcüğün eşleşmesi aynı göndergeyi garanti etmez. Her hedef için aynı belgedeki önceki ve sonraki TRAIN satırı saklandı. Sözcük ve karakter indisleri sıfır tabanlı. Unicode aralıklarında bitiş hariç. HTML vurguları UTF-16 birimleriyle doğrulandı.
3. Hedefler, 156 bağlantılı konum, 378 aile örneği, yedi Düzenleyicisi’nde, üç Sihirbazı’nda ve iki Okuyucusu’nun kaydı tekilleştirildi. Bu gruplar örtüşüyor. 545 adresin P23 (yerel kayıt) ile kesişimi yok. Yedi ad ve her hâlin örnekleri ayrı ayrı okundu. Eylem veya tamlanan bağlantıları ajan yorumudur.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) üzerinden doğrulanan 14 yazılışın hiçbiri değişiklik listesinde yok. [P11](../early/P011/candidates_p11.py) ve [P21](../early/P021/surface_candidates_p21.py) kaynaklarında özel ad kökü ve kesmenin yeri ayrıca denetleniyor. [Tür denetimi](../early/P011/typed_candidates_p11.py) son adayları süzüyor. Başlangıçtaki analizlerin sayısı ve sonuçtaki yollar kayıtlı. Başlangıçtaki tüm izler saklanmadığından elenen her yol için özel bir açıklama çıkarılmadı. Fiziksel adayların kök ve ek yüzeyleri sözlük kimliklerinden doğrulandı. LAYOUT parçasındaki kesme için ayrı bir kök veya ek kimliği atanmadı.
7. P21 gözetimi (yerel kayıt), P20 aktarımı (yerel kayıt) ve [kaynak yolunun](../early/P020/morphology_p20.py) başvurduğu [P12 eşlemesi](../early/P012/morphology_p12.py) okundu. [P11](../early/P011/morphology_p11.py) ilk gruptaki Prop ile özel ad kökünü ayırıyor. P12 şablonu (yerel kayıt) kök ve türle eşleşiyor. 1.8.70/1 örneği kayıtlı dayanağı. P21 anahtarları var olan üstveriden veya boşluk dosyasından okundu. Yeni anahtar üretilmedi.
8. Yönetici başlangıcına sahip iç (yerel kayıt) 29, CALIB (yerel kayıt) 3, DEV (yerel kayıt) 7, BOUN TRAIN (yerel kayıt) 16 ve IMST TRAIN (yerel kayıt) 1 konum bulundu. UD’de ayrı yazılmış parçalar birleştirilmedi. Üç hedef yazılış bu yüzeyler arasında yok. Bölümler bağımsız ölçüm gibi toplanmadı. Kapalı TEST açılmadı.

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
