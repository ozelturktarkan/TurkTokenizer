# P502 · Aday desteği ve seçim riski

**Önerileri otomatik seçime dönüştürme.** P435’in seçici kararı ve kaynak yolu bulunan 865 tek öneride eski seçimin yerine yeni öneriyi koymak 14 olası düzeltme ve 246 olası bozulma getirirdi. Kaynakla eşleşen seçimlerin sayısı 232 azalırdı. Hiçbir karar değiştirilmedi.

[Koşu](SONUC.md) · Dal birleşimleri (yerel kayıt) · 18 dal (yerel kayıt) · Geçişler (yerel kayıt) · 78 kontrol (yerel kayıt)

## Uzlaşıdan tek aday kanıtına

| Gösterge | Biçim uzlaşısı ve bağlam | Tek aday ve bağlam |
|---|---:|---:|
| Öneri verilen konum | 5.407 | 13.059 |
| Kaynak yolu öneri kümesinde | 3.699 | 8.943 |
| Kaynakla eşleşen tek öneri | 2.194 | 5.840 |
| Kaynağa aykırı tek öneri | 703 | 2.537 |
| Çelişki | 0 | 49 |
| Önceki panel dışında öneri | 5.337 | 12.877 |
| Önceki panel dışında yanlış tek öneri | 689 | 2.431 |
| Kayıtlı seçiciyle karşılaştırılabilen tek öneri | 298 | 865 |
| Olası düzeltme / bozulma | 3 / 72 | 14 / 246 |

295.907 uygun konumda 287.389 kaynak yolu erişilir, 8.050 eksik, 468 karşılaştırma dışında. Yüzey koşulu 914, bağlamsız biçim koşulu 31.087 konumda öneri verdi. Biçim koşulunun 30.025 kaynak desteği içinde çoklu yollar da var. Kayıtlı seçiciyle karşılaştırılabilen tek önerilerde yüzey 2 düzeltme ve 41 bozulma, biçim 2 düzeltme ve 46 bozulma getirirdi. Koşulların karşılaştırılabilir konumları farklı.

Son iki koşul arasında 7.690 yeni öneri ve 38 erteleme var. 5.246 yeni kaynak desteği ve iki kayıp, net 5.244 ek destek ediyor. Tekten çokluya geçiş yok. 1.866 yeni yanlış tek öneri var. Son koşulda 102 aday eksikliği ve 3 karşılaştırma dışı öneri, seçici yanlışlarının dışında. Önceki gruptaki 547 adresin 509’u aynı yazımla uygun. Panel dışında kalmak tek başına hata anlamına gelmiyor.

## Risk nereden geliyor?

K02.2 tek başına 90, K15.3 ve K16.2 ayrı ayrı 52, K04.2 tek başına 28 potansiyel bozulmayla ilişkili. Bunlar 246 bozulmanın 222’si. K02.2 ile K15.3 birlikte 36, K04.2 ile K16.2 birlikte dokuz çelişki oluşturdu. İki çelişki K02.2 ile K16.2 arasında. Kalan ikisi aynı zamanda kaynak desteği kayıpları.

- 3.77.27/3, “bu konuşmadan ders alacaklarına”. K02.2 ad ve ayrılma, K13.3 zarf-fiil öneriyor. Kaynak zarf-fiili seçmiş. “Bu konuşma” öbeği bağlamda güçlü bir alternatif. Kaynak kaybı burada dilsel bir yanlışın kanıtı sayılamaz.
- 3.281.3/14, “bu açıkça görülüyor”. K02.2 ad ve eşitlik, K15.2 tarz zarfı öneriyor. “Bu” tek başına özne olabilir. Kaynak tarz zarfını destekliyor. Solda belirleyici adayının bulunması ad öbeğini kanıtlamıyor.

İki durumda da sistem geri çekildi. Bağlam yolları arasında zorunlu bir öncelik tanımlamak bu iki örnekten çıkarılamaz. K13.6’da 19 önerinin hiçbirinde erişilir kaynak yolu yok. Bu dal için tek öneri doğruluğu hesaplanamaz.

## Kontroller, maliyet ve sonraki aşama

P500’ün 423 tamlayanında 360 olası çoğul biçimi var. Aynı sağ uca bağlanma 5’ten 310’a çıktı. Sol kaynak yolu erişilir 303 konumun 271’inde o yol desteklendi. Sağ ucun doğruluğu ve iki uç birlikte ölçülmedi.

Üç yazım ve 52 eksik aday dışarıda kaldı. Altı açık bağda yeni öneri yok. Eski rakip “Bu bulgular”da çoğul ad kaynakla aynı. Çoklu “367 oy bulunmadan” için iki zarf-fiil önerisi de kaynaktaki eylem adı ve ayrılma yolunu içermiyor. Diğer 21 izleme konumunda son koşul sessiz. Kontrollerde etiket değiştirilmedi.

Yerel tarama 42,315 saniye, ardından karşılaştırma yaklaşık 13,829 saniye sürdü. Bunlar üretim gecikmesi ölçümü değildir. 3.070 kaynak, 16 paket dosyası, 11 çıktı ve 38 tasarım sınamasının kaydı doğrulandı. Koşu tekrarlanmadı.

Kapanış planının (yerel kayıt) ikinci grubu tamamlandı. İşaretleri yalnız ileride sınanabilecek bağlam bilgisi olarak sakla. P503’te daha önce görülmeyen yazım, kök ailesi ve ek dizisi ayrımında aynı riskin dağılımını eski kayıtlarla ölç. Eğitim kararı kullanıcıya ait. Bu geliştirme incelemesi ajan taslağıdır. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
