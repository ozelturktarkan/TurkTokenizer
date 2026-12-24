# P318 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P317](../p317_gunlukleri_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 123 TRAIN adresinin P8 satır numaraları, özgün yazımları ve seçenekleri. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | Hedefler, sağ ve sol bağlantılar, yakın çevre ve karşılaştırmalar için 42 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, tam ve iç sayımlar, boşluklar. |
| İnceleme (yerel kayıt) | Üç son sözcüğün kararı, üç Tanı önerisi, tek harf farkı ve iki fiziksel yol. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 20 yazım, 51 fiziksel yol, kural ve sözlük satırları. |
| Geçmiş (yerel kayıt) | Önceki inceleme adresleri, P23 kesişimi ve bir CALIB karşılaştırması. |
| Hizalamalar (yerel kayıt) | Tam tanı biçimi, günlük ve günlüğ başlangıçları. |
| [Kartlar](desenler.json) | D340–D349 ve ilgili konumlar. |

## Yöntem

1. [P317 makbuzu](../p317_gunlukleri_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzu (yerel kayıt) ile belgelerin TRAIN ayrımı doğrulandı. P8 TRAIN (yerel kayıt) satırlarının özgün yazımı, okuyucunun (yerel kayıt) kullandığı ikinci alan ve tekilleştirilmiş seçenekler P15 ile karşılaştırıldı. 123 konumda P8, P12 ve P15 kayıtları aynı kaynağı izliyor.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda NFC ve Türkçe küçük harf eşlemesiyle tanı, günlüğünü, kesmeli biçim ve uyarıları tarandı. 2.1 belgesinde sonu kesme ardından nı, ni, nu veya nü olan ve hemen sonrasında tıklatın bulunan örnekler ayrıca alındı. Ham cümleler değiştirilmedi. İndisler sıfırdan başlıyor, bitiş hariç. HTML vurguları UTF-16 olarak sınandı.
3. P316 (yerel kayıt) ile 11 kesmesiz günlüğünü, P317 (yerel kayıt) ile bir günlükleri konumu ortak. Önceki öneriler eklenmedi. P23 (yerel kayıt) kesişimi yalnız 3.346.16/18 uyarıları kaydı. Başlık kararlarıyla ilişkili değil. Arşivde 123 TRAIN ve bir CALIB konumu işlendi. Bunlardan 53 TRAIN adresi önceden vardı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) kontrol edildi. Karşılaştırma sözcüklerinden Seçenekleri’ni ve Önceki’ni için P21 değişiklik satırları kullanıldı. Kalan 18 yazım için önceki önbellek geçerli. [Kural](../early/P011/grammar_p11.py) özel ad okumasına büyük harf, kesmeli çözümlemeye PROPN kökü koşulu getiriyor. [Yüzey adaylarında](../early/P021/surface_candidates_p21.py) kesme konumu da sınanıyor. Her kimliğin yüzeyi ile sözcüğün yeniden birleşimi doğrulandı.
7. Sözlükte (yerel kayıt) 23005 tan, 23019 tanı, 23025 tanımak. Günlük adının 9163 ve sıfatının 27923 numaralı satırları büyük harfli biçimin iki fiziksel yolunda izlenebiliyor. P12 eşlemesinde (yerel kayıt) tan, tanı, gün ve günlük için ayrı şablon yok. Üstveri hazırlığı (yerel kayıt) ve boşluk denetimi (yerel kayıt) okundu. Tek anahtarlı örneğin kaynak anahtarı tam ve iç sayımla doğrulandı. Yerel modelin fiziksel yol seçtiği varsayılmadı.
8. İç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) hizalamalarında kesmeli son sözcükle tam eşleşme yok. Tanı için karşılaştırma olarak yalnız 3.116.14/5 CALIB kaydı bulundu. Kaynak ve eski model kararı birlikte saklandı. Bu bir geliştirme incelemesidir. Ölçüm tekrarlanmadı. Kapalı TEST açılmadı.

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
