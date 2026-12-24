# P293 · Zorunlu ve zorunluluk

[Desen kayıtları](DESENLER.md) · [D93–D99 incelemesi](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**BOUN’daki “zorunluluğunu” sözcüğünde incelemeye değer alan lemma yazımı.** Aynı cümledeki “sorumluluğunu” içinse durum etiketi kuşkulu. İki öneriyi ayrı kaydettik (yerel kayıt).

> Anlatmayı, uyandırmayı sürdürebilmek için, ayakta-diri kalmayı becerme zorunluluğunu, sorumluluğunu duymaktan...

| [Desen kayıtları](DESENLER.md) | Kaynak | Ajan önerisi |
|---|---|---|
| ess_316@71 · zorunluluğunu | zorunlulık, üçüncü tekil iyelik, Acc, obj | Lemmada **zorunluluk** yazımını incele. Ham sözcüğü ve çekimi koru. |
| ess_316@86 · sorumluluğunu | sorumluluk, üçüncü tekil iyelik, Nom, conj | İlk sözcükle aynı nesne görevinde **Acc** okumasını incele. Bağ conj kalabilir. |

[Desen kayıtları](DESENLER.md) içindeki dört adın üçünde lemma “zorunluluk”, birinde “zorunlulık”. Dördü de türetim kaynağını “zorunlu” olarak veriyor. Sözlükte “zorunluluk” ve “zorunluluğ” aynı maddeye ait. “Zorunluk” ayrı bir madde. Dış tanık için çekim yorumu **zorunluluğ + u + nu**. Bu yazılış ana TRAIN, CALIB ve DEV kayıtlarında bulunmadığı için modelin onu nasıl seçeceği açık.

## Hangi başlangıçlar mevcut?

Ana TRAIN’de 15 belgede 38 konum var. 30 eksiz sıfat, bir “zorunludur” ve yedi ad biçimi. Yedi adın tümünde P21 iki başlangıcı da aynı son çekimle sunuyor.

| Başlangıç | Örnek parçalar | Kayıt |
|---|---|---|
| zorunlu/ADJ + A_NESS | zorunlu + luk | Yedi TRAIN etiketinin tercihi. CALIB’de A3 bu yolu seçmiş. |
| zorunluluk/NOUN | zorunluluk | Aynı yedi konumda başlangıç alternatifi. |

[P291’de](../p291_sorumluluk_archive/SONUC.md) “sorumlu” için kaynağın istediği ad başlangıcı sık sık eksikti. Buradaki [Desen kayıtları](DESENLER.md) tamamında hedef yol mevcut. Bu yedi konuma bir A3 seçimi atamadık.

## Eylem adı ve iyelik

[Desen kayıtları](DESENLER.md) hemen solunda bir eylem adı var.

| Örnekler | Baş addaki çekim |
|---|---|
| geçme, aşmama, çıkartılma **zorunluluğu** | Üçüncü tekil iyelik |
| kazanma **zorunluluğuna** | İyelik + yönelme |
| tutma, girme **zorunluluğunun** | İyelik + tamlayan |

BOUN’da “hesaplaşma zorunluluğu” ve “becerme zorunluluğunu” aynı tamlama ilişkisini destekliyor. İleride önce eylem adıyla kurulan ilişkiyi, sonra öbeğin cümledeki görevini ayrı değerlendirebiliriz. Altı örnekten genel bir seçim kuralı çıkarılmadı.

## Başlıktaki yanlış kabul

[Desen kayıtları](DESENLER.md) farklı sonuç vermiş.

| Bağlam | Kaynak | P21 seçimi | Kabul |
|---|---|---|---|
| AMERİKA **ZORUNLU** MARKA | Sıfat | Özel ad · 329035 | Evet, kaynakla uyuşmuyor |
| **zorunlu** bir marka | Sıfat | Sıfat · 73975 | Evet, eşleşiyor |

Başlıkta sıfat yolu erişilebilir. A3 özel adı seçmiş, A2 kabul etmiş. P148 karşılaştırmasında ve P250–P255 kayıtlarında da bu hata sürüyor. CALIB’de üç seçim kaynakla eşleşiyor. P259’daki beş iç değerlendirme konumu tek adaylı ve yazılış önceden görülmüş. Bunlar geliştirme kayıtları.

## Sonraki inceleme

**P294 önerisi** “zorunda” ve “zorundasın” ailesi. Ana TRAIN’de bu başlangıca sahip 89 konumu ayrı tuttuk. [Desen kayıtları](DESENLER.md) örneğinde kaynak sıfattan adlaşmayı, P259 doğrudan ad başlangıcını seçmiş. İyelik, bulunma ve kişi çekimi aynı.

## Arşiv

71 adresin yedisi önceki arşivde vardı. 64 yeni adres ve yedi kartla toplam **21.450 kayıt ve 99 karta** ulaşıldı. Yorumlar ajan taslağıdır. P21, önceki arşivler ve kaynak etiketleri korundu. Yeni deney, eğitim, model çıkarımı veya kapalı TEST erişimi yapılmadı. Çalıştırılacak paket yok.
