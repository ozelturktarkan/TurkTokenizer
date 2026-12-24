# P45 — HTML düzeltmeleri ve kaynak inceleme notları

**Arayüzdeki boşluklar ve HTML iskeleti düzeltildi; bildirilen kaynak tipografisi ve anlatım sorunları kanıtlarıyla kaydedildi. P44’ün 81 ham metni, sırası, ofsetleri ve hash’leri aynen korundu.** İki incelemeci için yeni P45 okuyucuları ve ZIP paketleri hazır.

`kapasite81/84`, `açığı3`, `CC BY-SA4.0` ve `GNU FDL1.3+` gibi editör yazımları düzeltildi. Düzeltmeler yalnız oluşturduğumuz notlara ve üstbilgilere uygulanıyor; bütün HTML dosyasına metin değiştirme işlemi yapılmıyor. Böylece ham metinde aynı karakter dizisi geçerse etkilenmiyor. Eski P44 makbuzlu dosyalar yerinde değiştirilmedi.

## Bulguların değerlendirilmesi

| Konu | Doğrulanan durum ve işlem |
|---|---|
| HTML iskeleti | Yeni okuyucuda açık `head` ve `body` başlangıç/bitiş etiketleri var. Etiketlerin atlanması tek başına standart ihlali değildir; HTML belirli koşullarda atlamaya izin verir. |
| HTML entity’leri | `&#x27;`, `&quot;` ve `&amp;` güvenli HTML yazımının kaçışlarıdır. Okuyucudan çözümlenen bütün `pre` metinleri JSON’daki ham metinle birebir eşit. JSON veya çözümlenmiş DOM metnine yeniden unescape uygulanmamalı. |
| Pardus kesme işaretleri | Üç U+2032 PRIME ve iki U+2018 LEFT SINGLE QUOTATION MARK özgün HTML’de de bulunuyor. Konumları ve karakter adları kaydedildi. Bunlar aktarımda oluşmuş UTF-8 bozulması diye sınıflandırılmadı; normal kesme işaretine dönüştürülmedi. |
| Ubuntu anlatımı | “açılış önceliğinin değiştirebilme” ifadesi özgün kaynakta da var. Bildirilen uyumsuzluk ve iki düzeltme önerisi inceleme notuna alındı; ham metin yeniden yazılmadı. |
| Pardus sözcük tercihleri | “Yayımlandı/yayınlandı” ve “güncellemeler/güncelleştirmeler” farklılıkları kaydedildi. Terminoloji tutarlılığı konusu otomatik morfolojik hata veya tek geçerli TDK biçimi iddiasına dönüştürülmedi. |
| Vikipedi imzası | Kaynakta kullanıcı ve mesaj bağlantıları gerçekten bitişik; mesaj bağlantısı üst simge. Düz metin bu biçim farkını kaybediyor. Önerilen boşluk/parantez kaynakta aynen bulunmadığı için eklenmedi. |
| Vikipedi cümlesi | Tekrarlanan “alıp” yapılarıyla anlatımın ağırlaştığı bildirimi not edildi. “Kesin yüklemsiz cümle” kararı veya morfolojik gold üretilmedi. |

HTML etiket atlama koşulları [HTML Standard](https://html.spec.whatwg.org/multipage/syntax.html#optional-tags), karakter başvurularını çözümleme davranışı [Python html belgesi](https://docs.python.org/3/library/html.html#html.unescape) üzerinden kontrol edildi. Yeni dosyalarda açık yapı ve metin eşitliği doğrulandı; harici HTML uygunluk doğrulayıcısı veya tarayıcı görsel denetimi çalıştırıldığı iddia edilmiyor.

Veriyi doğrudan işlemek için `inceleme.json` içindeki `text` alanı kullanılabilir. İncelenen üç kaynak için `ham-metinler/` klasörüne UTF-8 `.txt` kopyaları da eklendi; dosya sonuna fazladan satır sonu eklenmedi. TXT hash’leri ham metin hash’leriyle eşit. Kaynakta gerçek bir `&amp;` dizisi bulunursa ikinci kez unescape uygulamak metni değiştirir; bu durum da kontrol edildi.

## Kaynak karşılaştırmasında bulunan ek aktarım hatası

İmzayı kontrol ederken Haziran 2020 Vikipedi iletisindeki **kısa giriş paragrafının ve üç maddelik listenin** eski çıkarımda atlandığı görüldü. P38 `wiki_turns` yalnız `p/dd` öğelerini ve en az sekiz sözcüklü blokları alıyordu. Kısa giriş ve `li` maddeleri bu filtrelerden dolayı kaybolmuş. Kaynakta imza bulunması, öncesindeki bütün içeriğin alınmış olduğunu kanıtlamıyordu.

Bu nedenle P44’te verdiğim **“tam ileti” açıklaması yanlıştı ve geri çekildi**. Kaybolan dört parça, aynı yakalanmış kaynak baytlarına bağlanarak `source-evidence.json` içine kaydedildi. Okuyucuda ayrı kanıt kutusunda gösteriliyor; `pre` içindeki ham değerlendirme metnine veya etiketlere eklenmiyor.

`p38-9c71f07e28548d8d0409` kaydına `P45_INCOMPLETE_AUTHORED_MESSAGE` engeli eklendi. Kaynak aktarımı onarılmadan veya kayıt değiştirilmeden bu sürümde `accept` olamaz. Diğer kaynakların doğal yazım özellikleriyle bu gerçek aktarım kaybı aynı sınıfa konmadı.

Bu tur kullanıcının istediği not/okuyucu düzeltmesidir; ham metni sessizce değiştirmedik. Çalışma paketi aynı 81 kaydı gösterir; bunların biri ek aktarım engeli taşır, 80’inde bu yeni engel yoktur. Bu, 80 kaynağın insan tarafından kabul edildiği anlamına gelmez. Havuzdaki önceki dokuz kalite engeli de korunuyor.

Sabit örnekleyici Nisan 2020 yedeğini kullanarak yine 81/84 kapasite önizlemesi üretebiliyor; fakat bu yedek yeniden incelenmedi ve çalışma paketine otomatik alınmadı. Üç sohbetlik havuz açığı sürüyor. Önizleme sayısı ile mevcut pakette incelemeye uygun görünen kayıt sayısı ayrı tutuluyor.

## Doğrulama ve devam

22 test geçti: önceki 14 kaynak iş akışı kontrolü ve sekiz P45 kontrolü. İki tam okuyucunun 81’er metni, iki kısa okuyucunun üçer metni, altı UTF-8 TXT dosyası ve iki ZIP doğrulandı. Beş özel karakter özgün kaynakla karşılaştırıldı; eksik liste ve bitişik imza yapısı yakalanmış HTML’den tekrar bulundu. Yeni kaynak engelinin kabulü gerçekten durdurduğu kontrol edildi.

Ham metinler ve referans indeksi değişmediği için yeni örtüşme taraması yapılmadı; P44 kanıtları kullanılıyor. Önceki kaynak/gold ayrımı ve kişisel beyan alanları korunuyor. Kullanıcı mesajı belirli bir incelemeciye atanmadı veya bütün kaynakların insan kabulü sayılmadı.

P21, A1/A3, A2 eşikleri, sözlük/ID/BPE ve ham sınırlar sabittir. Eğitim, model çıkarımı ve kapalı TEST erişimi yoktur. Sıradaki kaynak işi, Haziran iletisini gerçek HTML öğeleriyle kayıpsız çıkarıp yeniden denetlemek veya yedeğini incelemektir; aynı `p/dd` ve sözcük uzunluğu filtresini kullanan diğer seçili Vikipedi konuşmaları da bu sınırlılık açısından denetlenmelidir. Eksik yeni sohbetlerin tamamlanması ve gerçek kaynak kararları hâlâ gereklidir.
