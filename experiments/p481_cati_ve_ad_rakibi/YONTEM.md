# P481 · Yöntem

## Karar ile ölçümün ayrılması

P480’in 5.913 adresteki 6.834 paket kaydı aynı adaylar ve aynı cümlelerle kullanılır. Başlangıç kümesi her paket ve adres için P480’in son desteğidir. Algoritma önceki görevi, başı, sözcükleri, cümle içi sınırları ve P21 anahtarlarını kullanır. Hedef adresler, kaynak çözümlemeleri, ajan tercihleri ve dört inceleme işareti karar işlevine girmez. Hedef tablosu tarama kapandıktan sonra ölçümde okunur.

## Çatı ve hareket

- İlk karşılaştırma iyelikli sıfat-fiiller içindir. K16.3 ile K17.2’de solda tamlayan adayı ve sağda aynı grupta bir sözcük aranır. K16.2 ile K16.4’te tamlayandan sonra “ve” ya da “veya” ile bağlanıp aynı başı gösteren iki kayıt aranır.
- Ad veya sıfat kökündeki -lAn ile -lA sonlu fiilin edilgen yolu yarışıyorsa, kalan ek dizisi ve son tür eşit olduğunda edilgen yol tercih edilir. Dolaylı adlaşma ancak aynı türetmenin doğrudan adlaşan biçimi de kümede bulunup bu karşılaştırmada elendiyse kaldırılır. İki gerekçe ayrı kaydedilir.
- İkinci karşılaştırma aynı çerçeveyi veya yeterlik taşıyan geniş zaman sıfat-fiilinin ardından ad adayını arar. P473’teki değişim fiilinden ettirgen ve edilgen dizisiyle kurulan yolu, aynı eklerle devam eden uzun gövdenin edilgen okumasıyla karşılaştırır. “Düşürüleceği” iki görevde de izlenir.
- K09.1’de birinci tekil istek, önceki dört sözcükte yön belirteci ve edilgen rakip bir aradaysa P468 hareket fiillerinin çatı eki almamış yollarına bakılır.

Taslak tercihler yalnız eldeki desteği daraltabilir. Tek yol korunur, boş küme doldurulmaz, bütün yolların eleneceği yerde önceki destek korunur. Çatı ve gövde tercihi tek başına anlamı kanıtlamaz.

## Sıfat-fiile rakip okumalar

K16.4 geniş zaman sıfat-fiili önerileri için üç tür karşı kanıt aranır.

- Çoğul ad yolu yanında karşılıklı baş seçimi ve gelecek zaman yüklemi ya da solda belirleyici ve sağda yeni bir tamlayan adayı.
- Sayıdan sonra ad kökü ve -lIk ile kurulabilen ölçü sıfatı.
- Cümle başında bağlaç yolu ve izleyen beş sözcükte aynı öbek içinde koşul çekimi.

Uyarı üretildiğinde eski destek dondurulur. Alternatif anahtarlar P21 adaylarında kalır. “Fiyatlar”, “bulgular” ve iki “dolarlık” kaydı ajan incelemesine ayrılmıştır. Diğer beş kayıt, 389 soru içindeki uyarılar ve bunların dışındaki uyarılar ayrı sayılır. Bu grup insan doğrulaması içermediğinden duyarlılık veya kesinlik hesabına girmez.

## Sayım

365 adreste 389 soru vardır. 383 ilişki uyumu içinde 340 tek yol, 17 çoklu soru, dokuz desteksiz hedef ve yalnız ilişki soran 17 kayıt vardır. İki dayanak ve dört çatı eksiği açık kalır. 24 çiftte görevlere göre yol ayrışması, eski tek yol kaybı, ajan tercihi kaybı ve kaynak yolu kaybı ayrı ölçülür. Bir tercih kaybolduğunda tek yola inmek başarı sayılmaz.

63 kontrol, 95 etkin ek öneri ve P416’daki üç yazım ile 52 eski aday eksikliği ana sayımdan ayrıdır. Önceden incelenmiş TRAIN kayıtlarından bağımsız doğruluk çıkarılamaz. P21, etiketler ve üretim değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanımı yoktur.
