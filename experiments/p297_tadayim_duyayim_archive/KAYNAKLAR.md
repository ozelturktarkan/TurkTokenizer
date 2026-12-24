# P297 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P296](../p296_optative_archive/SONUC.md)

## Çıktılar

| Döküm | Kapsam |
|---|---|
| TRAIN konumları (yerel kayıt) | 412 adres. P15 kaynak etiketi, adaylar, sağ ve sol komşu, P21 aday kaydı, boşluk ve frekans bilgileri. |
| Komşu sayıları (yerel kayıt) | TRAIN’de hepsini ve ilgi sonrası, derken ve diye öncesi sözcükler. Kategorilere göre ilk iki örnek. |
| İnceleme (yerel kayıt) | İki hedefin puan farkları ve ID’leri, altı etiket önerisi, P296 ile kesişen 13 adres, iki açık P23 kaydı. |
| Hizalama (yerel kayıt) | 60 CALIB, 42 DEV ve 33 iç değerlendirme konumu. Hedef ailesi, komşular ve karşı örnekler dahil. |
| Seçimler (yerel kayıt) | Aynı 135 adres için kayıtlı yol parçaları, varsa P259 birimleri, canlı DEV kabulü ve geçmiş rotalar. |
| Dış TRAIN (yerel kayıt) | 91 BOUN ve 41 IMST tanığı. Her birinde özgün satır, sözcük başlığı, komşular ve alt birimler. |
| [Kartlar](desenler.json) | D130–D139. Aynı adres farklı karşılaştırmalarda birden fazla kartta yer alabilir. |

## Sayım ve karşılaştırma

1. [P296 makbuzu](../p296_optative_archive/receipt.json), [Desen kayıtları](DESENLER.md), CALIB tanıkları (yerel kayıt) ve öneriler (yerel kayıt) karşılaştırıldı. Hedefler 3.45.89/3 ve 3.299.124/5. Komşular aynı cümledeki bir önceki ve bir sonraki sözcük adresiyle eşlendi. Arşivdeki başlangıçlar UTF-16 birimi, JSON satırlarındaki başlangıçlar Python karakter dizini.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda etiket veya aday başı tam olarak tat+ ya da duy+ olanlar alındı. Türkçe küçük harf ve NFC ile hedef yazılışların yanı sıra tada, tata ve duya arandı. Bunlar tek başına gözlenmedi. “Hepsini” sonrası tüm konumlar, “ilgi” sonrası duy başlangıçları, +Dat^DB+Verb+Zero+Pres+A1sg etiketleri, “derken” veya “diye” öncesindeki P296 sözcükleri veya +Opt+A1sg adayları eklendi. Adres birleşimi 412. Komşu sayımında noktalama dahil sıradaki tek birim kullanıldı. Kök türü ilk türetimden önceki türdür.
3. Aday kayıtları (yerel kayıt), boşluklar (yerel kayıt), kurtarma (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar ayrı tutuldu. Konum anahtarı yoksa tek frekans anahtarı yalnız tanık olarak işaretlendi. Bu satırlardan aday sayısı çıkarılmadı. P23 (yerel kayıt) kayıtları kaynaklara aktarılmadı.
4. Kilit (yerel kayıt) kapsamındaki sözlük (yerel kayıt) ile kimlikler doğrulandı. Kayıtlı ad seçimi parçaları ve sözlükten denetlenen fiil parçaları ayrı. [P21](../early/P021/context_evidence_p21.py) ve [P20](../early/P020/context_evidence_p20.py) üzerinden kullanılan [puan farkı tanımı](../early/P018/context_evidence_p18.py) okundu. İki adayda ev_local_margin ve ev_context_margin aynı rakibe göre hesaplanıyor. İki hedefte kırpma sınırına ulaşılmıyor ve toplam karar marjıyla milyonda bir tolerans içinde eşleşiyor. Bu karşılaştırma eski puanların denetimidir.
5. CALIB (yerel kayıt), DEV (yerel kayıt) ve iç (yerel kayıt) satırları kaynak veya seçilen tat ve duy kökü, istek kipi ve yönelme + bildirme + kişi sonu, iki hedefin komşuları ve ana TRAIN aile adresleri ile tarandı. Başarı karşılaştırmasında kaynak köküne göre 37, 33 ve 18 ayrı adres var. Yalnız seçilen kökün bu aileye girdiği sekiz adres dışarıda tutuldu. Canlı DEV (yerel kayıt) kayıtlarından kabul alındı. P250’deki P185, P248, P249 ve sonraki beş eşleştirme ile P259 birimleri saklandı. İç adreslerin 23’ü TRAIN listesinde zaten bulunuyor.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde tat, duy, tatmak ve duymak kökleri, iki hedef, duydun, duysa, duysanız, tadına, tada, tata, duya ve ilgi sonrası duy başlangıcı tarandı. Çok parçalı sözcük tek adres sayıldı. Ana bölümdeki ve dış tanıklardaki cümlelerde harf ve rakam temelli tam eşleşme bulunmadı. Bu dar kontrol bağımsızlık kanıtı sayılmadı.
7. 412 + 135 − 23 + 132 = 656 ayrı adres. P296 ile 77 adres ortak. Kaynak, seçim, kabul ve bağlam önerisi ayrı izlendi. Arşivde ∅ sıfır yüzeyli parçayı gösterir.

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
