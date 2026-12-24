# P299 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P298](../p298_duydun_duysa_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Kaynak (yerel kayıt) | 428 P15 TRAIN konumu. Özgün cümle, sözcük, etiket, adaylar ve iki yönde en çok dört komşu. |
| Bağlam (yerel kayıt) | Tekil hedeflerin cümleleri ve aynı belgedeki bitişik TRAIN satırları. Sözcükler basit boşlukla birleştirildi. |
| Adaylar (yerel kayıt) | 428 adresin P21 aday bilgileri, kaynak anahtarı, belge grubu ve frekans kayıtları. |
| İnceleme (yerel kayıt) | 39 küçük ve 24 büyük harfli adres. Dört ayrı CALIB ve DEV yorumu. A belirtme, P iyelik veya tamlama. Eski öneri, tekrar ve ek dikkat gerektiren yönergeler ayrı alanlarda. |
| Sözlük parçaları (yerel kayıt) | Dört kanonik yol ve küçük harfli fiziksel parçalar. Her yolun tam ve iç sayımları. |
| Hizalama (yerel kayıt) ve seçimler (yerel kayıt) | Aynı 77 adres için kaynak, karar, parçalar, P259, canlı DEV ve kayıtlı çıktı yolları. |
| Dış TRAIN (yerel kayıt) | 57 BOUN ve 35 IMST tanığı. Özgün satır, alt birimler, sözcük ve cümle içi adres. |
| [Kartlar](desenler.json) | D150–D159. Kartlar farklı karşılaştırmalarda aynı sözcüğe işaret edebilir. |

## Yöntem

1. [P298 makbuzu](../p298_duydun_duysa_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve iki nesne önerisi (yerel kayıt) kontrol edildi. P296 olayım notları (yerel kayıt) P297 ve P298 makbuz zincirinden doğrulandı. İki eski öneri aynı TRAIN adresinde korundu.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda olay ile başlayan yüzey, bağımsız olayı parçası veya olay köklü kaynak ya da aday arandı. Karşılaştırma için NFC ve Türkçe I / İ dönüşümü kullanıldı. Kesme işaretini kaldırma yalnız varyant taramasında uygulandı. Sayım ham yazılışa göre yapıldı. Hedeflerdeki 63 konumun P15, özgün ve P12 etiketleri aynı. P23 (yerel kayıt) ile ailede ortak adres yok.
3. P21 aday kayıtları (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adreslerle birleştirildi. 428 konumun tümünde aday listesi var. Olay/NOUN etiketi ile ol/VERB + VN_AY türetimi ayrı tutuldu. P15’te 24 büyük harfli hedefte özel ad adayı var. Kaynak ve P21 adayları özel ad taşımıyor.
4. Kilit (yerel kayıt) ile sözlük, temel ID listesi ve P9–P11 uzantıları doğrulandı. Sözlükteki aday parça dizileri kök, olay türleri ve yüzey üzerinden denetlendi. Bu denetim seçim üretmedi. Kayıtlı seçimlerde parça kimlikleri ve ham yüzey karşılaştırıldı.
5. Cümlelerin özne, fiil, yan eylem, tamlama, sıralama ve komut içi görevleri bağlamdan okundu. Ana cümle adresi ve sıfır tabanlı sözcük indisi korunuyor. JSON konumları Python karakter dizinini, arşiv vurguları UTF-16 başlangıcını taşıyor. Tekrar karşılaştırması Türkçe küçük harfe çevrilmiş cümlede yalnız harf ve rakamlarla yapıldı. 3.217.70 ve 3.217.212 metinleri ham durumda da aynı. 2.1.3047’de küçük ve büyük harfli iki sözcük tek metinde iki ayrı adres olarak tutuldu.
6. İç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) kayıtları yüzey, kaynak veya seçilen yol üzerinden tarandı. 38 iç konum TRAIN’in alt kümesi. Canlı kararlar (yerel kayıt) yalnız DEV kabulü için kullanıldı. P250 eşleştirmesi P185, P248 ve P249 verilerini taşıyor. P251–P255 ayrı. P259 için mevcut iç birimler kullanıldı. [Puan farkı tanımında](../early/P018/context_evidence_p18.py) en yüksek rakip her bileşende değişebildiğinden dört adaylı konumlarda farklar toplanmadı.
7. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde aynı yüzey taraması ve olay kökü arandı. Çok parçalı sözcükler tek adres olarak alındı. Dış döküm yazım ailesidir. 92 adresin hepsi olay/NOUN etiketi taşımıyor. İncelenen ana ve dış cümlelerde harf ve rakam karşılaştırmasında aynı metin bulunmadı. Bu sonuç bağımsız değerlendirme kanıtı sayılmadı.
8. 428 TRAIN, 19 CALIB, 20 DEV ve 92 dış TRAIN adresi 559 ayrı konum oluşturuyor. P298’den taşınan iki konum ve P296’nın dört olayım adresi arşivde zaten vardı. 553 yeni kayıt eklendi.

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
