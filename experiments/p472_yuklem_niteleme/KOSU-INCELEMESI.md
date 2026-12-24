# P472 · Koşu incelemesi

[Sonuç](SONUC.md) · Ana konumlar (yerel kayıt) · Kontroller (yerel kayıt) · P471 (yerel kayıt) · 62 dal (yerel kayıt) · [İnceleme ve P473 planı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

**34 ana TRAIN konumunun 33’ünde görev, 31’inde tam ilişki eşleşti.** Eşleşen 31 ilişkide dayanakların kaynak yolları da desteklendi. Hedef tercihi mevcut 33 konumdan 30’unda bağ ve tercih birlikte uydu. 21 konumda tek hedef yolu kaldı.

| Dal | Görev | Tam ilişki | Tek hedef yolu |
|---|---:|---:|---:|
| K16.1 gelecek zaman yüklemi | 8/8 | 8 | 6 |
| K16.3 adlaşmış içerik | 4/5 | 4 | 0 |
| K16.4 diğer sıfat-fiiller | 13/13 | 12 | 8 |
| K15.1 yoksunluk | 8/8 | 7 | 7 |

## İlgi ve içerik bağı

“Gereksinimlerin … beklentisi”, “faizlerin … beklentisi”, “geçirmenin … beklentisine” ve “geçirmenin … görüşünde” örneklerinde iki adres de bulundu. Dördünde de birden çok hedef yolu kaldı.

3.314.31/17 “Euro'nun yüzde 8 - 9 oranında artacağı beklentisini” örneği ertelendi. “Artacağı” için içerik yolu mevcut. 3.314.31/11 “Euro'nun” için tamamlanan arama sıfır aday döndürdü. Kesme ve görünen ilgi sonu bir yüzey işareti olarak izlenebilir. Fiziksel ilgi yolunu destekleyen aday yok.

## Çoğul baş ve aday eksikliği

- 3.303.17/5 “karşılanmadığı” ve ayrı kontroldeki 3.303.17/7 “karşılanamayacağı” birlikte “ortamlar”ı niteliyor. İkisinde de “yaratılmış” seçildi.
- 1.2.493/1 “vicdansız insanlar var” içinde “insanlar” yerine “var” seçildi.
- “Ortamlar” ve “insanlar” için çoğul ad yolu mevcut. İki biçimin de sıfat adayı bulunduğundan kural onları ara niteleyici olarak geçti. Hedef dışı 28 önerinin 26’sı K16.4, ikisi K16.2. “İnsanlar”, “fiyatlar”, “ortamlar” ve “bulgular” sözcüklerinin kendisine de sıfat-fiil önerildi. Bu öneriler ana başarı sayısına girmedi.
- 2.1.470/10 “odaklanılan bölümü” bağı doğru. Kaynak odakla + edilgen + sıfat-fiil yolunu istiyor. P21’deki destek odak + ACQUIRE + edilgen + sıfat-fiil yolundan geldi. İki çözüm ayrı kaydedildi. Kaynak yolunun eksikliği seçici hatası sayılmadı.

## Kontroller ve ilerleme

K16.2’de dokuz kontrolün sekizi eşleşti. Bunların içindeki P445’in dört örneği de uydu. Altı karşı örnekte öneri çıkmadı. P471’deki 26 eşleşme ve yedi kontrol korundu. “Çok düşüncesiz ve çok anii” için eksik başın yeri kaydedildi. Aday üretilmedi. Tam eşleşme sayısı 26/27 olarak kaldı.

P438 ölçütleriyle 62 dalın 54’ünde kısmi kanıt var. Sekiz dal doğrudan sınama bekliyor. Birinde sözdizimi, dördünde anlam ve gönderge, üçünde her ikisi gerekiyor. Planlanan son iki dörtlü P473 ve P474. Kısmi dallardaki sorunlar ayrıca izlenecek.

P473 için geçmiş zaman ve üç çatı dalında 30 ana konum ile on karşı örnek ayrıldı. 21 geçmiş zaman örneğinin 15’i çatı grubuyla örtüşüyor. “Kıpırdanmaksızın” için P414’teki dönüşlü yorumla mevcut edilgen yol ayrı tutulacak.

1.725 kaynak, 17 paket dosyası, 10 çıktı, 39 yapay sınama kaydı, 723 ana tarama birimi ve P471’in 525 birimi yeniden koşu yapılmadan denetlendi. Beklentiler bilinen TRAIN verisi üzerinde ajan taslağıdır. Bağımsız değerlendirme, eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST yok.
