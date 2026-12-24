# P302 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P301](../p301_olaylarin_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | P15 TRAIN büyüklüğü, ilgili yazılışlar, ana beş hedef, P23 kesişimi ve sonraki karşılaştırma adresleri. |
| Kaynak (yerel kayıt) | “bayan” ile başlayan 117 TRAIN konumu. Özgün yazılış, cümle, etiket, adaylar ve iki yanda en çok dörder komşu. |
| Bağlam (yerel kayıt) ve TRAIN komşuları (yerel kayıt) | Beş hedefin çevresindeki 21 cümle kaydı ve ayrıca işaretlenen 51 komşu. |
| Adaylar (yerel kayıt) | 117 aile ve 51 bağlam konumunda kayıtlı P21 adayları, kaynak anahtarı, belge grubu ve sayımlar. |
| İnceleme (yerel kayıt) | Beş bağlam yorumu, sözcük bağlantıları ve aradaki birimler. P301’deki taslak ile P259’daki kaynak karşılaştırması ayrı tutuldu. |
| Sözlük parçaları (yerel kayıt) | İki yazılış için toplam altı ad yolu, ID dizileri, tam ve iç etiket sayımları. |
| Hizalama (yerel kayıt), seçimler (yerel kayıt) ve iç komşular (yerel kayıt) | Dokuz iç, iki CALIB ve bir DEV aile adresi ile 14 iç bağlam adresi. |
| Dış TRAIN (yerel kayıt) | Sekiz BOUN ve bir IMST konumu. Kaynak satırları, biçim özellikleri ve bağımlılıklar. |
| [Kartlar](desenler.json) | D180–D189. Aynı sözcük birden fazla kartın karşılaştırmasında yer alabilir. |

## Yöntem

1. [P301 makbuzu](../p301_olaylarin_archive/receipt.json), [Desen kayıtları](DESENLER.md), ön sayımı (yerel kayıt) ve incelemesi (yerel kayıt) doğrulandı. 3.214.25/8 kaynak, iç seçim ve önerilen yol bakımından eski kayıtla eşleştirildi. Bu öneri ikinci kez sayılmadı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda “bayan” yazılışı tarandı. Aile hesabında bu dizilimle başlayan yüzeyler kullanıldı. Hedef karşılaştırması Türkçe küçük harf ve NFC ile yapıldı. Özgün yazılışlar saklandı. P301’deki beş konum ve satır numaraları yeniden bulundu. Bu beşinde özgün, P12 ve P15 etiketleri aynı. 168 ana TRAIN ve komşu konumun P23 listesi (yerel kayıt) ile kesişimi yok.
3. Her hedefin iki yanında aynı belgeden ikişer TRAIN kaydı alındı. Örtüşen satırlar bir kez tutuldu. Kaynak sözcükleri tek boşlukla birleştirildi. Noktalama da sıfır tabanlı sözcük hesabına dahil. Bağlantılar ajan yorumlarıdır. JSON karakter konumları Unicode, arşiv vurguları UTF-16 birimleriyle saklandı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar birleştirildi. Üstveri satırının yokluğundan aday yokluğu çıkarılmadı. P21 kilidi (yerel kayıt) ile sözlük, temel ID listesi ve P9–P11 uzantıları doğrulandı.
5. İç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) kayıtlarında aile, hedefler ve ilgili seçimler kontrol edildi. Canlı DEV (yerel kayıt) yalnız DEV kabulü için kullanıldı. [Puan farkı](../early/P018/context_evidence_p18.py) seçilen yol ile en yüksek rakip arasındaki farktır. P259’da iç değerlendirme adresi ve örtüşen fiziksel birimler eşleştirildi. P250, P185 ile P248 ve P249 verilerini de içeriyor. P251–P255 kayıtları ayrıca denetlendi.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde ilgili yüzeyler ve bayan kökü incelendi. Dokuz dış konumda tam hedef yok. Etiketler P21’e aktarılmadı. Bu bir geliştirme incelemesidir. Bağımsız başarım ölçümü yapılmadı.
7. 168 TRAIN, iki CALIB, bir DEV ve dokuz dış TRAIN adresi toplam 180 konum oluşturuyor. İç kayıtlar aynı TRAIN konumlarına bağlı. Önceki beş adres korundu, 175 yeni adres eklendi. Kapalı TEST açılmadı.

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
