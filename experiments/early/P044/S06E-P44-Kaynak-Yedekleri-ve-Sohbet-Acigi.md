# P44 — Kaynak yedekleri ve kalan sohbet açığı

**Üç yedek kaynak incelendi; iki alıntının bağlamı tamamlandı ve bir yazı dizisinin iki bölümü tek kaynak ailesine bağlandı. Yeniden örtüşme denetiminden geçen çalışma önerisi81 metin içeriyor. Sohbet alanında üç kaynak hâlâ eksik; 84 tamamlandı veya bağımsız değerlendirme hazır iddiası yok.**

P21 seçimi, A1 adayları, A3 puanları, A2 eşikleri, bütün345.127 ID, sözlük, BPE ve ham sınırlar sabit kaldı. P8–P43 makbuzlu kaynak/veri/sonuçlar korundu. Model çalıştırılmadı, eğitim veya kapalı TEST erişimi yapılmadı. Bu aşama yalnız kaynak kalitesini ve inceleme paketini düzenler.

## Uygulanan kaynak düzeltmeleri

| Öneri | İşlem | Son ham metin |
|---|---|---|
| Vikipedi: Köy çeşmesi / Haziran2020 | İlk imzalı iletinin eksik üç paragrafı eklendi. Kaynak blok0–4 tek ileti; blok5 başka yazarın yanıtı. Alıntı ve imza aynen korunuyor. |270 sözcük; tam ileti için uzunluk istisnası|
| Pardus19 için Yeni Güncellemeler Yayımlandı | Komut, açıklama ve duyurulan listenin bütün maddeleri alındı; blok0–16 kaynak metninin tamamı. |142 sözcük|
| Bilgisayarı CD/DVD ya da USB bellekten başlatmak | İki açıklama paragrafı yeniden okundu; metin kendi başına anlaşılabilir. Ham sözcükler değiştirilmedi. |81 sözcük|

Appimage yapımı serisinin Bölüm1 ve Bölüm2 yazıları farklı makaleler olsalar da aynı kaynak ailesidir. Bölüm2 açıkça önceki bölüme dayanıyor. Her iki kayıt `pardus_gonullu:series:appimage-5959-5978` ailesine bağlandı; farklı panellerde bile yalnız biri öneriye girebilir. Sabit örnekleme sırası Bölüm1'i tutuyor; kod/URL yedeği Pardus19 yazısı oluyor. Bu ilişkiyi yalnız sözcük benzerliği dedektörü bulmamıştı; kaynak bağlamı incelemesi gerekliydi.

P43'te engellenen altı ses dökümü ve üç görsel bağlam sorunu havuzda aynı engellerle duruyor. Bunların altısı önceki84 önerideydi ve P44 çalışma önerisine alınmadı. Önceki78 metin aynı ham içerik/hash ile kaldı; üç yedek eklendi. Havuzdaki628 kaydın626'sının ham içeriği değişmedi; iki değişiklik de özgün kaynak bloklarının tamamlanmasıdır, sözcük düzeltmesi veya yapay metin üretimi değildir. Beş kaynağın yakalanmış baytlarından metin izdüşümü yeniden üretildi.

## Örtüşme ve kapasite

628 adayın tamamı aynı sonlu geçmiş indeksi ve aynı simetrik havuz dedektörüyle yeniden tarandı. 96 geçmiş eşleşmesi ve213 havuz çifti var; yeni tanık veya çözümsüz örtüşme oluşmadı. Bunlar önceki gerekçeli ortak ifade/aile kararlarıyla açıklanıyor; “hiç eşleşme yok” anlamına gelmez. Tam kaynak gövdeleri değişmediğinden eski tam-gövde tarama makbuzları geçerli; genişleyen iki alıntı bu aşamada yeniden tarandı.

| Alan | Ön incelemeden geçen örnekleme kapasitesi |
|---|---:|
| Sıradan Türkçe |12|
| Sohbet |9 — üç eksik|
| Teknik metin |12|
| Özel ad / marka |12|
| Yabancı sözcük |12|
| Kod / URL |12|
| Bileşik sözcük |12|
| Toplam |81 /84|

Havuzda572 ön aday ve56 engelli kayıt var. Yayıncı başına panelde en fazla3, kümenin tamamında kaynak ailesi başına1 ve `SHA256(3601|panel|id)` sırası korunuyor. İndekste karşılaşmamak, önceki kullanımın veya bütün alıntı/çeviri ilişkilerinin yokluğunu ispatlamaz. “Kapasite” gerçek insan kaynak kabulü değildir; Pardus tarihsel kullanım ve Ask LibreOffice katkı kapsamı dahil açık konular sürer.

## Yeni sohbet araması

[GNOME şartlarında](https://discourse.gnome.org/tos) kullanıcı katkısı lisansı açık; ancak sınırlı dört aramanın döndürdüğü iki konu Türkçe ve kendi başına anlaşılır konuşma açısından yeterli keşif kanıtı vermedi. Konuların tam metinleri havuza alınmadı. Pardus gönüllü sitesinin herkese açık yorum uç noktası boş liste döndürdü; bu gözlem sitenin hiç yorumu olmadığı iddiası değildir.

[Mozilla kullanım şartları](https://www.mozilla.org/en-US/about/legal/terms/mozilla/) kaydedildi. Aramada altı Türkçe destek konusu bulundu, fakat ilk konuşma sayfası istemci doğrulama ekranı döndürdü. O sunucu durduruldu; diğer beş konuşmaya HTTP isteği gönderilmedi. Arama sonuçları kaynak baytı veya değerlendirme metni diye kopyalanmadı. SUMO sayfa lisansı ve belge istisnaları da tamamlanmış sayılmadı. Bu turda yeni sohbet kaynağı eklenemedi. Denemeler, URL'ler ve sonuçlar `results_architecture_p44/discovery-review.json`, `discovery.json`, `mozilla-acquisition.json` ve `captures/` altında.

## İnceleme teslimi

Tarkan Özel ilk incelemeci ve Kurucu Mimar, Batuhan Saygın ikinci incelemeci olarak kaldı. Önceki bulgularda AI/Python desteği ve insan kontrolü bilgisi korunuyor; verilmemiş körlük, katılım veya belge kabul beyanı üretilmedi. `hsaygin` ile ilişki bulunmadığı açıklamasıyla kapatılan şüphe tekrar açılmadı.

Her iki P44 ZIP paketinde tüm81 önerinin okuyucusu, **yalnız yeni üç yedeği gösteren `degisen-3-metin.html`**, boş kaynak inceleme JSON'u ve eski/yeni numara eşlemesi var. Eski hata raporlarını yeniden numaralandırmak gerekmez: P42/P43 numaraları hem başlıklarda hem `ordinal-map.json` dosyasında yer alır. Yeni kaynaklar önceki üç metnin insan kabulü gibi gösterilmez.

P44 `packets --inspect` mevcut P43 kaynak teslimi kurallarını kullanır; ham metin, metadata veya morfoloji değişikliğini bu aşamada reddeder. P44 tam-alıntı yardımcısı doğru Unicode ofsetlerini üretir; morfoloji etiketi üretmez. 24 test geçti: önceki14 kaynak iş akışı testi ve10 yeni bütünlük/bağlam/aile/numara/HTML/kaynak edinimi kontrolü. ZIP içerikleri ve eski makbuzlar ayrıca doğrulandı.

Sıradaki darboğaz üç uygun yazılı sohbet kaynağı ve gerçek kaynak kararlarıdır. Doğrulanmamış ses dökümleriyle veya eksik görseli tahmin ederek sayı tamamlanmayacak. Kaynaklar ve kullanım/maruziyet kararları tamamlanınca nihai ham küme kilitlenir; ardından iki bağımsız morfoloji incelemesi, gold kilidi ve tek sabit P21 ölçümü gelir. Henüz yeni doğruluk sonucu yok.
