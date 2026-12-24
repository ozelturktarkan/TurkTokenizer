# P325 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P324](../p324_cikarken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 806 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 21 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 213 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 21 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 31 yazım, 91 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Üç iç kayıt, üç CALIB, üç DEV, P250 izleri ve UD TRAIN içinde on sözcük. |
| P259 (yerel kayıt) | İnşa, tesis ve seyahat öbeklerindeki üç hedefin özgün P259 kayıtlarıyla satır numaraları. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| [Kartlar](desenler.json) | D410–D419 ve adresleri. |

## Yöntem

1. [P324 makbuzu](../p324_cikarken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 806 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. Hedeflerin dışındaki üç konumun P8 alanı soru işareti, P15 etiketi boş.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. 21 ederken adresi P324 ile aynı. Eder, ederi, ederine, ederini, ederkenki, edilirken, ettirirken, etmezken, ediyorken ve okurken de tam sözcükle sorgulandı. Karşılaştırma kümeleri 61 eder veya Eder, dört edilirken ve on okurken veya Okurken konumu içeriyor. Eder grubunda sol ad eşlemesi yalnız bitişik sözcükle yapıldı. Karakter aralıkları sıfır tabanlı ve bitiş hariç. HTML vurguları UTF-16 ile denetlendi.
3. P322 (yerel kayıt) ve P324 (yerel kayıt) kararları 21 hedefle kesişmiyor. P23 (yerel kayıt) ve 806 TRAIN adresinin tek ortak konumu 3.109.31/1 yalının. Bu komşu sözcük 21 hedefin dışında. P250 eşli kararları (yerel kayıt) içinde 243, 789 ve 1739. satırlardaki DEV adresleri kontrol edildi. P259 içinde 7579, 13909 ve 19082. satırlar adres, metin ve anahtarla karşılaştırıldı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 31 yazım kontrol edildi. Sadece 3.208.13/23 açıkca için değişiklik dosyasının 981. satırı kullanıldı. Sıfır adaylı bu komşu yazım P326 hedeflerinden ayrı. 91 fiziksel yolda kimliklerden çözülen yüzeyler karşılaştırıldı.
7. Sözlükte (yerel kayıt) 6565 eder, 7313 et, 7347 etmek, 17932 okumak, 17937 okur. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki grubu kullanıyor. P12 eşlemesinde (yerel kayıt) eder, et, oku ve okur için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini devralıyor.
8. İç değerlendirmede (yerel kayıt) üç hedef var. CALIB (yerel kayıt) ve DEV (yerel kayıt) üçer ederken kaydı içeriyor. BOUN TRAIN (yerel kayıt) sekiz, IMST TRAIN (yerel kayıt) iki özgün yazım içeriyor. Aynı yazımın bileşenleri iki ayrı konum sayılmadı. Bunlar geliştirme karşılaştırmaları. Etiketler, puanlar ve P21 korundu. Kapalı TEST açılmadı.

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
