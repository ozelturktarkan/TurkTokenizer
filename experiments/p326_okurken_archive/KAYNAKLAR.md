# P326 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P325](../p325_ederken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 522 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 10 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 151 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 10 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 31 yazım, 128 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Bir iç kayıt, bir CALIB, dört UD TRAIN tam sözcüğü ve bir bileşen. |
| P259 (yerel kayıt) | 1.18.66/2 “Siz mektubumu okurken” kaydı ve satır numarası. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| [Kartlar](desenler.json) | D420–D429 ve adresleri. |

## Yöntem

1. [P325 makbuzu](../p325_ederken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 522 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. Hedeflerin dışındaki yedi konumun P8 alanı soru işareti, P15 etiketi boş.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. P325’teki 10 hedef ve bağlamla birlikte 62 adresin tümü karşılaştırıldı. Okur, okuru, okurlar, okurları, okurun, okurların, okunurken, okuyorken, okumazken, yerken, açıkca, açıkça, kenidinizi ve kendinizi tam sözcük olarak arandı. Meydan sonrasında oku ile başlayan sözcükler de alındı. Karakter aralıkları sıfır tabanlı, bitiş hariç. HTML vurguları UTF-16 ile kontrol edildi.
3. P322 (yerel kayıt) ve P325 (yerel kayıt) ana incelemeleri ile P326’nın 522 TRAIN adresi kesişmiyor. P23 (yerel kayıt) ile ortak adres yok. P259 birim dosyasındaki 803. satır iç hizalama ile adres, metin, seçilen anahtar ve kaynak anahtarı üzerinden karşılaştırıldı. P250–P255 makbuzları önceki arşivden doğrulandı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ile önbellek koduna (yerel kayıt) göre 32 yazım arandı. Pitch"ini için tam satır yok. Diğer 31 yazımda arama tamamlanmış. Açıkca, açıkça ve kızacak için P21 değişiklik dosyasının sırasıyla 981, 985 ve 3044. satırları kullanıldı. Eski kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 128 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) 16000 meydan, 17932 okumak, 17937 okur, 25945 ve 25946 yemek, 25976 yer. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki gruba bakıyor. P12 eşlemesinde (yerel kayıt) oku, okur, ye ve yer için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor.
8. İç değerlendirmede (yerel kayıt) ve CALIB (yerel kayıt) içinde birer kayıt var. DEV (yerel kayıt) içinde tam eşleşme yok. BOUN TRAIN (yerel kayıt) üç, IMST TRAIN (yerel kayıt) bir tam okurken içeriyor. IMST’nin 7693. satırındaki bileşen, 7691. satırdaki okurkenki sözcüğünün içinde. Satır ve tam sözcük sayımları ayrı. Kapalı TEST açılmadı.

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
