# P291 · Kaynaklar ve doğrulama

[Sonuç](SONUC.md) · [D78–D85](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P290](../p290_yukumlu_archive/SONUC.md)

## Çıktılar

| Kayıt | Kapsam |
|---|---|
| İki tamlayan (yerel kayıt) | D77’deki iki adres, P259 seçimleri, altı yolun sözlük karşılıkları ve yükümlülüğün için iki aday. |
| Eğitim (yerel kayıt) | P15 ana TRAIN’de sorum ile başlayan 84 sözcük. 76 aile konumu ve sekiz karşılaştırma. |
| Kaynak çiftleri (yerel kayıt) | 76 konumun kaynak etiketi, P15’teki diğer çözümleme ve P21 arşivlerinde bulunan sorum + lu tanıkları. |
| Üç P260 kaydı (yerel kayıt) | Yeni yazılışlarda hedefi eksik üç iç konum. |
| Hizalama (yerel kayıt) | İç değerlendirmedeki 13 TRAIN adresi, CALIB’de yedi ve DEV’de altı adres. Son iki bölümün her birinde bir karşılaştırma var. |
| Dış etiketler (yerel kayıt) | BOUN ve IMST TRAIN’den 33 aile konumu ve iki kontrol. |
| [Kartlar](desenler.json) · [Desen kayıtları](DESENLER.md) | D78–D85’in 135 ayrı adresi. P290’daki yedi adres birleştirildi. 128 yeni arama satırı var. |

## Sayım ve eşleştirme

1. [Önceki makbuz](../p290_yukumlu_archive/receipt.json), [Desen kayıtları](DESENLER.md), aynı cümle (yerel kayıt), eğitim (yerel kayıt) ve iç seçim (yerel kayıt) önceki adreslerin dayanağı. Ana kaynakta cümle kimliğinden sonra sıfır tabanlı sözcük dizini, dış TRAIN’de @ sonrasında karakter başlangıcı kullanıldı. Arşivde vurgu başlangıcı tarayıcı için UTF-16 birimine dönüştürüldü.
2. P15 ana TRAIN (yerel kayıt) sözcüklerinde Türkçe küçük harfle sorum başlangıcı arandı. Ana aile sorumlu ile başlayan 76 konum. Büyük harfli yazılışlar özgün metinde korundu. Her kayıttaki etiketin özgün, P12 ve P15 sürümleri aynı. P21 tam sayımlarında (yerel kayıt) her tam yazılış için tek anahtar olduğu ve sıklığın eşleştiği denetlendi. Bu sayım bir adayın varlığını kanıtlamaz.
3. P15 adaylarındaki sorumlu+Noun ile sorum+Noun+A3sg+Pnon+Nom^DB+Adj+With karşılaştırıldı. Yalın biçimde adın varsayılan çekimi ile sıfat, yüklemde aynı fiil çekimi, -luk için aynı Ness ve devamı, ad çekiminde ise Noun+Zero sonrasındaki aynı çekim arandı. Yalnız kaynak aday listesinde aynen bulunan eşler yazıldı. Kaynak etiketleri korundu.
4. Belge planı (yerel kayıt) iç eğitim ve iç değerlendirmeyi ayırıyor. Açık kayıtlarının (yerel kayıt) 61 konumunda arama tamamlanmış ve neden ROOT_POS_GAP. Sonraki kurtarma listesinde (yerel kayıt) bu adresler yok. Üstveride (yerel kayıt) dört aile konumunda etiketin kendisi adaylar arasında. İç hizalama (yerel kayıt) ve P259 aynı 13 adres, kaynak yolu, erişim, aday sayısı ve seçimi veriyor.
5. Alternatif için sorum/NOUN başlangıcı, WITH ve sıralı işlem adları eşleştirildi. -luk için A_NESS, adlaşmada ZERO_NOUN arandı. 61 konumda en çok üç yakın yol, dört konumda üstveri, üç konumda P260 tam dökümü (yerel kayıt), kalan sekiz konumda P259 seçimi kullanıldı. Bulunamayan 26 karşılık için yeni analiz üretilmedi. Bir yazılışın adayı başka bir adrese taşınmadı.
6. Temel sözlük (yerel kayıt), ek sözlük (yerel kayıt) ve P260 kayıtları karşılaştırıldı. P260 envanterindeki her fiziksel parçanın anahtarı kilitli ID tablosunda (yerel kayıt) bulundu. Altı dizinin yüzey baytları aynı sözcüğü veriyor. A2 kabulü için bu dizilerden sonuç çıkarılmadı.
7. CALIB (yerel kayıt) ile DEV (yerel kayıt) ayrı tutuldu. Canlı DEV (yerel kayıt) kararları ve P250–P255 kayıtları adres, özgün biçim ve kaynak yoluyla bağlandı. P250 bir karşılaştırmadır. Yeni doğruluk ölçümü yapılmadı.
8. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde özgün biçim ve ilk parçanın lemması birlikte kontrol edildi. ins_113 ve ess_42 içinde çok parçalı sözcük başlığıyla alt satırlar tek yüzey sayıldı. news_1458 içindeki sorumluğu biçimi typo=yes işaretiyle tutuldu. P7 ve P55 örnekleri önceki arşivden geldi. Kaynaklar arasında bağımsızlık varsayılmadı. Bağlam notları ajan taslağıdır.

## Koşular

| Aşama | Ölçüm | Çıktılar |
|---|---|---|
| P250 | Sonuç (yerel kayıt) · [Özet](../p250_regression/runs/20261215T024930610319Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) · [Özet](../p251_scoped_pairs/runs/20261215T034803953856Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |
| P252 | Sonuç (yerel kayıt) · [Özet](../p252_agreement_gate/runs/20261215T041314634584Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p252_agreement_gate/runs/20261215T041314634584Z/receipt.json) |
| P253 | Sonuç (yerel kayıt) · [Özet](../p253_cok_context/runs/20261215T050239990404Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p253_cok_context/runs/20261215T050239990404Z/receipt.json) |
| P254 | Sonuç (yerel kayıt) · [Özet](../p254_cok_crossfit/runs/20261215T053740284876Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p254_cok_crossfit/runs/20261215T053740284876Z/receipt.json) |
| P255 | Sonuç (yerel kayıt) · [Özet](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/receipt.json) |
| P259 | Sonuç (yerel kayıt) · [Özet](../p259_unseen_forms/runs/20261215T091030921930Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p259_unseen_forms/runs/20261215T091030921930Z/receipt.json) |
| P260 | Sonuç (yerel kayıt) · [Özet](../p260_missing_paths/runs/20261215T094459542674Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p260_missing_paths/runs/20261215T094459542674Z/receipt.json) |

P21 kilidi (yerel kayıt) ve deney makbuzu (yerel kayıt) korundu. Yeni arşiv makbuzu kullanılan girdiler ile üretilen dosyaların SHA-256 özetlerini içerir.
