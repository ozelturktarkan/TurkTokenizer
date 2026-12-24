# P300 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P299](../p299_olayi_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | P15 TRAIN toplamı, olaylar ile başlayan adresler ve karşılaştırma aramaları. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P299’dan gelen 154 TRAIN konumu. Özgün yazılış, P15 etiketleri ve adayları, P21 adayları ve sayımlar. |
| Bağlam (yerel kayıt) | 160 TRAIN cümlesi ve bağlamda incelenen 22 sözcük kaydı. |
| TRAIN komşuları (yerel kayıt) | 16 bağlam konumu ve “onların” sonrasındaki iki karşılaştırma. |
| DEV komşuları (yerel kayıt) | İki cümlede dokuz sözcüğün kaydedilmiş yolları ve kabul kararları. |
| İnceleme (yerel kayıt) | 57 küçük ve altı büyük harfli TRAIN konumu. İki DEV hedefi ve “etkileşimleri” ayrıca kayıtlı. A belirtme, S üçüncü tekil iyelik, P üçüncü çoğul iyelik, U iyelikte açık sayı ayrımı. |
| Sözlük parçaları (yerel kayıt) | Dört ad yolu için parça dizileri, tam ve iç sayımlar. B, bağımsız çoğul parçası içermeyen üçüncü çoğul iyelik yolu. |
| Hizalama (yerel kayıt) ve seçimler (yerel kayıt) | 10 iç, dört CALIB ve yedi DEV konumu. Kaynak yolu, kayıtlı seçim, kullanılan parçalar ve önceki aşamalar. |
| Dış TRAIN (yerel kayıt) | 23 BOUN ve dört IMST konumu. Üç tam hedef BOUN içinde. |
| [Kartlar](desenler.json) | D160–D169. Aynı konum birden fazla karşılaştırmada yer alabilir. |

## Yöntem

1. [P299 makbuzu](../p299_olayi_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve kullanılan dökümler SHA-256 ile doğrulandı. Önceki 428 TRAIN konumundan Türkçe küçük harf ve NFC dönüşümüyle olaylar ile başlayanlar alındı. Devralınan surface alanı P299’un tekil hedefini anlatır. P300 sayımları özgün raw yazılışına göre yapıldı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda önek taraması 154 adres verdi. 63 tam hedefte özgün, P12 ve P15 etiketleri aynı. P23 (yerel kayıt) ile bu hedeflerin ortak adresi yok. Komşu cümleler aynı belgeden alındı. “Onların” ardından gelen, sonu -ları veya -leri olan, kaynakta çoğul ad etiketli örnekler karşılaştırma için ayrıldı.
3. P21 adayları (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar ile belge planı (yerel kayıt) P299 üzerinden denetlendi. Kilit (yerel kayıt) ile sözlük, temel ID listesi ve P9–P11 uzantıları doğrulandı. Kayıtlı seçimlerin parça kimlikleri ve yüzeyleri karşılaştırıldı.
4. Tamlayan, tamlanan, özne ve nesne ilişkileri ile yan eylem, sıralama ve terim sınırları cümle içinde okundu. Sözcük indisleri sıfırdan başlar. JSON başlangıçları Unicode karakterlerine, HTML vurguları UTF-16 birimlerine göre hesaplandı. Cümleler Türkçe küçük harfe çevrilip yalnız harf ve rakamlar tutularak da karşılaştırıldı. Ham metinle aynı sayılar elde edildi.
5. İç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt) ve canlı DEV (yerel kayıt) kayıtları kullanıldı. Dört iç hedef TRAIN içinde. Canlı kabul yalnız DEV için raporlandı. [Puan farkı](../early/P018/context_evidence_p18.py) seçilen yolun rakibine göre farkıdır. Bileşenlerin en yüksek rakipleri farklı olabildiğinden bileşen farkları toplanmadı. P250, P185 ile P248 ve P249’u da içeriyor. P251–P255 ve P259 kayıtları ayrı tutuldu.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) tanıkları P299 dökümündeki yazılışlara göre ayrıldı. Dış kayıtlar yalnız karşılaştırma amaçlıdır. Bu inceleme bağımsız başarım ölçümü değildir.
7. 154 TRAIN, 11 CALIB ve DEV, 27 dış TRAIN konumu P299’da vardı. 18 TRAIN ve dokuz DEV bağlam konumu eklendi. İç değerlendirme aynı TRAIN adreslerini kullandığı için yeniden sayılmadı. Kapalı TEST kullanılmadı.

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
