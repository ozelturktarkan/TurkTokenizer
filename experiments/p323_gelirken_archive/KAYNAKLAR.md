# P323 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P322](../p322_giderken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 422 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | Beş hedef, ek diyalog kayıtları, karşılaştırmalar ve yakın çevre için 187 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | Beş etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 22 yazım, 123 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | P321 karşılaştırmaları, bir CALIB ve bir DEV kararı, P250 izi, BOUN ve IMST TRAIN içindeki üç sözcük. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| [Kartlar](desenler.json) | D390–D399 ve adresleri. |

## Yöntem

1. [P322 makbuzu](../p322_giderken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 422 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. Hedeflerin dışındaki dört özel adın P8 alanı soru işareti, P15 etiketi boş.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. Beş gelirken adresi P322 ile aynı. Diğer gruplar gelir, geliri, gelirleri, yaşlar ve çıkarken. Bir sonraki cümledeki yüklem ayrı adresiyle saklandı. Karakter aralıkları sıfır tabanlı ve bitiş hariç. HTML vurguları UTF-16 ile denetlendi.
3. P321 (yerel kayıt) dört gelir adresini karşılaştırmaya ayırmıştı. Bu adresler yeniden karar sayılmadı. P23 (yerel kayıt) incelemeleriyle 422 TRAIN adresinin kesişimi boş. P250 eşli kararları (yerel kayıt) içinde 1047. satırın 3.144.13/0 DEV konumu, metin ve anahtar üzerinden denetlendi.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 22 yazım kontrol edildi. Yalnızca çalışarak için P21 değişiklik dosyasının 4410. satırı kullanıldı. 123 fiziksel yolda kimliklerden çözülen yüzeyler karşılaştırıldı.
7. Sözlükte (yerel kayıt) 4678 çıkar, 4697 çıkmak, 8535 gelir, 8542 gelmek. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki grubu kullanıyor. P12 eşlemesinde (yerel kayıt) gelir, gel, çıkar ve çık için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini devralıyor.
8. İç değerlendirmede (yerel kayıt) tam eşleşme yok. CALIB (yerel kayıt) ve DEV (yerel kayıt) birer gelirken kaydı içeriyor. BOUN TRAIN (yerel kayıt) iki, IMST TRAIN (yerel kayıt) bir özgün yazım içeriyor. Aynı yazımın bileşenleri iki ayrı konum sayılmadı. Bunlar geliştirme karşılaştırmaları. Etiketler, puanlar ve P21 korundu. Kapalı TEST açılmadı.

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
