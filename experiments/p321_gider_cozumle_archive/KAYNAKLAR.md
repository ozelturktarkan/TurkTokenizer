# P321 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P320](../p320_hatalari_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 677 TRAIN adresinin P8 satırları, özgün yazımları, etiket alanları ve seçenekleri. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 28 hedef, bağlı sözcükler, karşılaştırmalar ve sonraki inceleme için 348 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 aday üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 28 konumun kaynak ve öneri yolları, öbek aralıkları, yinelenen metinler ve açık karar. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 24 yazım, 173 fiziksel yol, sözlük ve kural satırları. |
| Geçmiş (yerel kayıt) | P320’de iki nesne kararı, P23 kesişimi, üç CALIB ve DEV kaydı, 22 UD karşılaştırması. |
| Hizalamalar (yerel kayıt) | gider ve çözümle başlangıçları, tam eşleşmeler, UD aralıkları ve özgün cümleler. |
| [Kartlar](desenler.json) | D370–D379 ve her karta bağlı konumlar. |

## Yöntem

1. [P320 makbuzu](../p320_hatalari_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve önceki satırlar (yerel kayıt) denetlendi. Veri makbuzundan (yerel kayıt) TRAIN belgeleri ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) dosyasının ikinci alanı ve tekilleştirilmiş seçenekleri okuyucuyla (yerel kayıt) aynı şekilde yorumlandı. 677 konumda P8, P12 ve P15 kayıtları karşılaştırıldı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 sözcük konumu NFC ve Türkçe küçük harf eşlemesiyle tarandı. Gider ve çözümle başlangıçlarına uyan 210 konumdan 28’i tam eşleşme. Adresleri, yazımları ve kaynak etiketleri [P320](../p320_hatalari_archive/summary.json) ile karşılaştırıldı. Gibi öncesinde kaynakta Aor veya AorPart taşıyan 36 konum ve Çöz ile Çöz’ü karşılaştırmaları ayrıca alındı. Karakter aralıkları sıfır tabanlı, bitiş hariç. HTML vurguları UTF-16 olarak doğrulandı.
3. P320 incelemesinde (yerel kayıt) aynı iki başlığın 2.1.3158/2 ve 2.1.3163/2 konumlarında Hataları için belirtme önerilmişti. P321 iki /3 konumunu inceliyor. P23 (yerel kayıt) kararlarıyla 677 TRAIN adresinin kesişimi boş.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek (yerel kayıt) üzerinden 24 yazım kontrol edildi. Bunların hiçbiri P21 değişiklik dosyasına girmiyor. 173 fiziksel yolun kimliklerindeki yüzeyler yazımla karşılaştırıldı. 3.152.85/95 gidersiniz. ham yazımında sona bitişik nokta var. P21 PROJECTED_WORD kaydında gidersiniz kullanılmış. Bu ayrı örnek 28 hedef arasında yok.
7. Sözlükte (yerel kayıt) 4990 çözmek, 4993 çözüm, 4994 çözümlemek, 8709 gider, 8711 gidermek, 8744 gitmek. P12 eşlemesinde (yerel kayıt) gider, git, çözüm, çözümle ve çöz kökleri için ayrı şablon yok. [Kural](../early/P011/grammar_p11.py), üstveri (yerel kayıt) ve boşluk denetimi (yerel kayıt) izleri kanıt dosyasında.
8. İç değerlendirme (yerel kayıt) tam eşleşme taşımıyor. CALIB (yerel kayıt) iki, DEV (yerel kayıt) bir eşleşme veriyor. BOUN TRAIN (yerel kayıt) içinde gider yazılı 20 satırın 14’ü başka bir yazımın bileşeni. IMST TRAIN (yerel kayıt) içindeki iki kullanım ayrı sözcük. Çok sözcüklü satır aralığı, kök ve yüzey birlikte saklandı. Bu örnekler geliştirme amaçlı. Eğitim ve ölçüm yapılmadı. Kapalı TEST açılmadı.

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
