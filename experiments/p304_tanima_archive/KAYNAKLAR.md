# P304 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P303](../p303_bayani_bayanim_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | TRAIN büyüklüğü, tanım ile başlayan yazılışların dağılımı, 14 hedef, karşılaştırmalar ve devam adresleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | Aynı 123 TRAIN konumunda özgün cümle, yüzey, P15 ve P21 adayları, belge grubu ve sayımlar. |
| Bağlam (yerel kayıt) | 14 ana cümle ve aynı belgedeki yakın satırlarla birlikte 66 ayrı TRAIN kaydı. |
| İnceleme (yerel kayıt) | 14 ayrı gerekçe, P303 önerisinin aslı ve yedi karşılaştırma notu. |
| Sözlük parçaları (yerel kayıt) | İki yazılışta aynı beş anahtar için sözlük kimlikleri, yüzeyler, tam ve iç etiket sayımları. |
| Hizalama taraması (yerel kayıt), hizalama (yerel kayıt) ve seçimler (yerel kayıt) | İç, CALIB ve DEV yüzey taraması ile dört yakın biçime ait kayıtlı kararlar. |
| Dış TRAIN (yerel kayıt) | Sekiz BOUN ve iki IMST sözcüğü. Çok parçalı yüzey tek konum olarak tutuldu. |
| [Kartlar](desenler.json) | D200–D209. Aynı sözcük farklı kartlarda karşılaştırılabilir. |

## Yöntem

1. [P303 makbuzu](../p303_bayani_bayanim_archive/receipt.json), [Desen kayıtları](DESENLER.md), tarama (yerel kayıt) ve inceleme (yerel kayıt) doğrulandı. 1.10.54/6 için önceden önerilen anahtar ve P15 etiketi eşleştirildi. Yeni öneri sayısına eklenmedi.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum tarandı. NFC, Türkçe I ve İ dönüşümü ve küçük harf karşılaştırmasıyla yalnız tam tanıma yazılışı hedef alındı. Sayım özgün yazılışa göre yapıldı. Önek taramasında tanım ile başlayan 251 kayıt var. Bunların hepsi aynı kökten gelmiyor. 14 hedefin adresi, özgün etiketi, P12 ve P15 etiketi ve P21 üstverisi P303 dökümüyle eşleşiyor.
3. 14 hedefe ek olarak 30 ilişkili çekim, altı tanımlama biçimi, üç emir karşılaştırması ve 73 bağlam konumu seçildi. Üç adres hem çekim hem bağlam içinde yer aldığı için birleşim 123 konum. Önek taramasının kalan yüzeyleri sayı olarak saklandı. P23 (yerel kayıt) ile seçili TRAIN adreslerinde kesişim yok.
4. Her hedef için aynı belgedeki iki önceki ve iki sonraki satır incelendi. Tekrarlanan satırlar aynı kimlikte birleştirildi. Cümleler tek boşlukla kuruldu. Sözcük indisi sıfır tabanlı. JSON konumları Unicode karakterleri, HTML vurguları UTF-16 birimleri üzerinden denetlendi. Anlam ve öbek bağlantıları ajan yorumlarıdır.
5. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar birleştirildi. Aday yokluğu yalnız açık boşluk kaydına dayanıyor. P21 kilidinin (yerel kayıt) sözlük, temel ID listesi ve P9–P11 uzantı özetleri denetlendi. Parçalar sözlük düzeyinde eşleştirildi.
6. İç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) içinde tanım ile başlayan özgün sözcükler tarandı. “Tanımı”, “tanımına”, “tanıması” ve DEV “tanımıyorum” karşılaştırma için ayrıldı. Canlı DEV (yerel kayıt) kararı iç seçimden ayrı tutuldu. [Puan farkı](../early/P018/context_evidence_p18.py) en yüksek rakibe göre kayıtlı değerdir. P250, P185 ile P248 ve P249 verilerini içeriyor. P251–P255 ile P259 ayrıca doğrulandı.
7. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde ana yazılış ve seçili yakın biçimler arandı. Kaynak numaraları ve alt parçalar saklandı. 123 ana TRAIN, iki CALIB, bir DEV ve on dış TRAIN adresi 136 ayrı konum oluşturuyor. İç seçim zaten TRAIN içinde. 20 eski adres korundu, 116 yeni adres eklendi. Kapalı TEST kullanılmadı. İnceleme bağımsız değerlendirme değildir.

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
