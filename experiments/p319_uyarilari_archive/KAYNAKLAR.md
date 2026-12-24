# P319 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P318](../p318_tani_gunlugu_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 411 TRAIN adresinin P8 satırları, özgün yazımları, etiket alanları ve seçenekleri. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | Beş hedef, bağlı sözcükler, karşılaştırmalar ve sonraki inceleme için 103 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 aday üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | Beş konuma ait kaynak ve öneri, öbek aralıkları, son ekler, dört doğrudan ad yolu ve karşılaştırmalar. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 32 yazım, 192 fiziksel yol, sözlük ve kural satırları. |
| Geçmiş (yerel kayıt) | P316–P318 kesişimleri, P23 inceleme 230 ve aynı cümledeki 229, iki iç değerlendirme kararı ile CALIB karşılaştırması. |
| Hizalamalar (yerel kayıt) | uyarı ile başlayan yazımlar ve uyarıları ile tam eşleşmeler. |
| [Kartlar](desenler.json) | D350–D359 ve her karta bağlı konumlar. |

## Yöntem

1. [P318 makbuzu](../p318_tani_gunlugu_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve önceki satırlar (yerel kayıt) denetlendi. Veri makbuzundan (yerel kayıt) TRAIN belgeleri ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) dosyasının ikinci alanı ve tekilleştirilmiş seçenekleri okuyucuyla (yerel kayıt) aynı şekilde yorumlandı. 411 konumda P8, P12 ve P15 kayıtları karşılaştırıldı. 2.1.511/4 G/Ç için P8 alanı soru işareti, P15 etiketi boş. Hedeflerden hiçbirinde bu eksik yok.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda Türkçe küçük harf ve NFC eşlemesiyle uyarı başlangıcı, uyarıları ve hataları tam biçimleri ile dikkate ardından al ile başlayan sözcükler incelendi. Özgün yazım korundu. Adreslerde sözcük sırası, öbeklerde karakter sırası sıfırdan başlıyor. Aralığın sonu hariç. Arşivde UTF-16 vurguları ayrıca denetlendi.
3. P316 (yerel kayıt) ile 2.1.2928/15 ve P317 (yerel kayıt) ile 2.1.5941/14 ortak. P23 kuyruğu (yerel kayıt) ve karar dosyası (yerel kayıt) içinde 3.346.16/18 inceleme 230. Sözcük dizisinin özeti, ilk aday, kaynak ve kabul bilgisi karşılaştırıldı. Aynı cümledeki 3.346.16/1 güvenleri için 229 numaralı incelemede belirsizlik çözülmemiş. Önceki kararlar bu aşamaya yeni öneri olarak eklenmedi.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 32 yazımdan cevabını için 1479 numaralı P21 değişiklik satırı, kalan 31 yazım için önceki önbellek kullanıldı. Parça kimliklerinden çözülen yüzeyler birleştirilerek özgün yazımla karşılaştırıldı.
7. Sözlükte (yerel kayıt) 9642 hata, 24841 uyarı ve 24846 uyarmak. P12 eşlemesinde (yerel kayıt) uyarı, uyar ve hata için ayrı şablon bulunmadı. [Kural](../early/P021/grammar_p21.py), üstveri (yerel kayıt) ve boşluk denetimi (yerel kayıt) izleri kanıt dosyasında. Beş hedefte de hem iyelik hem belirtme yolu var.
8. İç değerlendirme (yerel kayıt) ve CALIB (yerel kayıt) kayıtlarında uyarıları ile sırasıyla iki ve bir tam eşleşme var. DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde tam eşleşme yok. İç değerlendirmedeki adresler zaten TRAIN kapsamında. CALIB kaydı ayrı, puanlar ve etiketler korundu. Kapalı TEST açılmadı.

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
