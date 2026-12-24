# P295 · Zorunda kalmak ve kalayım

[Desen kayıtları](DESENLER.md) · [D110–D119](DESENLER.md) · Öneriler (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**TRAIN’de iki “kalayım” ve bir “kazanayım” için kaynak ad kökü seçmiş. Üçünde de bağlam fiilin birinci tekil istek kipini destekliyor.** Bu okumalar P15 ve P21 adayları arasında var. Üç konum da iç eğitimde. Bu sözcükler için bir değerlendirme seçimi veya A2 kabulü ölçülmedi.

| Adres | Kaynakta başlangıç | İncelenecek yol |
|---|---|---|
| 3.182.19/7 · kalayım | kala/NOUN | kal/VERB + TAM_OPT + AGR_1_SING |
| 3.307.91/1 · kalayım | kala/NOUN | kal/VERB + TAM_OPT + AGR_1_SING |
| 3.307.91/4 · kazanayım | kazan/NOUN + CASE_DAT | kazan/VERB + TAM_OPT + AGR_1_SING |

## İki cümle ne gösteriyor?

> Ben de , otomobilimi elden çıkarmak zorunda kalayım .

[Desen kayıtları](DESENLER.md) vergilerin artırılmasından ve konuşanın geçim sıkıntısına sokulmasından söz ediliyor. “Ben de” bu dizinin sonucunu getiriyor. “Kal-” fiili “çıkarmak zorunda” öbeğini tamamlıyor. İstek kipi burada konuşanın otomobili satmayı gerçekten arzuladığı anlamına gelmek zorunda değil.

Bir önceki “Beni geçim sıkıntısına sokun” cümlesinde de kaynak “sokun” sözcüğünü ad olarak vermiş. P15 ve P21’deki ikinci çoğul emir adayı **sok/VERB + TAM_IMP + AGR_2_PLUR** ayrıca kaydedildi. Bu örnek üç istek kipi önerisinin dışında.

> Gündemde kalayım ki para kazanayım diye düşünüyor .

[Desen kayıtları](DESENLER.md) aynı “gündemde kalmak” öbeği mastarla geçiyor. “Kalayım ki … kazanayım” iki yüklemi birbirine bağlıyor. Aynı belgede “vereyim de boşanayım” iki istek kipiyle etiketlenmiş. TRAIN’de “para”dan hemen sonra “kazan” ile başlayan 29 sözcüğün 28’i fiil kökünden çözülmüş. Tek ad başlangıcı bu cümledeki “kazanayım”.

## Öğrenme açısından bulgu

**Yazılışı görmek ile bağlama uygun yolu öğrenmek ayrı izlenmeli.** İç ve tam kaynak sıklıklarında “kalayım”ın ad yolu iki, “kazanayım”ın ad yolu bir kez sayılmış. Önerilen iki fiil yolunun tam sayımı ise sıfır. Adaylar hazır. Bu örneklerde önce kaynak etiketi incelenmeli.

Sözlük parçaları (yerel kayıt) “kalayım” için kala + ∅ + yım ve kal + a + yım biçimlerinin aynı baytlara ulaştığını gösteriyor. “Kazanayım” için yönelme ve istek kipinin görünen parçası aynı **a**, ID’leri farklı. Bu karşılaştırma seçilmiş model çıktısı olarak sayılmadı.

## Karşılaştırma kayıtları

| Kapsam | Bulgu |
|---|---|
| [Desen kayıtları](DESENLER.md) | “Zorunda”dan sonra kal ile başlayan 43 sözcük var. 42 fiil etiketinde 29 yazılış, 33 çekimli fiil, beş ortaç ve dört eylem adı var. “Kalayım” ayrı tutuldu. |
| [Desen kayıtları](DESENLER.md) | 12 TRAIN konumunun biri “zorunda kalmak”, 11’i diğer kullanımlar. |
| [Desen kayıtları](DESENLER.md) | Sekiz seçim kaynakla eşleşmiş. İç eğitimde görülmemiş “kaldığınız” sekiz, “kalacaklar” 11 aday içinden seçilmiş. |
| [Desen kayıtları](DESENLER.md) | Beş CALIB ve altı DEV seçimi eşleşmiş. P21 altı DEV konumunun tümünü kabul etmiş. Üç “kalacaklardır” aynı belgeden. |
| [Desen kayıtları](DESENLER.md) | BOUN’da on, IMST’de altı “zorunda + kal-” tanığı. Hepsinde kal/VERB. Bu iki kaynakta “kalayım” ve “kazanayım” bulunmadı. |

İç değerlendirmedeki sekiz adres 42 fiil tanığının içinde. Bunlar ve DEV sonuçları geliştirme kayıtlarıdır. Üç öneri için bağımsız doğruluk iddiası yok.

## Devam

**P296 önerisi** Birinci tekil istek kipinin -ayım ve -eyim yazılışlarını incelemek. P15’te zaten istek kipi taşıyan 82 etiketi, adayları arasında fiil bulunduğu hâlde ad veya edat seçilen konumlardan ayırmak. Sık geçen biçimlerin ve gerçek ad yüklemlerinin karşı örneklerini de korumak.

P295’te 144 adresin 57’si önceki arşivdeydi. 87 yeni adres ve on kartla toplam **21.841 kayıt ve 119 kart**. Öneriler ajan taslağıdır. Kaynaklar, P21 ve eski arşivler korundu. Yeni deney, eğitim, model çıkarımı veya kapalı TEST erişimi yapılmadı. Çalıştırılacak paket yok.
