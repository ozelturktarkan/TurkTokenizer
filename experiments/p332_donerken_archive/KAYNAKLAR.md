# P332 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P331](../p331_tutarken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 1.073 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 4 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 207 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 4 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 44 yazım, 134 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki dönerken ve batarken taraması. |
| P259 (yerel kayıt) | 1479. satırdaki iç değerlendirme kararı. |
| Yan karşılaştırmalar (yerel kayıt) | İki saraya, dört niteleyici döner, bağlamdaki giderken, P23 ve etiketsiz sözcük. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| [Kartlar](desenler.json) | D480–D489 ve adresleri. |

## Yöntem

1. [P331 makbuzu](../p331_tutarken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 1.073 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. Hedefler dışında 1.7.113/4, 1.6.15/9 ve 3.346.10/7 konumlarında P8 alanı soru işareti, P15 etiketi boş. P8 alanı original_gold ile karşılaştırıldı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. P331’deki dört hedefle bağlamlarını içeren 23 adres karşılaştırıldı. Dönerken için tam cümleler ve seçilmiş komşu kayıtlar kullanıldı. Batarken için iki yanda en fazla üçer sözcük ayrıldı. Saray, saraya, sarayda, sarayın, sorgudan, gerçekleştirip, görünce, iki Onu dizisi, döner ve sekiz dön- çekimi karşılaştırıldı. Karakter aralıkları sıfır tabanlı, bitiş hariç. HTML vurguları UTF-16 ile kontrol edildi.
3. P331 (yerel kayıt) ana incelemesiyle ortak adres yok. P322 (yerel kayıt) ile bir ortak adres var. 1.9.126/9 giderken yalnız karşılaştırma. P23 (yerel kayıt) ile 3.109.26/21 dönerler ve 3.363.3/4 aşçıları ortak. 68 ve 239 numaralı kayıtlar korundu. Dört hedefle kesişme yok. P250–P255 ve P259 makbuzları önceki arşiv üzerinden doğrulandı. Yeni karar koşusu yapılmadı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 44 yazım kontrol edildi. Dönecek, gerçekleştirip, görünce ve çevirdim için P21 değişiklik dosyasındaki 1685, 2083, 2288 ve 4998. satırlar kullanıldı. İlk kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 134 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) 2522 batar, 2543 batmak, 4644 çevirmek, 6248–6249 döner, 6254 dönmek, 8584–8585 gerçek, 8889 görmek, 17842 o, 20547 sara, 20558 saray, 21679 sorgu ve 33944 Saray. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki gruba bakıyor. P12 eşlemesinde (yerel kayıt) dön, döner, bat ve batar için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor.
8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtlarında dönerken yazımı için sırasıyla 1, 0, 0, 4 ve 1 tam eşleşme var. BOUN için iki parçalı yazım tek konum sayıldı. İç kayıt zaten TRAIN hedeflerinden biri. Kapalı TEST açılmadı.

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
