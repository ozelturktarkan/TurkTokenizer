# P303 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P302](../p302_bayanlari_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | P15 TRAIN toplamı, hedefler, yakın bağlam, hiçbir, ben, benim ve tanıma listeleri. Bir adres birden çok listede bulunabilir. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | Aynı 67 TRAIN adresinde P15 ve P21 verileri. Özgün cümle, yüzey, etiket, adaylar, belge grubu ve frekans bilgileri. |
| Bağlam (yerel kayıt) ve ek kayıtlar (yerel kayıt) | İki hedef çevresinde on TRAIN cümlesi. “Tanıştırılmadı” ve “anneyim” ayrıca işaretlendi. |
| Çoğul karşılaştırması (yerel kayıt) | P302’den iki “bayanları” konumu. |
| İnceleme (yerel kayıt) | İki ana hedef, bir komşu önerisi, altı karşılaştırma notu. |
| Sözlük parçaları (yerel kayıt) | Üç konumdaki kaynak ve öneri anahtarları, ID dizileri, yüzey parçaları, tam ve iç frekanslar. |
| Hizalama (yerel kayıt) ve seçimler (yerel kayıt) | Beş iç karşılaştırma ve bir DEV örneği. İki ana hedef bu karşılaştırmaların dışında. |
| IMST TRAIN (yerel kayıt) | Tek cümlenin nokta dışındaki sekiz sözcüğü. Özgün sözcük numarası ve bağımlılık bilgisi saklandı. |
| [Kartlar](desenler.json) | D190–D199. Her konum yalnız bir arşiv kaydı. |

## Yöntem

1. [P302 makbuzu](../p302_bayanlari_archive/receipt.json), [Desen kayıtları](DESENLER.md), aile dökümü (yerel kayıt), adaylar (yerel kayıt) ve kullanılan kayıtlar SHA-256 ile denetlendi. İki tekil hedef yeniden bulunan kaynak satırları ve üstveriyle eşleştirildi. Önceki 3.214.25/8 önerisi tekrar sayılmadı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 sözcük konumu tarandı. Tam yazılışlar için NFC, I → ı ve İ → i dönüşümünden sonra küçük harf eşlemesi yapıldı. Ham yazılışlar korundu. İki hedefin en çok iki önceki ve sonraki satırı aynı belgeden. Cümleler tek boşlukla birleştirildi. Kaynak sözcük indisi sıfırdan başlıyor. JSON konumları Unicode karakterleri, HTML vurguları UTF-16 birimleri üzerinden doğrulandı.
3. “Hiçbir” sonrasında aynı ad kökü için hem tekil belirtme hem üçüncü tekil iyelik adayı bulunan 15 konum alındı. Ayrı bir taramada sonu -ım, -im, -um veya -üm olan sözcüklerde aynı ad için birinci tekil iyelik ve şimdiki zaman ad yüklemi adayları birlikte arandı. “Ben … bir” için önceki sözcük bir, aynı satırın daha solunda ben olmalı. “Ben” ve “benim” listelerinde ilgili zamir hedefin hemen solunda. Bu süzgeç bütün ad yüklemlerini kapsamaz. “Anneyim” iç seçimdeki tek adaylı ek karşılaştırmadır.
4. “Tanıma” yazılışları ayrıca tarandı. 14 konumdan yalnız 1.10.54/6 burada yorumlandı. P303’ün ana, komşu ve diğer TRAIN kayıtlarıyla P23 incelemesinin (yerel kayıt) ortak adresi yok. Ajan önerileri eğitim etiketlerine uygulanmadı.
5. P21 üstverisi (yerel kayıt), boşluklar (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar kontrol edildi. Karşıt eğitim satırının yokluğu, adayın bulunmadığını göstermez. P21 kilidi (yerel kayıt) ile sözlük, temel ID listesi ve P9–P11 uzantıları denetlendi. Aday dizileri sözlük parçalarıyla eşleştirildi. Boş yüzeyli ek fiil parçası saklandı.
6. İç seçimler (yerel kayıt) ve P259 kayıtları sözcük adresiyle eşleştirildi. CALIB (yerel kayıt), DEV (yerel kayıt) ve canlı DEV (yerel kayıt) için P302 aile dökümleri doğrulandı. [Puan farkı](../early/P018/context_evidence_p18.py) en yüksek rakibe göre hesaplanan kayıtlı değerdir. P250 içinde P185, P248 ve P249 karşılaştırmaları bulunuyor. P251–P255 ayrıca denetlendi.
7. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde tam hedeflerden yalnız IMST’deki bir “bayanı” bulundu. Bağımlılık etiketleri özgün biçiminde tutuldu. 71 ana TRAIN konumu, bir DEV adresi ve sekiz IMST sözcüğü 80 ayrı adres oluşturuyor. Dokuzu önceki arşivde, 71’i yeni. İç seçimler yeniden sayılmadı. Bu çalışma bağımsız değerlendirme değildir. Kapalı TEST açılmadı.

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
