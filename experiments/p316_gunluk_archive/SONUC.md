# P316 · Olay günlüğü ile bir olay günlüğe kaydedildiğinde

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Tek tek gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**48 kullanımın 45’inde kaynak etiketini korudum. İkisinde çoğul ve iyelik çözümlemesi için değişiklik önerdim. Birinde iyeliğin sayısını açık bıraktım.** Öneriler uygulanmadı. Dış hâl eki 48 örnekte de bağlamla uyumlu.

| Sol sözcük | Konum | Tamlama | Ayrı ögeler | Korunan etiket | Öneri | Açık |
|---|---:|---:|---:|---:|---:|---:|
| olay | 28 | 25 | 3 | 25 | 2 | 1 |
| güvenlik | 18 | 18 | 0 | 18 | 0 | 0 |
| sistem | 2 | 2 | 0 | 2 | 0 | 0 |
| **Toplam** | **48** | **45** | **3** | **45** | **2** | **1** |

İki ayrı sayımda 45 çıkıyor. Üç ayrı ögede de mevcut etiket korunuyor. İki öneri ile açık kayıt ise tamlamaların içinde.

## Öbek nerede bitiyor?

- [Desen kayıtları](DESENLER.md) içinde **bir olay / günlüğe kaydedildiğinde** geçiyor. Kaydedilen bir olay, hedef günlüğe. İyelik eki yok.
- 2.1.2847’de **gelen her yeni olay / günlükte** en eski olayın yerine geçiyor. Özne ile yer ayrı.
- 2.1.6069’da **olayları / bir olay günlüğüne** kaydetme anlatılıyor. Hedef öbeğin içindeki *olay* günlüğün türünü belirtiyor. Yönelme, `günlüğ + ü + ne` biçiminde iyelikten sonra geliyor.

Günlük sözcüğünün üzerinde 12 yalın, 14 yönelme, 13 belirtme, 7 bulunma, 1 bulunma üzerine -ki ve 1 ilgi okuması var. “Bir olay günlüğü seçin” örneğinde belirtmesiz nesne var. “Bir olay günlüğünü görüntülerken” örneğinde ise tamlama ekinin ardından açık belirtme eki geliyor.

## İki öneri ve bir açık kayıt

| TRAIN adresi | Bağlam | Kaynak | İnceleme |
|---|---|---|---|
| 2.1.2837/2 | Çeşitli olay günlüklerinde bulunan… | A3sg + P3pl + Loc | **A3pl + P3sg + Loc** |
| 2.1.5544/13 | …olay günlüklerini gözden geçirin | A3pl + P3pl + Acc | **A3pl + P3sg + Acc** |
| 2.1.6045/5 | …olayların olay günlüklerini veya olay kaynaklarını… | A3pl + P3pl + Acc | **A3pl + P3sg veya P3pl + Acc** |

[Desen kayıtları](DESENLER.md) çokluk günlüklerde. *Olay* günlüğün türünü belirtiyor. Açık bir çoğul tamlayan yok. “Çeşitli günlüklerde” ve “çeşitli günlüklerdeki” örnekleri ilk okumayı destekliyor. “Olay günlükleri ile” ve “olay günlükleri için” örnekleri de aynı tür adında çoğul ile üçüncü tekil iyeliği ayrı gösteriyor.

İlk öneride `günlük + leri + nde` yolundan `günlük + ler + i + nde` yoluna geçiliyor. İkincisinde `günlük + ler + i + ni` sınırları aynı. Yalnız *-i* kimliği 224135’ten 224055’e değişiyor. **Parça sınırları aynı olsa da etiket ve kimlik farklı olabiliyor.**

[Desen kayıtları](DESENLER.md) P301’de de incelenen “olayların” sözcüğü iki öbeğin ortak tamlayanı olabilir. “Kaynaklarını” için P3sg seçilmiş olması paralel bir P3sg okumasını destekliyor. Çoğul tamlayan P3pl seçeneğini de açık tutuyor. Günlüklerin çoğul ve nesne olduğu konusunda iki yol birleşiyor.

## Ön sözlük için çıkarım

[Desen kayıtları](DESENLER.md) kaynak çekimini sabit tutarak aşağıdaki üç seçeneği hem P15’te hem P21’de doğruladım.

| Kök yolu | Kaynağın seçtiği konum | “günlüğünü” içinde |
|---|---:|---:|
| günlük adı | 28 | 4 |
| gün + lük | 12 | 1 |
| günlük sıfatı + sıfır ekle adlaşma | 8 | 6 |

[Desen kayıtları](DESENLER.md) örneğinin hepsi belirtili nesne. “Güvenlik günlüğünü görüntüleyin” ile “Güvenlik günlüğünü … görüntüleyebilirsiniz” aynı teknik anlamı ve çekimi taşıyor. Kaynak ilkinde sıfır ekli sıfatı, ikincisinde gün kökünden türetimi seçmiş.

Teknik kayıt anlamında **günlük/NOUN** ön sözlük için ortak gösterim adayı. “Dört günlük” ve “günlük yaşam” gibi sıfat kullanımlarını ayrı değerlendirmek gerekiyor. Kök standardını açık bıraktım. 20 farklı kök tercihini etiket hatası saymadım.

## Kapsam

Tek belgedeki 48 farklı TRAIN cümlesi üzerinde geliştirme amaçlı ajan incelemesi. Kaynak yollarının tamamı ve iki önerilen yol P21 adaylarında var. Bu bilgi seçicinin hangi yolu seçtiğini göstermiyor. Önceki üç “olayları” önerisi tekrar sayılmadı.

[Desen kayıtları](DESENLER.md) 27.132 adres ve 329 kart var. 416 konumun 266’sı arşive yeni eklendi. P21, etiketler, sözlük ve üretim değişmedi. Eğitim veya deney çalıştırılmadı. Kapalı TEST açılmadı.

## P317 önerisi

[Desen kayıtları](DESENLER.md) son *-i* ekinin iyelik ve belirtme görevlerini karşılaştıralım. İkisi P316 kontrolü, sekizi ek konum. Özellikle “günlükleri veya bir veri kaynağını açın” yönergesini “olay günlükleri ile” ve “olay günlükleri için” örnekleriyle birlikte okuyalım.
