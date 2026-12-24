# P293 · Kaynak ve doğrulama kaydı

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P292](../p292_sorumlulugu_archive/SONUC.md)

## Çıktılar

| Dosya | Kapsam |
|---|---|
| Eş görevli adlar (yerel kayıt) | BOUN cümlesindeki iki ad, yüklem ve iki ayrı tamlama örneğinin eylem adları. Lemma ve durum önerileri ayrı alanlarda. |
| Dış etiketler (yerel kayıt) | BOUN ve IMST TRAIN’de 15 özgün yüzey, alt parçalar ve kaynak bağları. |
| Sözlük (yerel kayıt) | Zor, zorunlu, zorunluk ve zorunluluk maddeleri ile aileye ait kök ID’leri. |
| Eğitim (yerel kayıt) · Eylem adları (yerel kayıt) | Ana TRAIN’deki 38 aile konumu ile altı sol komşunun kaynak satırları ve ana sözcük adresleri. |
| Hizalama (yerel kayıt) | Beş iç, üç CALIB ve iki DEV seçimi. İç konumlar TRAIN toplamına dahil. |
| Başlık (yerel kayıt) | P148 incelemesi, aynı cümledeki iki P21 yolu ve büyük harfli sıfatın sözlük kaydı. |
| Aile sınırı (yerel kayıt) | “Zorunda” ile başlayan biçimlerin sayımı ve bir iç seçim karşılaştırması. |
| [Kartlar](desenler.json) · [Desen kayıtları](DESENLER.md) | 71 benzersiz adres. Yedisi P292’den devralındı. |

## Denetim

1. [P292 makbuzu](../p292_sorumlulugu_archive/receipt.json) üzerinden [Desen kayıtları](DESENLER.md), BOUN satırları (yerel kayıt), bağlam (yerel kayıt) ve bulma sorumluluğu (yerel kayıt) yeniden bağlandı. P55/68/u-232-239 tarihsel ajan taslağı, ana kaynak sayımının dışında.
2. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kaynaklarında Türkçe küçük harfle “zorunlu” başlangıcına göre özgün yüzey tarandı. Çok parçalı satırlar ana yüzeyde bir kez sayıldı. ess_316@71, ess_316@86 ve ess_316@100 adresleri P292 ile aynı. Dış konumlarda @ sonrası sıfır tabanlı karakter başlangıcı. Başlangıçlar tarayıcı vurgusu için UTF-16 birimlerine çevrildi.
3. Ana TRAIN (yerel kayıt) içinde aynı başlangıca sahip 38 konum bulundu. Cümle kimliğinden sonraki sayı sıfır tabanlı sözcük dizini. Her etiket P12, özgün ve P15 sürümlerinde aynı, her biri kendi kaynak adayları içinde. Tam sayım (yerel kayıt) ile özgün biçimlerin sıklığı karşılaştırıldı. “Zorunda” başlangıcı ayrıca sayıldı.
4. Belge planı (yerel kayıt), iç sayım (yerel kayıt), üstveri (yerel kayıt), ilk açıklar (yerel kayıt) ve kurtarma listesi (yerel kayıt) ayrıldı. Yedi adda aynı çekimli iki başlangıç tek tek karşılaştırıldı. Beş iç seçim (yerel kayıt) P259 ile doğrulandı.
5. Temel sözlük (yerel kayıt), ekler (yerel kayıt) ve ID tablosu (yerel kayıt) karşılaştırıldı. P9, P10 ve P11 ek tablolarının boyut geçişleri kendi manifestleriyle denetlendi. P21 kilidi (yerel kayıt) 345.127 ID içinde ilk 345.095 ID’nin korunduğunu bildiriyor. Burada kullanılan tüm seçimler o aralıkta. Parça anahtarları ID’ye eşlendi ve yüzey baytları özgün yazımla karşılaştırıldı.
6. CALIB (yerel kayıt) ve DEV (yerel kayıt) seçimleri ayrıldı. P21 canlı DEV (yerel kayıt) kabulü yalnız DEV için kullanıldı. P148 inceleme taslağı (yerel kayıt) ve karşılaştırma (yerel kayıt) 3.13.9/1 ile eşleşiyor. P250–P255 kayıtlarında her iki sözcüğün yolu, çıkışı ve ID dizisi kontrol edildi. P250 üç sistemi karşılaştırıyor. Bu sonuçlar geliştirme kayıtlarıdır.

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
