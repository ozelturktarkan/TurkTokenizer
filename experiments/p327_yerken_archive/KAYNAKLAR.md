# P327 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P326](../p326_okurken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 764 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 7 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 292 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 7 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 34 yazım, 132 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki yerken, düşünürken taraması. |
| Komşular (yerel kayıt) | Dilimi ve dilimleri için kaynakla karşılaştırılacak iki ayrı aday. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| [Kartlar](desenler.json) | D430–D439 ve adresleri. |

## Yöntem

1. [P326 makbuzu](../p326_okurken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 764 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. Hedefler dışında 3.298.133/4 konumunun P8 alanı soru işareti, P15 etiketi boş.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. P326’daki yedi hedef ve bağlamla birlikte 48 adresin tümü karşılaştırıldı. Yerken, düşünürken, yer, içerken, yiyorken, yenirken, yemezken, yiyerek, yiyen ve yiyordu tam sözcük olarak arandı. Yerken için bütün cümle ve seçilmiş komşu kayıtlar, düşünürken için en fazla üçer yakın sözcük ayrıldı. Karakter aralıkları sıfır tabanlı, bitiş hariç. HTML vurguları UTF-16 ile kontrol edildi.
3. P322 (yerel kayıt) ve P326 (yerel kayıt) ana incelemeleriyle yedi hedef arasında ortak adres yok. 764 TRAIN adresinin birinde P322 kararı var. Bu, kahvaltı örneğinden önceki 1.5.228/6 giderken. P23 (yerel kayıt) ile ortak adres yok. P250–P255 ve P259 makbuzları önceki arşiv üzerinden doğrulandı. Yeni karar koşusu yapılmadı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 34 yazım kontrol edildi. İçerim, içerken ve yavaşça için P21 değişiklik dosyasının sırasıyla 2680, 2699 ve 3924. satırları kullanıldı. İlk kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 132 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) 5828 dil, 5842 dilim, 6468 düşünmek, 6471 düşünür, 10580 içmek, 25945 ve 25946 yemek, 25976 yer. [Kaynak dönüştürücü](../early/P011/morphology_p11.py) Aor ve AorPart olaylarını ayırıyor. While için önceki gruba bakıyor. P12 eşlemesinde (yerel kayıt) ye, yer, düşün, düşünür, iç ve yap için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor.
8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtlarında yerken tam sözcüğü bulunmadı. Düşünürken için yalnız sonraki incelemeye ayrılan adres bilgileri saklandı. Kapalı TEST açılmadı.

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
