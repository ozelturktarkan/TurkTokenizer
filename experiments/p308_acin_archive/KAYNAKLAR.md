# P308 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P307](../p307_acma_ac_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | Hedefler, sol komşular, araç adları ve karşılaştırmalar. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 259 TRAIN adresi, kaynak etiketleri, P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 24 cümle, üç yüklem, araç adının sınırları ve etiket önerisi. |
| Tam adaylar (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | İki özgün önbellek kaydı, beşer adayın anahtarları ve sözlük parçaları. |
| Hizalama taraması (yerel kayıt) ve dış TRAIN (yerel kayıt) | P307’den doğrulanan kapsam ve iki emir karşılaştırması. |
| [Kartlar](desenler.json) | D240–D249 ve adresler. |

## Yöntem

1. [P307 makbuzu](../p307_acma_ac_archive/receipt.json), D238 adresleri ve kayıtlı dökümler doğrulandı. P15 TRAIN (yerel kayıt) içinde 364.498 konumdan Türkçe küçük harf ve NFC ile eşleşen 85 yazılışın tümü 2.1 belgesinde. Hedeflerin çevresinde beş önceki ve beş sonraki satır saklandı. Örtüşenler birleştirildi. JSON içinde sıfır tabanlı karakter aralıklarında bitiş hariç. HTML vurguları UTF-16 birimleriyle doğrulandı.
2. Belgedeki 6.764 satırın son işareti ayrı nokta olan ve önünde en az bir sözcük bulunan 6.540 satırı küçük harfle gruplandı. Noktadan önceki sözcüğü farklı harf biçimleriyle geçen ve en az bir üyesi +Imp+A2pl ile biten kaynak etiketine sahip tek grup bu üç satır. Diğer 82 konumun özgün cümle ve P21 bağlam imzası sayıları ayrıca saklandı. Sol komşuya ilişkin sayım kaynakta +Acc ile biten etiketlere dayanıyor.
3. Düzenleyicisi ailesi için kesmeden önceki yazılışın tamamı ve hemen önceki üç sözcük incelendi. 42 konumdan onunda “Grup İlkesi Nesne” dizisi var. 31 belirtme konumunun sağ komşuları da dahil edildi. Adresle tekilleştirilmiş 259 ana TRAIN konumu P23 (yerel kayıt) ile kesişmiyor.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Boşluk kaydı (yerel kayıt) ROOT_POS_GAP durumunda ilk üç yolu saklıyor. P21 yükleyicisi (yerel kayıt) ile [kural](../early/P021/grammar_p21.py) incelendi. İki biçim de değişiklik kapsamının dışında ve değişiklik dosyasında yok. Eğitim önbelleğinin 2484. ve 19462. satırları alındı. Büyük harfli ilk üç yol P21 boşluk kaydıyla parçalar dahil eşleşti. Küçük harfli beş anahtar 84 konumun aday üstverisiyle doğrulandı. Kimlikler sözlükten kontrol edildi. Yeni aday üretimi veya model puanlaması yapılmadı.
7. P307’nin hizalama kapsamı (yerel kayıt) ve kayıtları (yerel kayıt) açın biçimini kapsıyor. İç değerlendirme, CALIB ve DEV içinde açın eşleşmesi yok. BOUN TRAIN (yerel kayıt) ile IMST TRAIN (yerel kayıt) içindeki iki karşılaştırmanın özgün satırları doğrulandı. Kapalı TEST açılmadı. Eski koşuların makbuzları önceki arşiv bağlantıları için korundu.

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
