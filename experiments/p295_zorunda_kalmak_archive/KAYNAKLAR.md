# P295 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P294](../p294_zorunda_archive/SONUC.md)

## Çıktılar

| Döküm | Kapsam |
|---|---|
| Kaynak (yerel kayıt) | Ana TRAIN’de 107 ayrı adres. Özgün satırlar, etiketler, adaylar ve ilişkili bağlamlar. Bir adres birden fazla gruba girebilir. |
| Bağlam (yerel kayıt) | İki belgedeki bağlam cümleleri ile P15’te +Opt+A1sg ile biten 82 etiketin adresi. |
| Adaylar (yerel kayıt) | Konum bazında P21 üstverisi, açık kaydı veya tek tam sıklık anahtarı. |
| Öneriler (yerel kayıt) | Üç istek kipi, ayrı bir emir önerisi, kaynak ve aday anahtarları, sıklıklar ve temel sözlük satırları. |
| Sözlük parçaları (yerel kayıt) | Üç yazılış için kaynak ve fiil seçeneklerinin sabit ID ve yüzey karşılaştırması. |
| Hizalama (yerel kayıt) | Sekiz iç, beş CALIB, altı DEV kal- konumu. Yalnız DEV’de canlı kabul ve sonraki karşılaştırmalar. |
| Dış etiketler (yerel kayıt) | BOUN ve IMST TRAIN’de 16 sağ sözcük ve eylem adı bağlamı. |
| [Kartlar](desenler.json) · [Desen kayıtları](DESENLER.md) | P294 arşivine 87 ayrı adres ve on kart eklendi. |

## Sayımın dayanakları

1. [P294 makbuzu](../p294_zorunda_archive/receipt.json) ile sağ komşular (yerel kayıt), hedefler (yerel kayıt), önceki öneriler (yerel kayıt) ve hizalama (yerel kayıt) bağlandı. Ana kaynak adresi cümle kimliği ve sıfır tabanlı sözcük dizini. Dış TRAIN’de @ sonrasındaki sayı sıfır tabanlı karakter başlangıcı. Arşivdeki vurgular UTF-16 biriminde.
2. P15 TRAIN (yerel kayıt) içinde bir önceki sözcüğü “zorunda” olan ve kal ile başlayan adresler P294’teki 42 fiil ile 3.182.19/7’nin birleşimine eşit. 42 kaydın 33’ü P15’te çekimli, beşi ortaç, dördü eylem adı çözümlemesi taşıyor. “Kalmadan” için sayım P15’in Inf2 etiketine dayalı. 694 kal fiili ve 82 istek kipi sayımları etiket üzerinden, 12 “kalmak” ve 29 “para kazan…” sayımları sözcük biçiminden yapıldı. “Kalmak” yalnız küçük harfli tam yazılışı, “para kazan…” ise hemen önceki sözcüğü para olan ve kazan ile başlayan biçimleri kapsıyor.
3. Belge planı (yerel kayıt), iç sıklıklar (yerel kayıt) ve tam sıklıklar (yerel kayıt) karşılaştırıldı. Üç istek kipi konumu P21 üstverisinde (yerel kayıt) doğrudan sözcük eşleşmesi taşıyor. Kaynak ve öneri kendi aday kümelerinde tek tek denetlendi. “Sokun” ile “kalaya” için açık kayıtları (yerel kayıt) ve sonraki kurtarma listesi (yerel kayıt) kontrol edildi. P23 incelemesi (yerel kayıt) üç istek kipi konumu için doğrulama kaynağı olarak kullanılmadı.
4. Temel sözlük (yerel kayıt) ve ID tablosundaki (yerel kayıt) parça anahtarlarıyla üç sözcükte iki alternatif karşılaştırıldı. Kök türü, işlem sırası ve birleşen yüzey baytları eşleştirildi. Bu diziler önerileri açıklamak için statik sözlük karşılıklarıdır. 19 kayıtlı seçimde ise fiziksel parça anahtarları doğrudan iç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) hizalamalarından geldi. P9–P11 ek tablolarının boyut geçişleri ve P21 kilidi (yerel kayıt) kontrol edildi.
5. P259 iç kaydı sekiz adreste karşılaştırıldı. P21 canlı DEV (yerel kayıt) anahtar ve kabul geçmişi yalnız DEV bölümünde kullanıldı. P250’deki P185, P248, P249 karşılaştırmaları ve P251–P255 çıkışlarında altı DEV kal- konumu anahtar, rota ve ID düzeyinde eşleşti. A2 kabulü CALIB veya P259 seçimlerinden çıkarılmadı.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde P294’te ayrılmış 32 “zorunda” tanığının hemen sağındaki yüzeyler incelendi. Çok parçalı sözcük başlıklarında alt parçalar atlanarak sonraki yüzey okundu. “Kal” başlangıcı ve ham cümledeki konum doğrulandı. Aynı kaynaklarda “kalayım” ve “kazanayım” yazılışları ayrıca arandı. Kaynaklar arasında bağımsızlık varsayılmadı.
7. P295 kartlarında ana TRAIN’den 107 adres, CALIB ve DEV’den 11 kal- adresi ile altı DEV sol komşusu, 16 dış kal- adresi ve dış örnekleri karşılaştıran dört sözcük bulunuyor. Sekiz iç değerlendirme adresi ana TRAIN’de mevcut. Bağlam dökümündeki 82 istek kipi etiketi ayrıca arama satırı olarak eklenmedi.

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
