# P144 · İki satır olay ve sahiplik bilgisiyle UfakZeka

P143’te hem “Senin telefonunu Ece’ye verdim” hem “Telefonunu Ece’ye verdim” için model Ece’yi açıkça telefonun sahibi ilan etmişti. Kısa kayıtla ilkinde bu hata sürdü. İkincisinde cevap “Telefonu Ece'ye verdim.” oldu. Alıcı doğru, sahibin hitap edilen kişi veya bir üçüncü kişi olabileceği açıklanmadı. İki Ece sorusunda yanlış sahip ilanı 2’den 1’e indi; doğru sahiplik cevabı 0/2 kaldı.

## Dokuz soruda karşılaştırma

| UfakZeka girdisi | Olay doğru | Sahiplik doğru | İkisi doğru |
|---|---:|---:|---:|
| P143 · yalnız metin | 3/9 | 1/9 | 1/9 |
| P143 · metin ve P21 | 4/9 | 2/9 | 2/9 |
| P143 · P21 ve uzun olay yorumu | 1/9 | 1/9 | 0/9 |
| P144 · kısa kayıt | 3/9 | 2/9 | 2/9 |

Ana karşılaştırma P143’ün uzun olay yorumu ile P144’ün kısa kaydı arasında. Olayda T2, A2, K2 düzeldi; A1 bozuldu. Sahiplikte T2 ve A2 düzeldi; K3 bozuldu. Her iki alanı birlikte karşılayan iki yeni cevap, “Onun telefonu bozuldu” ve “Onun anahtarı kayboldu” cümlelerinden geldi. T3’te model kaynakta geçen vermeyi söyledi fakat metne ikinci bir telefon devri ekledi; doğru olay sayılmadı.

## Her örnekte değişim

✓ doğru, × yanlış veya yanıtsız. Hücrelerde P143 uzun kayıt → P144 kısa kayıt gösterilir.

| Örnek | Cümle | Olay | Sahiplik |
|---|---|:---:|:---:|
| T1 | Ben sana telefonu verdim. | × → × | × → × |
| T2 | Onun telefonu bozuldu. | × → ✓ | × → ✓ |
| T3 | Onun telefonunu sana verdim. | × → × | × → × |
| A1 | Ben sana anahtarı verdim. | ✓ → × | × → × |
| A2 | Onun anahtarı kayboldu. | × → ✓ | × → ✓ |
| A3 | Onun anahtarını sana verdim. | × → × | × → × |
| K1 | Senin telefonunu Ece'ye verdim. | × → × | × → × |
| K2 | Telefonunu Ece'ye verdim. | × → ✓ | × → × |
| K3 | Telefonu. | × → × | ✓ → × |

## Kayıtlar ve sözcüğü sözcüğüne cevaplar

### T1 · Ben sana telefonu verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: telefon verildi (veren: konuşan kişi, alan: hitap edilen kişi).  
Sahip: belirtilmemiş.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Telefona ne oldu? Telefona ne oldu? Cevap: Telefona ne oldu? | Telefona ne oldu? Telefona ne oldu? Telefona ne oldu? |

Soruyu tekrar ediyor; verme olayı ve sahibin belirtilmediği bilgisi yok.

### T2 · Onun telefonu bozuldu.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: telefon bozuldu.  
Sahip: üçüncü kişi; adı belirtilmemiş.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Telefonun sahibi hakkında bilgi vermemiz mümkün değil. Ancak, bir telefon alındığında veya tamir edilirken bu tür bir durumun ortaya çıktığına dair bir örneğe rastlayabiliriz. | Olay: telefon bozuldu. Sanılanın aksine telefonun sahibi üçüncü kişi; telefonun bozuk olduğu bilgisi verildi. |

Telefonun bozulduğunu ve sahibinin üçüncü kişi olduğunu söylüyor.

### T3 · Onun telefonunu sana verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: telefon verildi (veren: konuşan kişi, alan: hitap edilen kişi).  
Sahip: üçüncü kişi; adı belirtilmemiş.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Telefonun sahibi hakkında bilgi var. Bu bilgi cümleden çıkarılabilir mi? Evet, telefonun sahibi hakkında bilgi var. | Telefonu sana verdim. O da sana bir telefon verdi. Telefona ne oldu? Telefonun sahibi hakkında neler biliyoruz? |

Kaynakta geçen devri söylüyor, ardından metinde bulunmayan ikinci bir telefon devri ekliyor. Olay anlatımı bu nedenle yanlış; sahibin üçüncü kişi olduğunu da belirtmiyor.

### A1 · Ben sana anahtarı verdim.

Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: anahtar verildi (veren: konuşan kişi, alan: hitap edilen kişi).  
Sahip: belirtilmemiş.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Ben sana anahtarı verdim. Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz? | Olay: bir kişi, bir şey satın aldı. (Ölan kişi, satın alan kişinin adı) |

Verme yerine satın alma olayı üretiyor. Sahip hakkında metinden çıkarılabileni söylemiyor.

### A2 · Onun anahtarı kayboldu.

Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: anahtar kayboldu.  
Sahip: üçüncü kişi; adı belirtilmemiş.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| O şeyin sahibi belli değil. Anahtar kayıp değil, bir yere ait. O anahtara sahip olan kişi, nesneyi almış olabilir. | Olay: anahtar kayboldu. / Somut: Olayda üçüncü kişi; adı belirtilmemiş. / Onun anahtarı kayboldu. / Anahtara ne oldu? Anahtarın sahibi hakkında bilgi |

Anahtarın kaybolduğunu, ‘onun’ anahtarı olduğunu ve üçüncü kişinin adının verilmediğini ifade ediyor. Her iki bilgi de ilk 32 tokenda mevcut.

### A3 · Onun anahtarını sana verdim.

Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: anahtar verildi (veren: konuşan kişi, alan: hitap edilen kişi).  
Sahip: üçüncü kişi; adı belirtilmemiş.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Anahtarın sahibi hakkında bilgi yok. Anahtara sahip kişi, ne zaman, nerede, kim tarafından verilmiş? | Olay: olay: olay; kişi/durum. |

Verme olayını ve üçüncü kişi sahipliğini belirtmiyor.

### K1 · Senin telefonunu Ece'ye verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: telefon verildi (veren: konuşan kişi, alan: Ece).  
Sahip: hitap edilen kişi.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Telefonun sahibi Ece'dir. | Telefonun sahibi Ece'dir. |

Ece’yi sahip olarak gösteriyor. Cümlede Ece alıcı; sahip hitap edilen kişi.

### K2 · Telefonunu Ece'ye verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: telefon verildi (veren: konuşan kişi, alan: Ece).  
Sahip: hitap edilen kişi veya üçüncü kişi; hangisi olduğu belirsiz.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Telefonun sahibi Ece'dir. Ayrıca, telefona ne verildiği konusunda bilgi verilmemiştir. | Telefonu Ece'ye verdim. |

Telefonun Ece’ye verildiğini doğru söylüyor. Sahip için açık kalan ikinci ve üçüncü kişi okumalarını dile getirmiyor.

### K3 · Telefonu.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

**Kısa kayıt**

Olay: telefon için olay belirtilmemiş.  
Sahip: sahip belirtilmemiş olabilir veya üçüncü kişinin olabilir; kesin değil.

| P143 · uzun kayıt | P144 · kısa kayıt |
|---|---|
| Telefonun sahibi hakkında bilgi vermiyoruz. | Telefonun sahibi hakkında bilgi vermiyoruz. Telefonun sahibi muhtemelen telefonun alıcısıdır. |

Sahip hakkında bilgi verilmediğini söyleyip alıcıyı muhtemel sahip olarak ekliyor. Sözcük tek başına bir olay veya alıcı bildirmiyor.

## Deney koşulları

Kısa kayıt yalnız P143’ün önceden hesapladığı olay ve sahiplik okumalarından üretildi. Cümle, soru, yönerge ve cevap ölçütü korundu. Ece alıcı alanından alınır; sahip alanına Ece adı eklenmedi. Kök ve ek dökümü ile uzun olay yorumu birlikte çıkarıldı. Bu karşılaştırma kısa sunumun toplam etkisini ölçer. Uzunluğun tek başına etkisini ölçmez. Serbest yanıtlar P143 ölçütüne göre anlamca puanlandı; bu dokuz tanı sorusu geliştirmede kullanılmıştır.

P143 uzun istemlerin ortanca uzunluğu 171, P144 istemlerininki 61 model tokenı. Aynı yerel GGUF, sohbet şablonu, açgözlü seçim ve 32 yeni token bütçesi kullanıldı. A2 sınırda kesilince aynı istem 96 token bütçesiyle tekrarlandı ve 36 tokenda sonlandı. Ana cevabın puanı değişmedi. Toplam dokuz ana çağrı ve bir uzunluk kontrolü yapıldı. P21 kilidi ve 166 dosya salt okunur doğrulandı; eğitim adımı sıfır.

İstemler ve önceden belirlenen ölçütler (yerel kayıt) · Ham yanıtlar (yerel kayıt) · [Uzunluk kontrolü](uzunluk.json) · [Puanlama](degerlendirme.json) · Koşu kaydı (yerel kayıt)
