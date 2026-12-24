# P320 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P319](../p319_uyarilari_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 485 TRAIN adresinin P8 satırları, özgün yazımları, etiket alanları ve seçenekleri. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 33 hedef, bağlı sözcükler, karşılaştırmalar ve sonraki inceleme için 189 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 aday üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 33 konuma ait kaynak ve öneri, öbek aralıkları, son ekler, dört doğrudan ad yolu ve karşılaştırmalar. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 49 yazım, 270 fiziksel yol, sözlük ve kural satırları. |
| Geçmiş (yerel kayıt) | P300, P316 ve P319 kesişimleri, P23 inceleme 232, iki iç değerlendirme kararı ile DEV ve BOUN karşılaştırmaları. |
| Hizalamalar (yerel kayıt) | hata ile başlayan yazımlar ve hataları ile tam eşleşmeler. |
| [Kartlar](desenler.json) | D360–D369 ve her karta bağlı konumlar. |

## Yöntem

1. [P319 makbuzu](../p319_uyarilari_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve önceki satırlar (yerel kayıt) denetlendi. Veri makbuzundan (yerel kayıt) TRAIN belgeleri ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) dosyasının ikinci alanı ve tekilleştirilmiş seçenekleri okuyucuyla (yerel kayıt) aynı şekilde yorumlandı. 485 konumda P8, P12 ve P15 kayıtları karşılaştırıldı. 2.1.511/4 G/Ç için P8 alanı soru işareti, P15 etiketi boş. Hedeflerden hiçbirinde bu eksik yok.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda Türkçe küçük harf ve NFC eşlemesiyle hata başlangıcı ile 246, hatalar başlangıcı ile 61, hataları tam biçimi ile 33 eşleşme saptandı. İlk sayı yalnız yüzey taraması. 33 konumun tümü [P319](../p319_uyarilari_archive/summary.json) listesindeki adreslerle ve özgün etiketleriyle karşılaştırıldı. Metinler değiştirilmedi. Karakter aralıkları sıfırdan başlıyor, son değer hariç. HTML vurguları UTF-16 ile denetlendi.
3. P300 (yerel kayıt) ile 2.1.3247/2, P316 (yerel kayıt) ile 2.1.2928/15, P319 (yerel kayıt) ile 2.1.2928/12 ortak. P23 kuyruğu (yerel kayıt) ve karar dosyasındaki (yerel kayıt) tek bağlam kesişimi 3.346.18/10 yönetmiş, inceleme 232. Sözcük dizisinin özeti ve kuyruk satırı doğrulandı. 33 hedef arasında P23 kararı yok.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 49 yazımdan altısında P21 değişiklik satırları kullanıldı. Bunlar giderebileceksiniz, gideremeyeceksiniz, kaydedecek, tekrarlamayacağını, Çakışmaları ve çakışmaları. İki hedef yazımı dahil 43 yazım önceki önbellekte doğrulandı. 270 fiziksel yolun kimliklerinden üretilen yüzeyler sözcüklerle karşılaştırıldı.
7. Sözlükte (yerel kayıt) 2395 başarı, 4308 çakışmak, 4993 çözüm, 4994 çözümlemek, 8709 gider, 8711 gidermek ve 9642 hata. P12 eşlemesinde (yerel kayıt) ilgili kökler için ayrıca şablon bulunmadı. [Büyük harf kuralı](../early/P011/grammar_p11.py), [P21 kuralı](../early/P021/grammar_p21.py), üstveri (yerel kayıt) ve boşluk denetimi (yerel kayıt) izleri kanıt dosyasında.
8. İç değerlendirmede (yerel kayıt) iki hedef adresi var. DEV (yerel kayıt) 3.59.12/9 ve BOUN TRAIN (yerel kayıt) pop_1791 sözcük 4 ek karşılaştırmalar. CALIB (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde tam eşleşme yok. İç değerlendirme TRAIN içinde, DEV geliştirme verisi. Bu arşiv incelemesinde etiketlere, puanlara ve P21’e dokunulmadı. Kapalı TEST açılmadı.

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
