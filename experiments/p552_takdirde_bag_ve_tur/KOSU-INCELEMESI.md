# P552 incelemesi · 17 yüklem bağlantısı ve bir geri kazanım

**18 eski yanlışın biri düzeldi. İlk doğru seçimlerin 18’i de korundu.** Önceki 142 kontrol ve 489 panel eşleşmesinde kayıp yok.

Koşu raporu (yerel kayıt) · 21 bağlantı (yerel kayıt) · 18 başlangıç çifti (yerel kayıt) · Karar incelemesi (yerel kayıt) · [İnceleme özeti](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

## Tür kararını başlangıç belirliyor

18 kaydın hepsi P547’de doğru ad yolundan sıfat-fiil yoluna geçen örneklerden seçildi. Bunların 16’sı ranker_fit, ikisi fit grubunda. P547’nin iki yolunda fiziksel kimlikler aynı. P552’nin ilk yoldan 18/18 eşleşmesi doğru seçimi koruduğunu gösterir. P547’nin son yolundan başlandığında 1/18 düzeldi. 17 örnekte başlangıçlar farklı sonuç verdi.

| Eski yanlışla başlayan kayıtlar | Konum | Geri alınan |
|---|---:|---:|
| Virgül ve doğrudan yüklem kanıtı | 1 | 1 |
| Virgül var, “yerine” üzerinde durdu | 1 | 0 |
| Virgül yok, doğru yüklemi buldu | 13 | 0 |
| Virgül yok, ad–fiil rekabetinde durdu | 2 | 0 |
| Virgül yok, eksiltili soru | 1 | 0 |

P551 ve P552 aynı 18 yanlış başlangıçta birer eşleşme sağladı. Adresleri farklı.

- “Bıraktığı takdirde, ancak bir mucizeyle yaralanmaktan kurtulabilirdi” örneğinde P552 “kurtulabilirdi”ye ulaştı ve ad yoluna döndü. P551 kuralları bu yüklemi bulamamıştı.
- “Yapmadığı takdirde” için P551’in ad seçimi kaynakla uyuşuyordu ama yüklem dayanağı “onun” idi. P552’de eski yanlışla başlanınca tür düzeltmesi kaybedildi. P551’in 142 kontrolü içinde yer almayan bu kayıt ilk doğru seçimden başlandığında korunuyor.

P552’de 16 virgülsüz koşul için tür değişimi kapalıydı. Geniş ad önerisi seçilmiş 18 örneğin tamamında kaynakla uyumlu görünse de üç eski örnekteki “istedikleri takdirde” için sıfat-fiil eşleşmesini bozardı. Yalnız ad etiketli kayıpların bulunduğu bir gruptan genel bir tür değiştirme kuralı çıkarılamaz.

## Yüklemler ve yerel eylemler

Önceden kaydedilen ajan taslağında 20 açık yüklem bağlantısı var. Aynı konumlarda P551 araması 6/20, P552 17/20. 11 yeni doğru bağlantı var ve önceki altı korundu. Kalan üç konumda seçim ertelendi. Üç ayrı sorunlu konum da yoruma açık üç örneğin dışında. Ek 18 kayıtta 14/17, önceki üçte 3/3. “İsteyeceği için mi?” sorusunda yerel eylem bulundu ve açık çekimli yüklem önerilmedi.

Yerel eylem 20/21. “Geçtiği takdirde” ve “kaldığı takdirde” aynı cümlede farklı “ulaşması” konumlarına (3.97.48/24 ve /38) ve ortak “anlaşılıyor” yüklemine (/40) bağlandı. Yoruma açık üç örneğin tümü taslakla uyumlu. Onlar çıkarıldığında 14/17 çekimli yüklem ve 17/18 yerel eylem eşleşti. Doğru konumlarda kaynak çekimi adaylar arasındaydı. Tek bir çekim yolu seçildiği sonucu çıkarılamaz.

| Ertelenen konum | Beklenen | İzde görülen durum |
|---|---|---|
| 1.15.515/4 · yapmadığı | kararlıydı | “Çekmek yerine,” öbeğindeki “yerine” hem ad hem çekimli fiil adayı taşıyor. Arama iç virgül öncesinde kesildi. Yerel bağ da kaçtı. |
| 3.89.46/6 · oluşmadığı | verdi | “Uygulanabileceği” yerel bağı bulundu. “Fetva verdi” öbeğinde çekimli aday ile ad yarışınca karar ertelendi. |
| 3.92.29/13 · gerektiği | ister | “Kullanabileceği” yerel bağı bulundu. “Bulunmasını ister” sonunda çekimli aday ile ad yarışınca karar ertelendi. |

## Koruma ve öneri

146 kontrol (yerel kayıt) P551 ile birebir aynı. Üç eski koşul 142 korumanın içinde, diğer dört uyuşmazlık sürüyor. P543 A ilk karşılaştırmasına göre dört kazanım korunuyor. 515 panel konumunda (yerel kayıt) iki başlangıçta da kanonik anahtar ve fiziksel diziler aynı. DEV 390/412, P225 web 99/103. 26 uyuşmazlığın 15’inde doğru aday yok. Panelde koşul dalına giren konum yok. Panel gerileme denetimidir.

P553 önerisi aynı 21 örnekte iki kararı ayrı sınamak. Önce iç virgül öncesindeki eylem adı ve cümle sonundaki ad–fiil rekabeti için bağlamı incele. Virgülsüz 13 doğru bağlantıda tür değişimini ayrıca ölç. Açık yüklemi olmayan soruyu, “istedikleri” sıfat-fiilini, “bıraktığı” geri kazanımını ve 18 ilk doğruyu karşılaştırmada tut. 142 kontrol ve 489 panel eşleşmesini aynı yollarda izle. P553 henüz hazırlanmadı.

117 sınama kaydı, 15 paket dosyası, 546 kaynak ve 12 çıktı doğrulandı. Koşu yeniden başlatılmadı. Geliştirme verisi kullanıldı. P21 sabit, P185 deney tabanı. Eğitim, A2 kalibrasyonu, kaynak etiketi ve üretim değişikliği yok. Kapalı TEST açılmadı.
