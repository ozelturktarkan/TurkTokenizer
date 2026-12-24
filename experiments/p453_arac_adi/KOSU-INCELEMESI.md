# P453 · K19.1 koşu incelemesi

[Koşu sonucu](SONUC.md) · 86 konum (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**Ad sınırı ve kaynak yolu 37 konumun 36’sında birlikte eşleşti. Teknik bağlam zorunlu tutulduğunda 23 eşleşme kaldı.** Bağlam koşulu 13 doğru eşleşmeyi erteledi. Bir sınır hatasını düzeltemedi ve birden fazla aday arasından seçim yapmadı. Bu bulgu, teknik ipucunu destekleyici kanıt olarak sınamayı gerektiriyor. Koşuda hiçbir aday silinmedi.

## Üç koşulun farkı

| Koşul | Uyum | Tek uyumlu öneri | Birden fazla uyumlu yol bulunan konum | Sınır farkı | Erteleme |
|---|---:|---:|---:|---:|---:|
| Fiil kökü ve V_AGENT | 37 | 28 | 9 | Ölçülmedi | 0 |
| İyelik ve ad sınırı | 36 | 27 | 9 | 1 | 0 |
| Teknik bağlam da zorunlu | 23 | 16 | 7 | 1 | 13 |

İlk satır kaynak yolunun koşullu adaylar içinde bulunmasını ölçer. Diğerlerinde adın iki sınırı da arşivle uyuşmalıdır. 24 bağlam önerisinin tamamı kaynak yolunu içeriyor. Bunların birinde öbek genişlediği için tam eşleşme sayısı 23. İzlerde (yerel kayıt) teknik ipucu bulunan konumların hiçbirinde bir önceki aşamadaki aday listesi daralmadı. Ertelenen 13 konumun 11’inde önceki koşulda tek uyumlu öneri vardı.

[Önceden ayrılan](../p452_fiil_tabani/KOSU-INCELEMESI.md) 37 ana konum tek belgedeki olumlu TRAIN örnekleri. 2.1.5531/2 ile 2.1.5537/2 aynı metinde aynı konumu tekrarlıyor. Tekrar bir kez sayıldığında biçim uyumu 36/36, ad sınırıyla birlikte 35/36, bağlamla birlikte 22/36. Doğal olumsuz örnekler bulunmadığından genel yanlış kabul oranı ölçülmedi.

## Tek sınır farkı

**2.1.384/2 · “Geçerli Performans İzleyicisi görünümündeki sayaçlardan…”** Başlangıç için 0 ve 8, bitiş için 29 bulundu. En uzun öbek seçilince “Geçerli” adın içine girdi. Bu sözcüğün özel ad adayı var, kaynakta sıfat olarak geçiyor. Doğru “Performans İzleyicisi” aralığı [8, 29) zaten seçenekler arasında.

On konumda birden fazla başlangıç var. Dokuzunda en uzun öbek doğru. Her zaman en kısa öbeği almak “Grup İlkesi Nesne Düzenleyicisi” ve “Kapanma Olayı …” yapılarının başını keser. Önerim, ilk sözcüğün sıfat okumasını ve kalan ad dizisinin başka cümlelerde bağımsız kullanımını birlikte sınamak. “Geçerli”nin tam olarak hangi başı nitelediği bu koşuda ölçülmedi.

## 13 erteleme

Aşağıdaki ayrım kayıtlı metinler (yerel kayıt) ile aday izlerinin incelemesidir. Önerilen düzeltmelerin kaç konum kazandıracağı henüz ölçülmedi.

| İnceleme grubu | Konum | Bulgu |
|---|---:|---|
| Türetim ve çatı | 3 | 2.1.2464/1, 2.1.5511/2 ve 2.1.5534/2. “Başlatın” ve iki “etkinleştir-” biçiminde yüzeydeki fiil tabanı ile kök etiketi ayrılıyor. |
| Araç adının hemen ardından virgül | 3 | 2.1.5644/1, 2.1.5617/1 ve 2.1.5655/1. “Verilerini”, “sistem” ve “sistemin” virgülden sonra kalıyor. |
| Diğer bağlamlar | 7 | 2.1.2102/3, 2.1.1833/1, 2.1.2441/8, 2.1.5522/2, 2.1.5546/1, 2.1.1397/7 ve 2.1.5684/1. “Açılır”, “destekler”, “hakkında” ve daha uzaktaki ipuçları gibi farklı yapılar var. |

**“Performans İzleyicisini başlatın”** için “İzle + yici + si + ni” fiziksel parçaları ve “Performans İzleyicisi” aralığı doğru. Belirtme eki adın dışında. [Bağlam kodu](bag.py) “başlat” kökünü ararken P21 “başla + t” yolunda ettirgenlik ve çoğul emir veriyor. “Etkinleştirilmişse” ve “etkinleştirildiğinde” için de “etkin” sıfatına fiilleşme, ettirgenlik ve edilgenlik ekleniyor. Fiil tabanının nasıl oluştuğunu izlemek, kök listesine yeni sözcükler eklemekten daha geniş bir sınama sağlar.

## Rakipler ve dayanaklar

- Ana gruptaki 242 aday korunmuş. 37 kaynak yolunun fiziksel parçaları arşivle aynı. Her konumda aynı iyelik ve dış ek altında addan fiil, özel addan fiil ve sıfattan ad yolları da var. Aile sayıları örtüşüyor.
- Sekiz “Görüntüleyicisi” konumunda “görüntüle” ve “görün” başlangıçlı iki fiil yolu, bir “Düzenleyicisi” konumunda “düzenle” ve “düz” başlangıçlı üç yol biçim koşulunu geçiyor. Bağlamda kalan yedi çoklu eşleşmenin tamamı “Görüntüleyicisi”. Kök belirsizliği sürüyor.
- Kaynak etiketleri yalnız inceleme sırasında karşılaştırıldı. 24 bağlam önerisinin 23’ünde en az bir ipucunun tam anahtarı kaynakla uyuştu. 2.1.6636/3’te “Güvenlik günlüğünü” içindeki ipucu “günlük” köküne dayanıyor. Kaynak “gün” kökü ve yapım eki kullanıyor. Hedef araç adının sınırı ve yolu bu konumda doğru.
- Hedef dışı 22 biçim eşleşmesinin (yerel kayıt) yalnız birinde bağlam önerisi geldi. 2.1.1819/4’te “Görev Zamanlayıcısı” için “zamanla + yıcı + sı” kaynak yoluyla uyumlu. Aynı cümledeki “Olay Görüntüleyicisi” ve “Görev Zamanlayıcısı” aynı “aracı” sözcüğünü dayanak aldı. İkinci aracın bağı ayrıca incelenmeli. İki bağımsız ipucu sayılmadı.
- 2.1.2928/1’de “Bağlı sürücüler” için kaynak “sürücü” adını ve çoğulu kullanıyor. Koşullu fiil yolları bu anahtarı içermiyor. Hazır ad adayı korundu ve araç adı önerilmedi. Bu örnek tek başına türetimi zorlamaya karşı yararlı bir kontroldür.

## Payda dışındaki 49 kontrol

Kontrol kaydında (yerel kayıt) 47 boş aday listesi ve iki kök eksikliği var. “Ekran Okuyucusu’nun” örneklerinde ad sınırı, iyelik ve ilgi dizisi uyuyor. P21’de “okuyucu” özel ad kökü var, kaynak “oku + yucu” bekliyor. 49 konumda da bağlam önerisi yok. Bunlar seçici hatası veya ana grup başarısı sayılmadı.

2.1.5619 ile 2.1.5623 kayıtlarında ilk “İzleyicisi’nde” boş liste kontrolünde, ikinci “İzleyicisi” ise ana grupta eşleşti. [P416’daki](../p416_ortak_morfolojik_kurallar_archive/KONTROLLER.md) üç yazım ve 52 eski aday eksikliğiyle bu 86 adres kesişmiyor. Komşu “Güvenlilirlik” değiştirilmedi.

## Dal durumu ve P454 önerisi

[P438 ölçütüne](../p438_dal_denetimi_archive/YONTEM.md) göre K19.1 kısmi kanıt aldı. 62 dalın 17’sinde kısmi kanıt var. Doğrudan sınama bekleyen 45 dalın 13’ü yalnız sözdizimi, 32’si ayrıca anlam veya gönderge kanıtı gerektiriyor. Tam doğrulanmış dal yok.

**P454 için öneri** — Aynı 37 konumda 13 ertelemeyi ve bir sınır farkını birlikte ele alalım. Bağlamı destekleyici kanıt olarak sınayalım. Türemiş fiil tabanlarını, virgül sonrasındaki bağlantının aynı öbeğe ait olup olmadığını ve adın başındaki sıfatı denetleyelim. Mevcut 23 tam eşleşmeyi, 16 tek uyumlu öneriyi ve 49 ayrı kontrolü izleyelim. “Görev Zamanlayıcısı” ve “sürücüler” ek kontrol olarak kalsın. Kişi ve araç karşı örneklerinde yanlış kabul ölçülsün.

[Koşu makbuzu](runs/20261218T213114182817Z/receipt.json), 1.049 kaynak, 15 paket dosyası, altı çıktı ve 36 sınama kaydı doğrulandı. Deney tekrarlanmadı. P454 başlatılmadı. P21 ve eğitim verileri değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
