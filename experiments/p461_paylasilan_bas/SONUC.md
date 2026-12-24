# P461 · K18.2 paylaşılan baş

Ortak kural beş bağlantıda 5 öneri verdi. Beklenen iki öge, hâl ve eylem adresi 5/5 bağlantıda, 3/3 kalıbın tüm geçişlerinde uyuştu. 0 fark ve 0 erteleme var.

## Hâl ve ortak eylem

| Koşul | Öneri | Uyum | Fark | Erteleme | Kalıp uyumu | Sol yol | Sağ yol | Eylem yolu | Üç yol |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hâl | 5 | 5 | 0 | 0 | 3 | 3 | 5 | — | — |
| Bitişik eylem | 3 | 3 | 0 | 2 | 2 | 1 | 3 | 3 | 1 |
| Ortak kural | 5 | 5 | 0 | 0 | 3 | 3 | 5 | 5 | 3 |

Hâl satırında iki adın konumu ve beklenen dış hâl aranır. Diğer iki satırda eylemin adresi de gerekir. Üç yol, sol adın, sağ adın ve eylemin kaynak anahtarlarının birlikte desteklenmesini ölçer. Çoklu adaylar kalabilir. Beş bağlantı üç cümleden geliyor. Kalıp sayısında yinelenen bölümler birer kez sayılır.

## Bağlantılar

| Bağlaç adresi | Öbek | Görev | Eylem | Uyum | P317 | İkinci komut desteği |
|---|---|---|---|---|---|---|
| 2.1.2596/10 | günlükleri veya bir veri kaynağını açın | belirtili nesne | 2.1.2596/14 | evet | evet | evet |
| 2.1.2596/18 | günlüklerden veya veri kaynağından Performans İzleyicisi görünümüne ekleyin | kaynak | 2.1.2596/24 | evet | — | — |
| 2.1.5605/10 | günlükleri veya bir veri kaynağını açın | belirtili nesne | 2.1.5605/14 | evet | evet | evet |
| 2.1.5605/18 | günlüklerden veya veri kaynağından Performans İzleyicisi görünümüne ekleyin | kaynak | 2.1.5605/24 | evet | — | — |
| 2.1.5662/18 | dosyalarını veya günlük verilerini görüntüleyebilirsiniz | belirtili nesne | 2.1.5662/21 | evet | — | — |

Yönelmeli ara öbekle kazanılan bağlantılar 2.1.2596/18, 2.1.5605/18.

## İyelik ve belirtme

İki “günlükleri” konumunda kaynak iyelik yolu koşullu sol kümede 0/2, P317 belirtme önerisi 2/2 kez yer aldı. İkinci komuttaki ayrılma tekrarı 2/2 konumda ek destek verdi. İki örnek aynı yönergeyi paylaşıyor. Önceki öneriler yeniden sayılmadı.

## Kontroller

- “Dosyalarını açabilir ve geçmiş verilerini görüntülerken” için yanlış ortak bağ engellendi mi? evet.
- “Birden çok günlük görüntülenirken” için önceki sayılan ad kaydı korundu. Bağlaç olarak kullanıldı mı? hayır.
- Hedefler ve ayrı eylem kontrolü dışında 32 bağlaçta puanlanmamış 0 öneri var. Adresler yok.
- P460’ın 11 ana ve sekiz karşılaştırma konumu, 3 ana ve 22 ek öneri, iki dış baş ve 6 sayı üçlüsü korundu. 55 yapay sınama geçti. 1.220 sözcüğün fiziksel adayları aynı.

K18.2 yalnız ilişki önerir. Beklentiler önceki TRAIN incelemesinden gelir. Bağımsız ilişki doğruluğu ölçülmedi. Etiket, üretim, eğitim ve kalibrasyon değişmedi. Kapalı TEST kullanılmadı.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt) · [Veri](runs/20261220T130752901738Z/result.json) · [Makbuz](runs/20261220T130752901738Z/receipt.json)
