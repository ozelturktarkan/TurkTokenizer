# P416 · Ortak morfolojik kurallar

[Deney dizini](../README.md) · [Kural kitabı](KURALLAR.md) · [Karar sözleşmesi](SOZLESME.md) · [Kontrol grupları](KONTROLLER.md) · [Kaynaklar](KAYNAKLAR.md)

**1.315 kart, 19 dil ailesi ve 5 denetim başlığı altında birleştirildi.** 62 koşullu okuma tanımlandı. Her kartın bir ana başlığı var. Birden çok ayrımı ilgilendiren kartlar diğer ailelerden de açılabilir.

| Kartın birincil kullanım biçimi | Kart |
|---|---:|
| Dilsel ayrım | 979 |
| Yazım, aday, temsil veya değerlendirme denetimi | 181 |
| İnceleme geçmişi ve ilerleme | 147 |
| Yalnız kontrol konumları | 8 |
| **Toplam** | **1.315** |

## Ortak çözüm sırası

1. Özgün metin aralığını koru. Yazım ve aday eksikliği kontrollerini adresle ayır.
2. Yerel yüklemi, ad öbeğinin başını ve yan cümle sınırlarını belirle. Birden fazla bağ mümkünse belirsizliği kaydet.
3. Eylem veya ad görevini, iyelik kişisini, adın sayısını, dış hâli ve çatı yorumunu ayrı değerlendir.
4. Verilen bağlam işaretleri hangi kuralları destekliyorsa o kuralların koşullarını mevcut P21 adayları üzerinde birleştir. Uyumlu yol yoksa geriye kalan başka bir anlamı seçme.
5. Yalnız bir anahtar kalırsa taslak öneri ver. Birden çok seçenek, bilgi eksikliği veya çelişki varsa kararı açık bırak.

[ortak.py](ortak.py) bu sürecin **hazır bağlam işaretlerini ve mevcut adayları karşılaştıran** bölümünü tanımlar. Öbek sınırlarını ve anlamsal işaretleri ham metinden otomatik çıkarmaz. Bileşen P21 üretim girişine bağlanmadı. Model eğitimi, yeniden puanlama, yeni doğruluk ölçümü ve kapalı TEST kullanımı yapılmadı.

## Aynı kuralın farklı köklerde kullanımı

| Ayrım | Ortak karar |
|---|---|
| [Deney dizini](../README.md) | “Evin o bölümü”nde tamlayan ve özne bağı var. “O kısmı kimse görmesin”de yerel nesne görmesin fiiline bağlı. “İçki bölümünü satmak”ta hem iyelik hem belirtme var. |
| [Deney dizini](../README.md) | “Hataları” ve “olayları” için sahibin çoğulluğuyla adın çoğulluğu ayrı sınanır. |
| [Deney dizini](../README.md) | “Tanıma” ve “tanımlama” için nesnenin yanında olumsuzluğun yeri, hitap ve işlem sırası incelenir. |
| [Deney dizini](../README.md) | “Silmeden önce” bir zaman dayanağı, “silmeden gizlemek” yapılmayan bir işlem bildiriyor. |
| [Deney dizini](../README.md) | “Kıpırdanmaksızın” için dönüşlü yorum P21’deki edilgen anahtarla aynı sayılmaz. |

P391’deki 79 ve P398’deki 75 konumun 53’ü ortak. Birleşimdeki **101 farklı konumda** önceki tercihler 53 iyelik, 22 belirtme, 26 iyelik ve belirtme birlikte olarak dağılıyor. Bunlar geçmiş kararların karşılaştırmasıdır. Kural başarımı ölçülmedi.

## Kontrol ayrımı

- [Deney dizini](../README.md) yalnız kendi adresine bağlı. “Düzenleyici’nde”, “Güvenlilirlik” ve “sorunları giderken” için metin değiştirilmedi.
- [Deney dizini](../README.md) ayrı tutuldu. 31 belirtme, 12 bulunma ve 9 ilgi biçimi var. Kök farkı olan 31 konum da bu 52’nin içinde. Adayı bulunan iki “Okuyucusu’nun” bu gruba eklenmedi.

P415’teki 81.643 arşiv adresi korundu. Kartların 162.083 bağlantısı 67.629 ayrı adrese gidiyor. 55 kontrol çıkarılınca **67.574 farklı adres** kalıyor. Bu sayı bağlam satırlarını da içeriyor. İncelenecek sözcük veya doğrulanmış eğitim örneği sayısını göstermiyor.

## Devam önerisi

P417’de önce hangi işaretlerin ham metin ve mevcut adaylarla güvenilir biçimde çıkarılabildiğini belirleyelim. İlk örnek olarak iyelik ve belirtme ayrımında açık tamlayan, nesneyi yöneten fiil ve iç içe öbek sınırlarına odaklanabiliriz. Yeni tekil inceleme kuyruğu açılmadı.

Kart eşlemesi (yerel kayıt) · [Kuralların verisi](kurallar.json) · [Özet](summary.json) · [Makbuz](receipt.json)
