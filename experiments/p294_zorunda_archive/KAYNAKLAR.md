# P294 · Kaynak ve doğrulama kaydı

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P293](../p293_zorunluluk_archive/SONUC.md)

## Dökümler

| Kayıt | Kapsam |
|---|---|
| Ana TRAIN (yerel kayıt) | 89 hedef konumu. P15 etiketleri ve kaynak adayları, P21 aday anahtarları, varsa P259 iç seçimleri. |
| Sol sözcükler (yerel kayıt) · Sağ sözcükler (yerel kayıt) | 89 eylem adı, ek yüklem çekimi taşımayan 67 hedefin 66 ayrı sağ komşusu. Kalan bir konumda nokta hedefe bitişik. |
| Hizalama (yerel kayıt) | 14 iç değerlendirme, 11 CALIB ve 14 DEV konumunda erişim, kaynak, seçim ve sol sözcüğün hizalaması. DEV için kabul ve karşılaştırma kayıtları da var. |
| Görülme (yerel kayıt) | İlgili eğitim tablosunda tam yazılış sıklığı, tanık adresleri ve aynı işlem dizisini taşıyan kökler. |
| Dış TRAIN (yerel kayıt) | 22 BOUN ve 10 IMST yüzeyi, önceki sözcük, alt parçalar ve üst sözcük. |
| Kaynak geçmişi (yerel kayıt) · Komşu önerileri (yerel kayıt) | P20 nokta ayrımı, P23 temsil belirsizliği, “kalayım”, “yemek” ve “yüzleşmek” için ayrı kayıtlar. |
| [Kartlar](desenler.json) · [Desen kayıtları](DESENLER.md) | 89 hedef, 89 sol sözcük, 66 sağ sözcük, 25 CALIB ve DEV hedefi, 32 dış tanık, altı ek bağlam sözcüğü ve üç P55 tanığı. Toplam 310 adres. |

## Yöntem

1. [P293 makbuzu](../p293_zorunluluk_archive/receipt.json) ve aile sınırı (yerel kayıt) üzerinden devam edildi. P15 ve P259’daki 3.50.73/10 adresi önceki kayıtla karşılaştırıldı. İç değerlendirmedeki 14 konum ana TRAIN (yerel kayıt) içinde. Cümle kimliğinden sonra sıfır tabanlı sözcük dizini kullanıldı.
2. Türkçe küçük harfle “zorunda” başlangıcı arandı. Ham 10 yazılışın sayısı P293 ile aynı. İlk etiket, P12 ve P15 alanları eşit. P20 sınır muhasebesi (yerel kayıt) 3.22.33/4 içinde tek sözcük çekirdeğini doğruluyor. Kaynak “zorunda.” iken P21 üstverisi (yerel kayıt) “zorunda” veriyor. Bu nedenle hizalamada dokuz yazılış var. “Zorunlu” ailesi bu sayıma girmiyor.
3. Dört adayın tür ve sıralı işlem adları her adreste karşılaştırıldı. Zor/ADJ + ZERO_NOUN veya zor/NOUN başlangıcını iki farklı iyelik seçeneği izliyor. Kaynak anahtarının tamamı adaylar içinde. İlk açıklar (yerel kayıt) ile kurtarma (yerel kayıt) listelerinde aileden konum yok. P23 incelemesi (yerel kayıt) 49. kayıtta temsili açık bırakmış.
4. Belge planı (yerel kayıt) üzerinden 75 iç eğitim ve 14 iç değerlendirme konumu ayrıldı. İç seçimler (yerel kayıt) için iç frekanslar (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) için tam frekanslar (yerel kayıt) kullanıldı. Yazılış sıklığı, hizalanmış sözcüğün ilgili tablodaki sayısı. Her sayı aynı bölümdeki TRAIN tanıklarıyla karşılaştırıldı. Desen karşılaştırmasında yalnız kökün yazısı dışarıda kaldı. Başlangıç türü, bütün işlem dizisi ve son tür eşit tutuldu.
5. P21 kilidi (yerel kayıt) ve sözlük (yerel kayıt) ile P9–P11 ek tabloları kontrol edildi. 39 kayıtlı seçimde fiziksel parça anahtarları sözlük ID’lerine bağlandı ve baytlarından özgün sözcüğe dönüldü. Canlı DEV (yerel kayıt) kabulü ile P250–P255 çıkışları ayrı doğrulandı. P250 üç sistemi karşılaştırıyor. A2 kabulü CALIB seçiminden türetilmedi.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde çok parçalı sözcüklerin üst yüzeyi bir kez sayıldı. Sayımda ilk parçanın lemma ve türü gösterildi. Önceki kaynak sözcük ile ham metnin sol tarafı birlikte denetlendi. Dış adreslerde @ sonrasındaki sayı sıfır tabanlı karakter başlangıcıdır. Tarayıcı vurguları UTF-16 birimleridir. P55’ten gelen üç ajan tanığı ayrı tutuldu.
7. Sağ taraf sayımında P15 kaynak etiketinin ilk kökü esas alındı. “Kalayım” için fiil okuması P15 adaylarından ve P21 üstverisinden doğrulandı. Bir seçim puanı atanmadı. Öneri kaynakta uygulanmadı.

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
