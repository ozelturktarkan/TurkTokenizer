# P315 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P314](../p314_olay_izleyicisi_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 30 adın iki sözcüğü ve P314’ten iki belirtme örneği için 62 P8 satırı. |
| Tarama (yerel kayıt) | Hedefler, bağlantı sözcükleri, izleyici ailesi ve karşılaştırma kümeleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 352 TRAIN adresi, P15 etiketleri, P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 100 cümle kaydı, 30 son sözcüğün gerekçesi, iki sözcüğün ayrı yol denetimi ve tek yazım şüphesi. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 30 farklı yazılış için 244 fiziksel yol, kural satırları ve parça kimlikleri. |
| Geçmiş (yerel kayıt) | P314’ün iki belirtme okuması ve D309 hedefleri. |
| Hizalama taraması (yerel kayıt) | İç, CALIB, DEV ile BOUN ve IMST TRAIN’de sözcük karşılaştırması. |
| [Kartlar](desenler.json) | D310–D319 ve ilgili adresler. |

## Yöntem

1. [P314 makbuzundaki](../p314_olay_izleyicisi_archive/receipt.json) 30 son sözcük ve [Desen kayıtları](DESENLER.md) ile eşleşen 60 konum doğrulandı. P8 veri makbuzu (yerel kayıt) belge 2.1’i TRAIN olarak gösteriyor. İlk kaynaktaki (yerel kayıt) sözcük, P8 okuyucusunun (yerel kayıt) kullandığı ikinci alan ve tekilleştirilen seçenekler P15 satırlarıyla karşılaştırıldı. İlk etiket, P12 alanı ve P15 okuması 62 satırda da aynı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda NFC, Türkçe küçük harf ve kesme eşlemesiyle izleyici başlangıcı tarandı. Hemen solda performans, güvenilirlik veya güvenlilirlik arandı. Özgün yazım korundu. 28 hedef cümle için belgeden iki önceki ve iki sonraki satır, ayrıca 2.1.2600–2614 aralığı alındı. Sözcük ve karakter indisleri sıfırdan başlıyor. Bitişler hariç. HTML vurguları UTF-16 üzerinden doğrulandı.
3. Karşılaştırma kümeleri aynı adresi paylaşabilir. TRAIN’de 54 izleyici başlangıcı, 36 güvenilir başlangıcı, bir güvenlil başlangıcı ve 53 tam performans eşleşmesi var. 2.1 belgesinde 14 kullanabilir ve güvenlik, olay veya sistem ardından 48 günlü- kaydı eklendi. 352 adresten 172’si daha önce arşivlendi. P23 (yerel kayıt) ile kesişim yok. Eski düzeltme ve yol boşlukları yeniden sayılmadı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) üzerinden doğrulanan 30 yazılışın hiçbiri değişiklik listesinde yok. [P11](../early/P011/candidates_p11.py) ve [P21](../early/P021/surface_candidates_p21.py) kaynaklarında özel ad kökü ve kesmenin yeri ayrıca denetleniyor. [Tür denetimi](../early/P011/typed_candidates_p11.py) son adayları süzüyor. Başlangıçtaki analizlerin sayısı ve sonuçtaki yollar kayıtlı. Başlangıçtaki tüm izler saklanmadığından elenen her yol için özel bir açıklama çıkarılmadı. Fiziksel adayların kök ve ek yüzeyleri sözlük kimliklerinden doğrulandı. LAYOUT parçasındaki kesme için ayrı bir kök veya ek kimliği atanmadı.
7. [P11](../early/P011/morphology_p11.py) ve [P12](../early/P012/morphology_p12.py) kaynak yolları ile eşleme listesi (yerel kayıt) incelendi. İzle, izleyici, güven, güvenilir, güvenlilir ve performans için P12 eşleme şablonu yok. Boşluk kodu (yerel kayıt) ve üstveri hazırlığı (yerel kayıt) kontrol edildi. Aday anahtarı, kaynak etiketi ve fiziksel yol ayrı kaydedildi.
8. İç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde izleyici, performans, güvenilir ve güvenlil başlangıçları arandı. Son sözcükle tek tam eşleşme BOUN’daki küçük harfli izleyicisi. Diğer tam eşleşmeler tek başına performans sözcüğünün yazılışları. Araç adına ek örnek sayılmadı. UD parçaları birleştirilmedi. Kapalı TEST açılmadı.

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
