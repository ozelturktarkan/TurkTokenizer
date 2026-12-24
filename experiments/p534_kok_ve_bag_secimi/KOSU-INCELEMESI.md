# P534 · 62 kazanım, 18 kayıp ve 44 net eşleşme

**Ortak koşul (ek34) 6.856 eşleşmeyle en yüksek toplamı verdi.** P533 ekli kök koşulunun 6.812 eşleşmesinden 6.794’ünü korudu. Koruma hedefinin tamamına ulaşılamadı. Dar koşul (dar34) üç kayıpla 6.851’e çıktı. Sonraki karşılaştırmada ortak koşulun 6.856 eşleşmesini temel alıp dar koşulun daha iyi olduğu 15 adresi ayrıca izlemeyi öneriyorum. Üretim kararı değişmedi.

[Koşu raporu](SONUC.md) · Yedi koşul (yerel kayıt) · 36 farklı seçim (yerel kayıt) · 134 inceleme konumu (yerel kayıt) · Koruma grubu (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

## Aynı başlangıçtan yedi koşul

| Koşul | Geri / 52 | Ek / 46 | Diğer / 18 | Korundu / 6.812 | Kayıp | Başka yanlış | Puan dışı değişim | Net | Toplam |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P533 ekli kök | 0 | 0 | 0 | 6.812 | 0 | 0 | 0 | 0 | 6.812 |
| P532 | 52 | 0 | 0 | 6.714 | 98 | 9 | 1 | −46 | 6.766 |
| P533 ortak | 0 | 46 | 0 | 6.766 | 46 | 6 | 0 | 0 | 6.812 |
| Kök denetimi | 17 | 0 | 0 | 6.802 | 10 | 0 | 0 | +7 | 6.819 |
| Bağ denetimi | 0 | 43 | 2 | 6.804 | 8 | 1 | 0 | +37 | 6.849 |
| Dar ortak | 9 | 31 | 2 | 6.809 | 3 | 0 | 0 | +39 | 6.851 |
| Ortak | 17 | 43 | 2 | 6.794 | 18 | 1 | 0 | **+44** | **6.856** |

P533’ün iki 6.812 kümesi farklı adreslerden oluşuyor. P534 ortak seçim, ekli kökün 6.794 ve ortak koşulun 6.799 eşleşmesini korudu. Bunlar örtüşen kümelerdir. Yalnız ekli kökün kazandığı 46 konumun 38’i, yalnız ortak koşulun kazandığı 46 konumun 43’ü eşleşti.

## 260 konumun dağılımı

| P533 kararları | Konum | Ekli kök doğru | Dar doğru | Ortak doğru | Ortak kazanç | Ortak kayıp | Ortak yanlış |
|---|---:|---:|---:|---:|---:|---:|---:|
| Aynı değişim | 159 | 97 | 104 | 104 | 17 | 10 | 54 |
| Farklı seçim | 98 | 46 | 76 | 81 | 43 | 8 | 17 |
| Eşit kanıt | 3 | 0 | 2 | 2 | 2 | 0 | 1 |
| **Toplam** | **260** | **143** | **182** | **187** | **62** | **18** | **72** |

“Sorumluluğu” konumu kaynak türü eksik olduğu için puan dışında kaldı. 260 konumda 187 eşleşme, 72 uyuşmazlık ve bu tek eksik var. Odak dışındaki 6.669 eşleşme sabit kaldı. İki dalda 435 uyuşmazlık 391’e, ana alanda 820 uyuşmazlık 776’ya düştü. 391’e ayrı tutulan 373 gelecek konumu ile diğer 12 uyuşmazlık eklenince 776’ya ulaşılıyor.

Dar ve ortak koşullar 45 değişimde aynı yolu seçti. Bu değişimlerde 42 kazanım ve üç kayıp görüldü. Üç ortak kayıp “çok ileride”, “bir hesaplamayı” ve “bu sözleşmede” örneklerinde oluştu. Ortak koşulun değiştirdiği 36 ilave seçimde (yerel kayıt) 20 kazanım, 15 kayıp ve bir farklı yanlış var. İki koşul arasındaki net beş eşleşme farkı buradan geliyor. K02.2’de dar koşul üç, K04.2’de ortak koşul sekiz eşleşme önde. Bunlar aynı TRAIN kayıtları üzerinden gözlemlenen farklar.

## Hangi kararlar etkili oldu?

- **Kök ve türetme.** -lık ailesinde doğrudan ad köküne dönen 13 kararın K04.2’deki dördü eşleşti. K02.2’deki dokuz kararın biri eşleşti, sekizinde önceki eşleşme kaybedildi. Yedi kayıp “değişiklik” ailesinde, biri “büyüklüğe” örneğinde. “Bu ortaklığa” için ad köküne dönüş eşleşti. Bir belirleyicinin varlığı veya bir kökün çekim çeşitliliği tek başına kesin sınır vermiyor.
- **Komşu etkisi.** Altı “düğmeyi” kaydında “tıklatın” önündeki üç karar ad köküne dönerek eşleşti. “Kullanılabilir hale getirmek” önündeki üç karar açık kaldı. Aynı yazımın tekrarlarını bağımsız genelleme kanıtı saymıyoruz.
- **28 sağ komşu.** Ekli kökte 19, dar koşulda 21, ortak koşulda 22 eşleşme var. Ortak koşuldaki dokuz değişimin altısı kazanım, üçü kayıp. “Kamyonu sürmesini” ile “sorunu izlemesine” iki koşulda da eşleşti. “Futbolu bırakmasından sonra” ve “görevi bırakmasından sonra” örneklerinde ortak koşul belirtme seçti. Kaynak ilkine iyelik, ikincisine belirtme veriyor. İlk kayıttaki olası etiket sorununu bağlamla ayrıca incelemek gerekir. Otomatik düzeltme yapılmadı.
- **Üç eşitlik.** “Tahta parçası” ve “ilke ayarını” kaynakla eşleşti. “Arama terimi” için ara + ma ad-fiil yolu önerilerde bulundu. Eşit kanıt nedeniyle önceki seçim korundu. “İşinin ehli” ise eski sekiz etiket şüphesi içindeki tek farklı yanlışa geçiş. Sekiz konum da sayımda kaldı.

## P535 önerisi

Ortak koşulun 62 yeni kazanımı ve 72 açık konumu 134 adreslik tek karşılaştırmada (yerel kayıt) izleyelim. K02.2’de 89, K04.2’de 45 konum ve toplam 99 ayrı yazım var. Geri kalan 126 odak konumunda 125 sabit eşleşme ve bir aday eksiği var.

| Ölçüm grubu | Sayı | İnceleme |
|---|---:|---|
| Yeni kazanım | 62 | 17 geri kazanım, 43 ek eşleşme ve diğer iki kazanım korunsun |
| Yeni kayıp | 18 | Dar koşulun koruduğu 15 eşleşme ile iki koşulun kaybettiği üç seçim ayrı izlensin |
| Eski hedeflerde açık | 38 | İlk 52’den kalan 35 ve ilk 46’dan kalan “doktora”, “iyiler”, “talebi” |
| Diğer açık | 16 | “Arama” eşitliği ve sınırlı öneri kümesinin dışındaki 15 örnek |

72 açık konumun tümünde kaynak yolu P21 adayları arasında. Bunların 56’sında yedi koşuldan en az biri kaynak yolunu seçmiş. “Arama”da aday önerilmiş fakat seçilmemiş. Kalan 15’inde kaynak yolu P532 seçimi ve P533 kural önerilerinin birleşiminde bulunmuyor. Örneğin “sessizliğe” için daha derin bir türetim, “karşılaştırması” için ettirgen çatı yolu mevcut. Bu 15 örnekte yalnız eski seçimler arasında geçiş yapmak yeterli olmayacak.

Kök sınırını belirleyici ve tamlayan bağlamlarıyla karşılaştıralım. Sınırlı öneri kümesi yetmediğinde P21’in mevcut yollarından dış çekimi koruyan alternatifleri araştıralım. Etiket ve adres bilgisini yalnız ölçümde kullanalım. 134 adres değerlendirme için ayrıldı. Aynı kuralların 5.828 tek öneriye etkisi ve 295.907 uygun konumda önceki kararların korunması yeniden ölçülmeli.

## Doğrulama ve kapsam

Koşu `20261222T202155390962Z` tamamlandı. 70 yapay sınama, 43 çıktı, 16 paket dosyası, hazırlık ve tarama özetleri doğrulandı. 27.512 cümlenin uygun konumları ve 31.936 ayrıntılı kayıttaki P533 alanları aynı kaldı. 284.294 dış konumda, 373 ayrı kontrolde veya 100 çelişkide seçim değişmedi. 1.834 kişi kontrolünde kayıp yok. 41 zarf kontrolünde 10 fark, 257 seçici eşleşmesinde iki eski risk devam ediyor.

Ana alanda kaynak adayı bulunan 7.632 tek öneride eşleşme %89,26’dan %89,83’e yükseldi. Tüm taramada 8.817 puanlanabilir tek önerinin 7.695’i eşleşti (%87,27). 282.710 konumda bu kurallar öneri vermedi. Ölçüm daha önce incelenmiş TRAIN verisine aittir. Görülmemiş sözcükler ve bağımsız genelleme ölçülmedi. İncelemede deney tekrar çalıştırılmadı. Eğitim, kalibrasyon, etiket değişimi ve kapalı TEST erişimi yok.
