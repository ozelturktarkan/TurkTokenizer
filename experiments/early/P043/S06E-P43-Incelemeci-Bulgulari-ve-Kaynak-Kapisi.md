# P43 — İncelemeci bulguları ve kaynak inceleme teslimi

**Tarkan Özel ve Batuhan Saygın adlarıyla verilen iki hata dosyası, 17 konu altında P42 kayıtlarıyla eşleştirildi. Gerçek bir iş akışı eksiği düzeltildi: kaynak incelemesi artık morfoloji etiketleri doldurulmadan ayrı teslim edilebiliyor.** Dokuz seçili Ubuntu metninin eski kullanım metadata'sı güncellendi; altı seçili kaydın kabulü kaynak niteliği nedeniyle bekletiliyor. Kaynak sözcükleri değiştirilmedi.

Kullanıcı, listelerin AI ve Python desteğiyle hazırlanıp gerçek insan tarafından kontrol edildiğini bildirdi. Bu açıklama `user-clarifications.json` içinde aynen saklandı. İnsan tarafından kontrol edilmiş bulgular olarak kaydedildi; her belgeye verilmiş kaynak kabulü veya bağımsız kör morfolojik gold sayılmadı. Birbirlerinin notlarını veya P21 çıktılarını görme sorusuna açık cevap verilmediği için bu alanlar bilinmiyor. İki kişinin atanmış rolleri korunuyor.

Kullanıcı ayrıca `hsaygin` adlı forum yazarıyla ilişki bulunmadığını bildirdi. B raporundaki koşullu ilişki şüphesi bu açıklamayla kapatıldı. Soyadı benzerliğinden yazar kimliği, akrabalık veya çıkar çatışması çıkarılmadı; kimseye dış mesaj gönderilmedi.

## Bulguların sonucu

Tablodaki sayılar P42'nin değişmeyen belge numaralarıdır. İki dosya ortak birçok noktaya değinse de bu tablo dilsel etiketler üzerinde ölçülmüş bir incelemeciler arası anlaşma oranı değildir.

| Kayıt | P42 metinleri | Bulgu | Uygulanan karar |
|---|---|---|---|
| P43-F01 | 23 | Kaynakta tarih/dizgi hatası | 1025 kaynakta aynen var. 2015 önerisi kaynak metne uygulanmadı; doğru tarih bu çalışmada ayrıca doğrulanmadı. |
| P43-F02 | 63 | Eksik ağ ayarı görseli | Kaynak ekran görüntüsünü gerektiriyor; salt metin projeksiyonunda eksik. Sözcük veya görsel uydurulmadan kabul bekletiliyor. |
| P43-F03 | 71 | Eksik ayar düğmesi görseli | Resme gönderme var; görsel bu metin paketinde yok. Kabul bekletiliyor. |
| P43-F04 | 68 | Kırık medya bağlantısı ve görsel bağlam | 25pik, yakalanmış HTML içinde görünür kırık dosya bağlantısı etiketidir; çıkarıcının uydurduğu 25px değildir. İleti görsel karşılaştırmasına bağlı; kaynak değiştirilmeden bekletiliyor. |
| P43-F05 | 61 | Bozuk kaynak ifadesi | de-a kaynakta aynen var; tahminle da veya de yapılmadı. Dilsel okuma kararı etiket aşamasında verilecek. |
| P43-F06 | 77 | Fazla tırnak | Kaynakta yinelenen kapanış tırnağı var. Noktalama, fiziksel ham metnin parçası olarak korunuyor. |
| P43-F07 | 4, 10 | Belirsiz konuşma aktarımı | Raporun örnek dizileri 10. metinde doğrulandı; 4. metne bu diziler yanlış atanmadı. Sesle doğrulanmamış aktarımın oluşma yöntemi bu kanıtla kesin ASR diye adlandırılamaz. Aynı inceleme ilkesi üçüncü seçili döküme de uygulandı. |
| P43-F08 | 24 | İngilizce soru, Türkçe yanıt | Karma dil doğrulandı. P36 sohbet/kod değişimine izin verdiğinden otomatik alan reddi değil; diller ve bağlam açıkça değerlendirilir. |
| P43-F09 | 58 | Çevrilmemiş Python açıklaması | İngilizce prose ve sürüm notu var. Bunlar otomatik protected kod sayılmaz; Türkçe teknik metnin karma kapsamı belirtilir. |
| P43-F10 | 8, 21 | Çift dilli yanıt | Türkçe ve İngilizce yanıt bölümleri aynı kaynak içinde; ayrı bağımsız örnek sayılmaz ve İngilizce sessizce silinmez. |
| P43-F11 | 15 | Üç dilli alıntı | Çekçe/İngilizce tweet ve Türkçe çeviriler doğrulandı. Alıntı/çeviri kökeni ve alan uygunluğu açık kalır. |
| P43-F12 | Genel | HTML ve Unicode ofseti | HTML kaynak kodunun indeksleri kullanılamaz; ancak entity kaçışları tarayıcıda çözülür. Her iki paketin 84 pre metni JSON ham metnine birebir eşit. Asıl risk UTF16/Unicode farkı ve kopyalama/normalleştirmedir. |
| P43-F13 | 1, 13, 14, 29, 36, 46, 51, 71, 81 | Ubuntu lisans metadata aktarımı | GNU FDL1.3+ bildirimi P37 ve P41 yakalamalarında aynı hash ile mevcut; dokuz seçili eski kaydın stale placeholderı düzeltiliyor. Belgeye özgü köken/istisna onayı otomatik verilmez. |
| P43-F14 | 8, 21, 24 | Ask LibreOffice kullanım kapsamı | Vakıf web sayfası lisansı kullanıcı forum katkılarına otomatik genişletilmedi. TOS erişimi engelli; kullanım kapsamı açık bırakıldı. |
| P43-F15 | 2, 19, 30, 32, 45, 48, 52, 61, 63, 66, 70, 72, 76, 80, 84 | Pardus tarihsel/alıntı istisnaları | 2025-10-10 kuralları platform için CC BY-SA bildiriyor. Metinde lisans sürümü belirtilmiyor; eski yazı ve üçüncü taraf istisnaları ayrıca doğrulanmadı. |
| P43-F16 | Genel | Boş şablon ve kaynak teslimi | Boş P42 şablonu kasıtlıydı ve insan incelemesi sayılmadı. Bununla birlikte eski submitted yolu bütün morfolojik bölümleri gerektiriyordu; P43 source_review_submitted ayrı teslimini ekliyor. |
| P43-F17 | 24 | Koşullu yazar ilişkisi şüphesi | Yalnız B raporundaki koşullu şüphe, kullanıcının ilişki bulunmadığı açıklamasıyla kapatıldı. Soyadı benzerliğinden kimlik/akrabalık çıkarımı yapılmadı. |

## Düzeltilen yazılım ve metadata

P42 `--inspect`, üst durumu `submitted` olan pakette bütün morfolojik bölümleri de istiyordu. Kaynakların önce inceleneceği çalışma sırasıyla bu yol uyuşmuyordu. P43 `source_review_submitted` durumunu ekler: gerekçeli kabul, ret ve bekleyen kararlarla yalnız kaynak aşaması teslim edilebilir. Bu teslim kaynakların hepsinin kabul edildiği anlamına gelmez; sayıları ayrı raporlanır.

Denetleyici kaynak durumlarını ve boolean türlerini doğrular; metin/hash/kimlik/metadata değişimini ve bu aşamada annotation doldurmayı reddeder. Kabul için incelemecinin kendi beyanları, açık geçmiş kullanım/model maruziyeti bilgisi, alan/sınır/alıntı incelemesi ve bilinen kusurların değerlendirilmesi gerekir. Açık kalite engeli geçilemez. Kullanım kapsamı belirsiz belgelerde belgeye özgü kanıt alanı boş bırakılamaz. Araç beyanın doğruluğunu veya dilsel yorumu kendi başına ispatlamaz; model çıkarım izni vermez.

Ubuntu wiki'nin GNU FDL1.3+ bildirimi P37 ve P41'de aynı gövde hash'iyle yakalanmıştı; fakat eski adaylarda placeholder kalmıştı. Havuzdaki 52 ve seçili 84 içindeki dokuz metadata kaydı bu mevcut kanıta bağlandı. Bu düzeltme nihai belge kökeni/alıntı onayı değildir. Ask LibreOffice kullanım kapsamı hâlâ açık: [LibreOffice imprint sayfasındaki](https://www.libreoffice.org/imprint/) site lisansı forum kullanıcı katkılarının hepsine otomatik aktarılmadı; forum TOS isteği erişim engeli döndürdü. [Pardus'un 10.10.2025 tarihli kuralları](https://gonullu.pardus.org.tr/wp-content/uploads/2025/10/ToplulukKurallari-V03.pdf) platform için CC BY-SA bildiriyor; lisans sürümü ile eski yazı ve üçüncü taraf alıntılarının tümüne uygulanabilirlik bu çalışmada kesinleştirilmedi.

HTML kaçışlarının ofsetleri mutlaka bozduğu iddiası doğru değil. P42 ve P43'ün A/B paketlerinde, HTML entity'leri çözülen 84 `pre` içeriğinin her biri JSON ham metniyle birebir eşit. HTML kaynak kodundaki karakter sayımı yine kullanılamaz; UTF-16 indeksi Python Unicode indeksiyle aynı değildir. Seçili iki belgede BMP dışı karakterler bulunuyor. Yeni `--document-id --quote/--quote-file --occurrence` yardımcısı yalnız kanonik JSON metninden tam aralık hesaplar; normalleştirme yapmaz, birden çok eşleşmede açık sıra ister, morfolojik etiket üretmez.

## Kabul dışında tutulan kayıtlar ve kapasite

Seçili 4, 10, 65. dökümler doğrulanmamış aktarım nedeniyle; 63, 68, 71. metinler eksik görsel bağlam nedeniyle bekletiliyor. 65. metin raporlardaki doğrudan örnek değildi; aynı koleksiyona aynı güvenilirlik koşulu uygulandı. Bu, bu kayıtların bütün sözcüklerinin yanlış olduğu iddiası değildir. Raporlanan örnek diziler özellikle 10. metinde var; 4. metne kopyalanmadı. Kaynak yöntemi kesin bilinmeden her bozuk aktarım ASR hatası diye tanımlanmadı.

Aynı altı kayıttan oluşan konuşma koleksiyonunun üç yedeği de aynı koşula alındı. Böylece üç belirsiz dökümü aynı kanıtsızlıktaki üç başkasıyla değiştirerek kapasiteyi kâğıt üzerinde doldurma engellendi. P43 başındaki yalnız seçili kayıtları tutan ara sayım `intermediate-selected-only-holds` altında korunuyor; kanonik sayım tüm yedeklere de aynı koşulu uygulayan son kayıttır.

Havuz 628, ön eleme adayı 572, engelli kayıt 56 oldu; eski 47 engelin hiçbiri kaldırılmadı. Değişmeyen aile/yayıncı kuralları altında kapasite **81/84**: sohbet 9/12, diğer altı alan 12/12. Bu yalnız kapasite hesabıdır; yedeklerin yeni nihai seçimi veya insan kaynak onayı değildir. Görsel kaynakların yerine mevcut havuzdan aday bulunabiliyor; üç sohbet kaynağı için güvenilir kaynak/aktarım doğrulaması veya yeni kaynak gerekir. Bu aşamada yeni toplama ve otomatik nihai seçim yapılmadı.

## Teslim ve doğrulama

Güncel iki kaynak inceleme paketi (yerel kayıt) P42'nin 84 ham metnini ve numarasını korur; bulgular ve güncel metadata eklenmiştir. Böylece gelen notlar kaybolmaz ve incelemeciler yeni numaralarla tekrar başlamak zorunda kalmaz. Paketlerde verilmemiş insan beyanı, source accept veya morfolojik etiket doldurulmadı. İlk hata dosyaları `incoming` altında byte olarak aynen, hash ve asıl V: yollarıyla kayıtlıdır; V: dosyalarına yazılmadı.

14 test geçti: 628 ham kayıt ve 84 sıra/hash korunması; eski engellerin ve altı dökümün tamamının tutarlı karantinası; rapor baytları; dört HTML paketi/336 ham metin eşitliği; morfolojisiz kaynak teslimi; boş teslim, eksik beyan, yanlış boolean, açık kalite engeli ve eksik kullanım kanıtının reddi; Unicode/UTF-16 ayrımı, yinelenen alıntı ve satır sonu korunması. ZIP'ler ve P42 dahil ebeveyn makbuzları doğrulandı.

Sıradaki iş kaynak kararlarını tamamlamak, eksik sohbet kapasitesini aynı kalite koşullarıyla kapatmak ve son seçilen ham kümeyi ayrı sürümde dondurmak. Sonra bağımsız kök–ek/ID incelemesi ve tek sabit P21 ölçümü gelir. P21/A1/A3/ID/BPE ve A2 eşikleri değişmedi; model çalıştırma, eğitim, kapalı TEST erişimi veya yeni başarı ölçümü yok.
