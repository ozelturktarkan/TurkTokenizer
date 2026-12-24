# P454 · Araç adlarında sınır ve bağlam incelemesi

[Koşu sonucu](SONUC.md) · Konumlar (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**P453’te ertelenen 13 konumun 12’si ana koşulda kaynakla eşleşti. “Geçerli” adın dışında kaldı.** Önceki 23 tam eşleşmede hem ad aralığı hem önerilen aday listesi aynı. Önceki 16 tek öneri korundu. [P453](../p453_arac_adi/KOSU-INCELEMESI.md) ile aynı 37 konumda 36 tam eşleşme var. Bunların 27’sinde tek öneri, dokuzunda birden fazla yol var.

## Hangi adım ne kazandırdı?

| Birikimli koşul | Yeni eşleşme | Toplam | Tek öneriyle uyum | Tekrarlar ayıklanınca |
|---|---:|---:|---:|---:|
| P453 | — | 23/37 | 16 | 22/36 |
| Adın sol sınırı | 1 | 24/37 | 17 | 23/36 |
| Fiil tabanı ve çatı | 4 | 28/37 | 20 | 27/36 |
| Virgül sonrası | 3 | 31/37 | 23 | 30/36 |
| Aynı adın tekrarı, ana sonuç | 5 | **36/37** | **27** | **35/36** |
| Yalnız ek inceleme için başvuru bağı | 1 | 37/37 | 28 | 36/36 |

Hiçbir adım önceki bir eşleşmeyi veya tek öneriyi kaybetmedi. Tam uyum için hem araç adının iki sınırı hem öneriler arasında kaynak anahtarının bulunması gerekiyor. Tekrarsız ana sayımda 26 tek öneri, dokuz çoklu eşleşme ve bir erteleme var. 2.1.5531/2 ile 2.1.5537/2 aynı metnin aynı konumudur.

**“Geçerli Performans İzleyicisi”** için 2.1.384/2 konumunda sol sınır 0’dan 8’e geçti. Bitiş 29’da kaldı. “Geçerli”nin yalın sıfat adayı kaynakla uyumlu. “Performans İzleyicisi” için sekiz başka cümle metninde dayanak bulundu. Birden fazla başlangıcı olan diğer dokuz uzun öbeğin hiçbiri kısalmadı. Sıfatın tam olarak hangi başa bağlandığı bu koşuda ölçülmedi.

**Fiil ve çatı** adımı “Düzenleyicisi açılır”, “İzleyicisini başlatın”, “İzleyicisi etkinleştirilmişse” ve “İzleyicisi etkinleştirildiğinde” bağlantılarını geri getirdi. Dört fiil dayanağının anahtarı da kaynağa uyuyor. “Başlatın” için “başla” kökü, ettirgenlik ve çoğul emir aynı yolda. Araç adındaki belirtme eki fiziksel yolda kaldı.

**Virgül sonrası** üç adreste “sistem”, “sistemin” ve “verilerini” teknik dayanak oldu. **Tekrar** aşaması 2.1.1397/7, 2.1.1833/1, 2.1.2441/8, 2.1.5522/2 ve 2.1.5684/1 konumlarını geri getirdi. İzlerde (yerel kayıt) her tanık listesinde aynı metnin kopyaları bir kez sayıldı. Hedefin kendi metni kullanılmadı. Bütün aşamalardaki 48 tanık bağlantısı daha önce eşleşmiş 21 farklı adrese dayanıyor. Bunların tümü aynı TRAIN belgesinde. Bağımsız doğruluk veya yeni belgelere genelleme sonucu çıkarılamaz.

## Açık kalan “Olay İzleyicisi”

2.1.5546/1 için ana koşul kararı erteledi. “Olay İzleyicisi hakkında daha fazla bilgi için bkz.” cümlesinin ad aralığı doğru. Ek başvuru koşulunda 2.1.5531/2 ile 2.1.5539/10 adreslerindeki **Kapanma Olayı İzleyicisi** kullanımları tek bir “izle + yici + si” önerisini destekliyor.

[P314 incelemesinde](../p314_olay_izleyicisi_archive/SONUC.md) bu kısa adın çevresinde “Olay Görüntüleyicisi” de geçiyor. 2.1.5524/1’deki ikinci kısa yönlendirme “Olay İzleyicisi’ni kullanma hakkında” biçiminde ve aday listesi boş. İki yönlendirmede de “bkz.” hedefi görünmüyor. Ek öneri biçim açısından uyumlu olsa da kısa adın hangi programı gösterdiği açık. Adlar birleştirilmedi ve ek eşleşme ana hesaba alınmadı.

## Hedef doğru, yardımcı çözümleme farklı

Sekiz doğrudan dayanağın yedisinde kayıtlı anahtar P435 kaynağıyla aynı. İstisna 2.1.5644/1 için kullanılan **“performans verilerini”** öbeğindeki 2.1.5644/4 konumu.

- [Bağlam kodu](bag.py) “veri” köküyle başlayıp ad olarak biten ilk uygun anahtarı kaydetti. Bu yol fiilleşme, sıfat-fiil, sıfır geçiş, ikinci tekil iyelik ve belirtme içeriyor.
- Kaynakta “veri + ler + i + ni” var. Çoğul, üçüncü tekil iyelik ve belirtme aynı adayda. Kaynak anahtarı P21’in sekiz adayı arasında mevcut.
- [P315](../p315_performans_guvenilirlik_archive/SONUC.md) kaydındaki “Performans İzleyicisi” hedefi eşleşiyor. Yardımcı sözcüğün tam çözümlemesi ayrıca sınanmalı. Kök eşleşmesi, iyelik ve nesne ilişkisini doğrulamıyor.

## Koruma ve açık işler

- Kontrollerde (yerel kayıt) 47 boş liste ve iki “Okuyucusu’nun” kök eksikliği değişmedi. “Görev Zamanlayıcısı” ve “sürücüler” de korundu. Hedefler dışındaki ad sınırlarında veya önerilerde değişiklik yok.
- 37 ana konumdaki 242 özgün aday ve tüm kaynak yolları korundu. Sekiz “Görüntüleyicisi” konumunda ikişer, “Düzenleyicisi” konumunda üç öneri var. Bu dokuz kök ayrımı açık.
- [P438 ölçütüne](../p438_dal_denetimi_archive/YONTEM.md) göre K19.1 yine kısmi kanıt düzeyinde. Aynı dal ikinci kez sayılmadı. 62 dalın 17’sinde kısmi kanıt var. Doğrudan sınama bekleyen 45 dalın 13’ü yalnız sözdizimi, 32’si anlam veya gönderge kanıtı da gerektiriyor. Tam doğrulanmış dal sayısı sıfır.

## P455 önerisi

Aynı metinlerdeki **altı “verilerini”, beş “verileri” ve bir “verilerinin”** konumunu K04.1 ve K04.3 için birlikte inceleyelim. 10 cümledeki bu 12 adresin her birinde sekiz aday var ve kaynak yolu mevcut. İyelik, belirtme ve sözcüğü yöneten eylemi birlikte değerlendirelim. “Verilerinin” ilgi hâli kontrolü olsun. 2.1.379/5’te “günlük verileri kaynağına” içindeki görevi sırf kaynak belirtme gösteriyor diye varsaymayalım. P454’te korunan eşleşmeleri ve kontrolleri ayrı izleyelim. “Olay İzleyicisi” başvurusunu belirsiz gönderge olarak saklayalım.

[Koşu makbuzu](runs/20261218T214534258307Z/receipt.json), 1.076 kaynak, 15 paket dosyası, altı çıktı ve 40 yapay sınama kaydı doğrulandı. Deney tekrarlanmadı. P455 başlatılmadı. P21 ve etiketler korundu. Eğitim, kalibrasyon ve kapalı TEST yok.
