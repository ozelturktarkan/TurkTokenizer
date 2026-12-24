# P322 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P321](../p321_gider_cozumle_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 567 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 23 hedef, bağlantılar, karşılaştırmalar ve yakın çevre için 175 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 22 etiket önerisi ve bir açık yazım, sözcük adresleri ve öbek aralıkları. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 28 yazım, 113 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | P300 karşılaştırması, iki CALIB ve iki DEV kararı, BOUN ve IMST TRAIN içindeki 15 sözcük. |
| Aor ve While (yerel kayıt) | 723 konumun kaynak etiketi, geniş zamanlı seçeneği ve grubu. |
| [Kartlar](desenler.json) | D380–D389 ve bağlı adresler. |

## Yöntem

1. [P321 makbuzu](../p321_gider_cozumle_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 567 konumda P8, P12 ve P15 etiketi karşılaştırıldı. 1.6.406/12 Havisham’cığım için P8’de soru işareti, P15’te boş etiket var. Bu sözcük bir komşu.
2. P15 TRAIN (yerel kayıt) içinde 364.498 sözcük konumu Türkçe küçük harf ve NFC ile karşılaştırıldı. Giderken tam eşleşmeleri P321’in 23 adresiyle aynı. Karakter aralıkları sıfır tabanlı ve bitiş hariç. HTML vurguları UTF-16 olarak doğrulandı. -ken ile biten ve adaylarından en az biri Aor^DB+Adverb+While ile biten 723 satır ayrıca sınıflandı. Bunların tümüne yeni etiket verilmedi.
3. P300 (yerel kayıt) içinde 2.1.6106/2 olayları korunmuştu. Aynı cümlenin /8 sözcüğü P322’de yazım açısından açık. P23 (yerel kayıt) kararlarıyla 567 TRAIN adresinin kesişimi boş.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 28 yazım kontrol edildi. Bunlar P21 değişiklik dosyasına girmiyor. 113 fiziksel yolda parça kimliklerinden çözülen yüzeyler karşılaştırıldı. Giderirken karşılaştırması ayrı kaynak adreslerinden alındı.
7. Sözlükte (yerel kayıt) 8535 gelir, 8542 gelmek, 8709 gider, 8711 gidermek, 8744 gitmek ve 21692 sorun. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki grubu kullanıyor. P12 eşlemesinde (yerel kayıt) gider, git, gelir ve gel kökleri için ayrı şablon yok. P21 gözetimi (yerel kayıt) önceki referansın eşlemesini devralıyor.
8. İç değerlendirmede (yerel kayıt) tam eşleşme yok. CALIB (yerel kayıt) ve DEV (yerel kayıt) ikişer kayıt içeriyor. BOUN TRAIN (yerel kayıt) içindeki on aralık önceki gider bileşeni kayıtları ile eşleştirildi. IMST TRAIN (yerel kayıt) içinde beş ayrı giderken var. Bunlar geliştirme karşılaştırmaları. Etiketler, puanlar ve P21 korundu. Kapalı TEST açılmadı.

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
