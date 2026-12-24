# P527 · Gelecek zaman ve sıfat-fiil sonuç incelemesi

**530 hedefin tamamında kaynak yolu P21 adaylarında, P527 rakip listesinde ve izinli yollarda vardı.** Ek koşul 79 uyuşmazlığı düzeltti ve önceki 20 eşleşmeyi kaybetti. Net artış 59. Dar koşulun net artışı 33, kaybı dört. 6.602 eşleşmenin tümünü koruma hedefine iki koşulda da ulaşılamadı.

[Koşu raporu](SONUC.md) · Kaynak yoluna erişim (yerel kayıt) · 38 inceleme konumu (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

## İki koşulun karşılaştırması

| Ölçüm | P526 dar | P527 dar | P527 ek |
|---|---:|---:|---:|
| 530 örnekte düzelen | 0 | 37 | 79 |
| Önceki yanlış yolu koruyan | 530 | 487 | 433 |
| Başka bir yanlışa geçen | 0 | 6 | 18 |
| 530 örnekte kalan yanlış | 530 | 493 | 451 |
| Korunan / 475 etkin | 475 | 471 | 455 |
| Korunan / 6.127 sabit | 6.127 | 6.127 | 6.127 |
| Toplam korunan / 6.602 | 6.602 | 6.598 | 6.582 |
| Yeni kayıp | 0 | 4 | 20 |
| Önceki yedi kayıptan geri gelen | 0 | 0 | 0 |
| Net değişim | 0 | +33 | +59 |
| Doğru tek öneri / 7.632 | 6.602 | 6.635 | 6.661 |
| Kaynak uyumu | %86,50 | %86,94 | %87,28 |

Dar koşulun 47 değişikliği ek koşulda aynı kaldı. Ek koşulun ilave 70 değişimi 42 düzeltme, 16 kayıp ve 12 farklı yanlış getirdi. İki koşul arasındaki net fark +26. Erteleme yok. Oranlar yalnız dört daldaki puanlanabilir tek önerilere aittir. Mevcut TRAIN üzerinde yapılan bu karşılaştırma bağımsız model başarısını ölçmez.

## 530 hedefte karar nerede değişti?

| Kaynak yolu | Hedef | Adaylarda / rakiplerde / izinli | Dar doğru | Ek doğru | Ek farklı yanlış | Ek aynı yanlış | Ek kalan |
|---|---:|---:|---:|---:|---:|---:|---:|
| Çekimli gelecek | 312 | 312 / 312 / 312 | 15 | 34 | 8 | 270 | 278 |
| Adlaşmış gelecek | 183 | 183 / 183 / 183 | 12 | 31 | 4 | 148 | 152 |
| Farklı kök | 35 | 35 / 35 / 35 | 10 | 14 | 6 | 15 | 21 |
| **Toplam** | **530** | **530 / 530 / 530** | **37** | **79** | **18** | **433** | **451** |

Aynı seçim sorunu hem hedeflerde hem koruma grubunda görülüyor. **360 hedefte yalnız bir rakip** vardı. Ek koşul 38’ini seçerek düzeltti. Kalan 322’sinde önceki sıfat-fiil yolu saklandı. Öte yandan 475 etkin doğrunun 369’unda da yalnız bir rakip vardı. Yedi kayıp bu gruptan geldi. Tek rakip bulunması karar değiştirmek için yeterli kanıt sağlamıyor.

Değişmeyen 433 yanlışın (yerel kayıt) 214’ünde kural ek dayanak bulmadı. 110’unda genişleyen ad öbeği, 58’inde zaman veya tarz bildiren baş, 51’inde çoğul baş dolayısıyla önceki yol korundu. Bu dağılım kaydedilen karar gerekçelerine dayanıyor.

## Hangi seçimler riskli?

Aşağıdaki gruplama P527 ek koşulunun **seçtiği yeni yola** göredir. Üstteki tablo özgün kaynak yoluna göre düzenlenmiştir.

| Yeni yol | Değişen | Düzeldi | Eski doğru kaybı | Farklı yanlış | Net |
|---|---:|---:|---:|---:|---:|
| Çekimli gelecek | 36 | 34 | 2 | 0 | +32 |
| Adlaşmış gelecek | 47 | 31 | 7 | 9 | +24 |
| Farklı sözlük kökü | 34 | 14 | 11 | 9 | +3 |
| **Toplam** | **117** | **79** | **20** | **18** | **+59** |

- 20 kaybın 11’i farklı kök seçiminden geldi. Özellikle “Eksiz sözlük adı olasılığı” kuralı 19 kez kararı değiştirdi. Dört eşleşme kazandı, dokuz eşleşme kaybetti ve altı başka yanlış üretti. Bu kuralın başka bir yanlış yola geçirdiği altı konum da otomobil bağlamındaki “silecek” örnekleridir.
- Birinci tekil kişi ve bağımsız gelecek kuralının 13 seçimi de kaynakla eşleşti. “Yapacağım işin” gibi örneklerde kaynakla uyuşan çekimli gelecek okuması ayrıca incelenmeli. Sağdaki adın nitelenmesi de olası.
- “Olacakları”, “ulaşabilecekleri” ve “dönecekleri” örneklerinde adlaşma seçildi. Kaynaktaki çoğul ve dış hâl veya iyelik dizisi tam olarak yakalanmadı. Bunlar farklı yanlış sayıldı.

## Kaynakta ayrıca incelenecek örnekler

Karşılaştırmalı örnekler (yerel kayıt) aynı TRAIN kayıtlarından seçildi. Aşağıdaki yorumlar ajan taslağıdır. Kaynak etiketleri ve puanlar değiştirilmedi.

- “Sen de gelecek misin?” için kaynak sıfat-fiil, “Trene yetişmeyecek misin?” için çekimli gelecek veriyor. İkisinde de kişi işareti soru parçacığının üzerinde. İlkinde ek koşulun çekimli okuması kayıp, ikincisinde kazanım sayıldı.
- “Silecek suyu” ve “silecek süpürgesi” gibi altı araç bağlamında kaynak sil- fiilinin gelecek zamanını, P527 ek ise araç adını seçti. Bu altı örneğin P526’daki sıfat-fiil yolu da kaynakla uyuşmuyordu. Bunlar yeni koruma kaybı değildir.
- “Gizli olacağı anlamına gelir” ile “etkilenebileceği anlamına gelir” örneklerinde ek koşul adlaşma seçti. Kaynak ilkini sıfat-fiil, ikincisini adlaşma olarak veriyor. Etiketleme ayrımı incelenmeli.
- “Gelecek çarşamba” örneğinde ek koşul eksiz ad seçti. Gün bildiren sağ komşu, zaman nitelemesini destekliyor. “500 kişi alacak Hürriyet…” örneğinde olası metin sınırı ayrıca değerlendirilmeli. Buradaki “alacak” seçimi, seçici zaten doğruyken ek koşulun getirdiği tek yeni ters öneri oldu.

## Kontroller ve kalan kapsam

- 14 tartışmalı çoğul başta (yerel kayıt) hiçbir yol değişmedi. Yedi eski eşleşme korundu, yedi kayıp açık kaldı. 13’ünde çoğul baş, birinde zaman veya tarz başı gerekçesi kaydedildi. Yedi koruma 475’in içindedir ve ikinci kez sayılmadı.
- İki etkin kök eksikliği “yatıracakları” ve “Dayanılacak” değişmedi, puan dışında kaldı. Önceki beş eksik de aynı kaldı. Dokuz eski incelemede dört kaynak eşleşmesi var. Sekiz eski taslağın tamamı önceki öneriyle uyumlu, özgün kaynakla farklı kaldı.
- Ana gruptaki **971 yanlış tek öneri** 433 değişmeyen hedef, 18 farklı yanlış, 20 yeni kayıp, yedi eski çoğul baş kaybı, 452 diğer eski yanlış, 33 eski açık ve sekiz eski inceleme olarak ayrılıyor. K16.2 dalındaki sayı 543’ten 484’e indi. Diğer dallarda K02.2 için 250, K04.2 için 231, K15.3 için altı yanlış kaldı.
- 295.907 uygun konumda P526 temel izleriyle fark sıfır. 284.294 dış konumda karar değişmedi. 100 çelişki sürüyor. Tüm taramadaki 8.817 puanlanabilir tek öneride 7.500 kaynak eşleşmesi var (%85,06). 282.710 konumda bu kurallar sessiz.
- 1.834 kişi kontrolünde kayıp yok. 41 eski zarf kontrolünde 10 fark ve 257 eski seçici eşleşmesinde iki risk sürüyor. 17 eski riskin 16’sı eşleşiyor. 908 karşılaştırılabilir seçici konumunda ek koşul dokuz ters öneriyi giderdi, bir yeni ters öneri üretti. Toplam 113’ten 105’e indi. Seçicinin farklı yol önerdiği 14 konumda ek koşul kaynakla eşleşti.
- Kullanıcı koşusunda 63 yapay sınama geçti. 4.186 kaynak, 16 paket dosyası ve 21 çıktı doğrulandı. Tarama 51,1 saniye, kaynak ölçümü 14,6 saniye sürdü. İnceleme sırasında deney tekrarlanmadı. Üretim, P21 ve etiketler korunuyor. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.

## P528 için öneri

P527 ek koşulunu karşılaştırma temeli alalım. 20 yeni kayıp ve 18 farklı yanlışı (yerel kayıt) tek deneyde inceleyelim. 38 konumu belirlemek için kaynak etiketlerinin kullanılması yalnız ölçüm aşamasında kalmalı. Karar, P527 ek koşulunun yol değiştirdiği 117 konumun tamamında aynı kurallarla sınanmalı. 38 konumun 20’sinde başka kök, 16’sında adlaşma, ikisinde çekimli gelecek seçilmiş.

Öncelik eksiz sözlük adı ile niteleyici ayrımı, adlaşma sonrasında çoğul ve hâl ekleri ve soru parçacığının kişi işareti olsun. Kaynakla uyumu tartışmalı örnekleri ayrı gösterelim. 6.661 eşleşmenin (yerel kayıt) 79’u etkin kazanım, 6.582’si önceki koruma. 14 çoğul başı ayrıca izleyerek 295.907 konumu yeniden denetleyelim. 433 değişmeyen hedefin büyük bölümünde sıfat-fiili korumaya yol açan bağlamı sonraki toplu inceleme için saklayalım.
