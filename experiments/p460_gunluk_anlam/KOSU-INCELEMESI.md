# P460 · “Günlük” için sıklık, teknik kayıt ve ölçü incelemesi

**10 “günlük + dosya” ve bir “günlük + veri” konumunun tamamında teknik kayıt anlamı önerildi.** “Günlük olarak” cümlesi çıkarıldığında 11 öneri de korundu. Tek tek dış cümle çıkarılınca iki öneri, benzer iki yönerge birlikte çıkarılınca iki başka öneri ertelendi. **Yedi öneri bu iki ayrı kontrolde de korundu.** Tüm dış ad dayanakları çıkarıldığında 11 karar da ertelendi.

[Koşu sonucu](SONUC.md) · 19 konum (yerel kayıt) · İzler (yerel kayıt) · Dayanaklar (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Anlam ile çözümleme nasıl ayrılıyor?

Yedi cümledeki 11 ana örneğin hepsinde sol kaynak anahtarı doğrudan “günlük” sıfatı. P460 teknik kayıt anlamını öbek düzeyinde önerdi. Sıfatın yerine ad seçmedi. Bu 11 konum için bağımsız anlam etiketi yok. Aynı TRAIN belgesinde, tasarım sırasında görülen örneklerde elde edilen öneri sayısı doğruluk oranı olarak yorumlanamaz.

| Ana gerekçe | Konum | Örnek |
|---|---:|---|
| Aynı öbeğin başka hâlde kullanımı | 4 | günlük dosyasının |
| Komşu teknik eylem | 3 | günlük dosyalarını açabilir |
| Eşgüdümlü iki başın paylaştığı eylem | 2 | günlük dosyalarını veya günlük verilerini görüntüleyebilirsiniz |
| Karşıt miktar ve başka hâlde kullanım | 2 | Tek bir günlük dosyasında / Birden çok günlük dosyasında |

Her teknik kayıt önerisi için ayrıca başka bir cümlede ad okumasına izin veren bir kullanım gerekti. Bu koşul [algoritmada](anlam.py) açıkça tanımlı. Salt yerel koşulda 11 erteleme görülmesi bu tasarımın sonucu.

- **Sıklık** 2.1.393/14 adresindeki “günlük olarak görmenizi” kullanımında saptandı. Bu adres ana gruba veya sekiz karşılaştırmaya eklenmedi. [P459’da](../p459_sifat_tamlama/KOSU-INCELEMESI.md) aynı cümle çıkarılınca iki ortak ve on geniş tür önerisi değişmişti. P460’ta sıklık işaretinin başka öbeğe aktarımı baştan kapalı. Bu kontrol, tür seçimi sorununun çözüldüğünü göstermiyor.
- **Ölçü** 2.1.395/11 adresindeki “en çok bir yıllık geçmişini” öbeğinde önerildi. “En çok” süreye üst sınır koyuyor. “Tek bir günlük dosyasında” örneğinde ise “birden çok” ile karşıtlık, sayının dosyayı belirttiği okumasını destekliyor. Her iki cümlede “bir” için kaynak belirleyici (DET) seçmiş. Tek başına bu etiket ayrımı sağlamıyor.
- **Kapsam dışında kalan yedi karşılaştırmada** sol sözcük dönem adından türeme koşulunu karşılamıyor. Üç “güvenlik + günlük” örneğinde “günlük” sağdaki baş. Diğer dört örnek “eski sürümlerinde”, “son sürümünde”, “tek başına” ve “geçmiş verilerini”. Bu kayıtlar yanlış karar veya yeni başarı sayılmadı.

## Hangi dayanaklar gerekli?

| Dışarıda bırakılan kanıt | Korunan teknik kayıt önerisi | Erteleme |
|---|---:|---:|
| Sıklık cümlesi 2.1.393 | 11 | 0 |
| Yalnız 2.1.2596 | 11 | 0 |
| Yalnız 2.1.5605 | 11 | 0 |
| 2.1.2596 ile 2.1.5605 birlikte | 9 | 2 |
| Sayılan ad cümlesi 2.1.2597 | 11 | 0 |
| Eşgüdüm içeren dış cümle | 11 | 0 |
| Bütün dış ad dayanakları | 0 | 11 |

**Karşılıklı sayı desteği.** 2.1.5663/3 “Tek bir günlük dosyasında” ve 2.1.5664/3 “Birden çok günlük dosyasında” aynı başı aynı bulunma hâlinde taşıyor. Biri dışarıda kalınca diğerinde sayının kapsamı açık kalıyor. İki cümle aynı yönergenin farklı koşullarını anlatıyor. Birbirlerini desteklemeleri bağımsız doğrulama sağlamıyor.

**Yinelenen komut.** 2.1.2596 ve 2.1.5605 farklı başlıyor. “Günlükleri veya bir veri kaynağını açın” ile başlayan bölüm sonuna dek aynı. İkisi birden çıkınca yalnız 2.1.2597/15 “günlük dosyasındaki” ve 2.1.2597/26 “günlük dosyalarını” ertelendi. Geriye kalan “birden çok günlük görüntülenirken” dayanağı 2.1.2597/8 adresinde, iki hedefle aynı cümlede. Hiçbir hedef kendi cümlesini dış kanıt olarak kullanmadı.

Tek cümle çıkarma ile ikili çıkarma farklı koşullardır. Yedi sayısı her iki ayrı kontrolde de değişmeyen konumların kesişimidir. İki cümlelik gruba ek olarak üçüncü cümleyi çıkaran yeni bir koşu yapılmadı.

## Beş ad dayanağının kaynakla karşılaştırması

P460 bir çözümlemenin adaylar arasında bulunmasını yeterli görüyor. Bu nedenle her ad dayanağında izin verilen yol ile kayıtlı TRAIN yolunu ayrıca karşılaştırdım.

| Konum | Dayanakta kullanılan yol | Kaynak | Sonuç |
|---|---|---|---|
| 2.1.2596/9 ve 2.1.5605/9 · günlükleri | çoğul + belirtme | çoğul + üçüncü tekil iyelik | İki fark |
| 2.1.2596/17 ve 2.1.5605/17 · günlüklerden | çoğul + ayrılma | çoğul + ayrılma | İki uyum |
| 2.1.2597/8 · günlük | yalın ad | sıfat | Bir fark |

**Üç farkın tümünde her iki seçenek P21’de var.** [P317](../p317_gunlukleri_archive/SONUC.md) ilk iki “günlükleri” için “açın” komutunun nesnesi oldukları gerekçesiyle belirtme önermişti. [P349](../p349_yonetici_gunluk_archive/SONUC.md) kök tercihini ve bu çekim önerisini ayrı kaydetti. İki eski öneri yeniden sayılmadı. “Birden çok günlük görüntülenirken” için yalın ad ile adlaşmış kullanım olasılığı ayrıca incelenmeli.

İki yönergede de aynı cümledeki iki ad dayanağı tek dış tanığa indirgeniyor. İzler her iki hâl adayını içeriyor, hedef başına dayanak listesinde ilk adres görünüyor. Çıkarma denetimi bütün cümleyi kapsadığı için belirtme ve ayrılma okumalarının ayrı etkileri bu sonuçtan belirlenemez.

## Önceki kayıtlar ve ilerleme

| P459 grubu | Teknik kayıt | Ölçü | Kapsam dışı |
|---|---:|---:|---:|
| Altı ortak öneri | 2 | 0 | 4 |
| Dokuz ek öneri | 8 | 0 | 1 |
| Dört açık konum | 1 | 1 | 2 |

Bunlar aynı 19 konumun ikinci gruplamasıdır. P459’un tür kararları aynen taşındı. Üç “performans verilerini” eşleşmesi, 22 ek öneri, iki dış baş ve altı sayı üçlüsünün fiziksel yolları korundu. “Tarihin verilerini”, 51 eski kontrol, sıfat adayı olmayan altı rakip, iki “belirtmedikçe” kaydı ve P416’nın üç yazım ile 52 aday eksikliği ayrı tutuldu.

[P438 ölçütlerine](../p438_dal_denetimi_archive/YONTEM.md) göre yeni bir dalın doğrudan sınaması gerçekleşmedi. K01.1 ve K03.3 kısmi düzeyde kaldı. Eşgüdüm işareti K18.2’nin otomatik doğrulaması sayılmadı. **62 dalın 24’ü kısmi kanıt aldı, 38’i doğrudan sınama bekliyor.** Bekleyen 11 dal yalnız sözdizimi, 19 dal sözdizimi ile anlam veya gönderge, sekiz dal yalnız anlam veya gönderge gerektiriyor. Tam doğrulanmış dal sayısı sıfır.

## P461 önerisi

**K18.2 kapsamında beş “veya” bağlantısında iki ögenin aynı görevle aynı eyleme bağlanıp bağlanmadığını sınayalım.** İki yönergede tekrarlanan “günlükleri veya bir veri kaynağını açın” ve “günlüklerden veya veri kaynağından … ekleyin” dört konum oluşturuyor. Beşinci bağlantı “günlük dosyalarını veya günlük verilerini görüntüleyebilirsiniz”. Üç farklı kalıbı ve beş bağlantıyı ayrı raporlayalım.

2.1.5619’daki “dosyalarını açabilir ve geçmiş verilerini görüntülerken” ayrı eylem kontrolü olsun. 2.1.2597/8’deki sayılan adı ayrıca izleyelim. P460’ın 11 ana ve sekiz karşılaştırma konumunu koruyalım. İki eski belirtme önerisiyle kaynak etiketlerini ayrı karşılaştıralım. K18.2 bir ilişki dalı olduğu için başarıyı aday silmeyle ölçmeyelim.

## Kayıt bütünlüğü

Tarama günlüğünde (yerel kayıt) 52 sınama geçti ve 84 cümlenin izleri kapandı. Durum dosyası güncellenirken erişim hatası oluştu. [Tamamlanan koşunun makbuzu](runs/20261220T125141041119Z/receipt.json) ve tarama izleri (yerel kayıt) karşılaştırıldı. İki iz dosyasının SHA-256 özetleri aynı. 1.220 sözcük, 1.263 kaynak, 16 paket dosyası ve altı çıktı doğrulandı. Sınamalar ve tarama tekrarlanmadı.

Bu inceleme ajan taslağıdır. P21, kaynak etiketleri ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST yok. P461 başlatılmadı.
