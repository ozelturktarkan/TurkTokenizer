# P316 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P315](../p315_performans_guvenilirlik_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | P8 TRAIN içinde 48 hedef, 48 sol komşu, sekiz ek günlükleri, altı kaynaklarını ve iki ek konum. Toplam 112 satır. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 364.498 TRAIN konumundan seçilen 186 günlük veya günlüğ başlangıcı, hedef bağlantıları ve 177 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 416 adres ve kaynak seçenekleri, P21 adayları, boşluklar ve sayımlar. |
| İnceleme (yerel kayıt) | 48 karar, kök karşılaştırmaları, fiziksel parçalar ve alternatifler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 27 yazılış, 365 fiziksel yol, ilgili kural satırları ve kimlikler. |
| Geçmiş (yerel kayıt) | P300, P301 ve P313 ile kesişen 12 eski inceleme, P315 sırası ve bir BOUN TRAIN karşılaştırması. |
| Hizalama taraması (yerel kayıt) | İç, CALIB, DEV ve iki UD TRAIN kümesinde günlük veya günlüğ başlangıçları. |
| [Kartlar](desenler.json) | D320–D329 ve ilgili konumlar. |

## Yöntem

1. [P315 makbuzundan](../p315_performans_guvenilirlik_archive/receipt.json) 48 konum ve [Desen kayıtları](DESENLER.md) içindeki 96 adres doğrulandı. P8 veri makbuzu (yerel kayıt) 2.1 belgesini TRAIN olarak gösteriyor. P8 TRAIN (yerel kayıt) satırlarının özgün biçimi, okuyucunun (yerel kayıt) kullandığı ikinci alan ve tekilleştirilen adaylar P15 verisiyle karşılaştırıldı. 112 konumda ilk seçim, P12 alanı ve P15 etiketi aynı. Bunlar tek kaynağın izleri.
2. P15 TRAIN (yerel kayıt) içinde NFC ve Türkçe küçük harf eşlemesiyle günlük veya günlüğ başlangıçları arandı. 2.1 belgesinde hemen solda olay, güvenlik veya sistem olanlar P313 ve P315 ile aynı sırada. Metin değişmedi. Hedeflerin iki önceki ve iki sonraki satırı ile on günlükleri cümlesi birleştirildi. Sözcük ve Unicode karakter indisleri sıfırdan başlıyor. Bitişler hariç. HTML vurguları UTF-16 ile sınandı.
3. P300 (yerel kayıt), P301 (yerel kayıt) ve P313 (yerel kayıt) kayıtları makbuz zinciriyle doğrulandı. Üç eski olayları önerisi yeniden sayılmadı. 416 konumun 150’si önceki arşivde bulunuyor. P23 (yerel kayıt) ile kesişim yok.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) ile karşılaştırılan 27 yazılış değişiklik dosyasında yok. Üstveri (yerel kayıt) anahtarları ve boşluk (yerel kayıt) sayıları kayıtlı yollarla karşılaştırıldı. Her fiziksel parçanın yüzeyi, sözlük kimliği ve sıra birleştirmesi denetlendi. Kesme yerleşimi LAYOUT için ayrı kök kimliği yok.
7. P12 eşlemesinde (yerel kayıt) gün, günlük veya kaynak kökleri için özel şablon yok. Her hedefte P15 seçenekleri arasından günlük adı, günlük sıfatının sıfır ekle adlaşması ve gün + lük okuması bulundu. Her birinin P21 anahtarında çekim ve çıkış türü sabit tutuldu. İki sayı önerisi için kaynak ad kökü sabit, hâl aynı. İki öneri de kayıtlı P15 seçeneği ve P21 fiziksel yolu taşıyor.
8. İç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde aynı başlangıçlar arandı. 12 hedef yazılışla harf büyüklüğü eşlenince yalnız BOUN ins_1670 içinde GÜNLÜĞÜ bulundu. Sol komşusu kişi adı. Bu biçim teknik öbek sayılmadı. UD parçaları birleştirilmedi. Kapalı TEST açılmadı.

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
