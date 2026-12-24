# P42 — Kaynak incelemesi ve insan çalışma paketleri

**84 metinlik önerinin ajan kaynak incelemesi yapıldı; on alıntı sınırı düzeltildi, bir yabancı odak kaydı temizlendi ve bir öneri sabit seçim sırasındaki yedeğiyle değiştirildi. Tarkan Özel ve Batuhan Saygın için ayrı boş inceleme paketleri hazır.**

Kullanıcının son ataması: **Tarkan Özel — ilk incelemeci ve Kurucu Mimar; Batuhan Saygın — ikinci incelemeci.** İlk P42 protokolü yazılırken yalnız Tarkan'ın adı biliniyordu. Sonraki açık kullanıcı talimatı `reviewer-assignments.json` içinde kaydedildi ve iki pakete uygulandı. Rol ataması katılım/körlük beyanı veya tamamlanmış inceleme olarak sayılmadı; kişilere mesaj gönderilmedi.

## Kaynak düzeltmeleri

On değişiklik yalnız kaynak bloklarının sınırlarında yapıldı. Bildirilen tweet ve çevirisi, röportaj yanıtı, komut örnekleri, HTML5 listesinin tamamı ve çevrilmiş hiciv alıntısının son paragrafı eklendi. İki metnin sonundaki içeriği alınmamış bölüm başlıkları çıkarıldı. Sözcükler, yazım/aktarım hataları, komut içerikleri ve tutulan blokların sırası değiştirilmedi. 628 kaydın yalnız onunun ham metni değişti; tam kaynak gövdeleri aynı kaldı. Uzunluk istisnaları açık: örneğin tam HTML5 listesi 170, APT örneği 180 boşluk birimi.

Hip hop önerisi ağırlıklı olarak İngilizce kaynakça başlıklarına dayanıyordu; Türkçe içindeki yabancı kullanım örneği olarak elendi. Mevcut SHA256 sırasındaki Heavy metal yedeği seçildi. Bu metindeki üç odak Türkçe açıklama ve atıflı söz içinde geçiyor. Alien Arena'da şirket adı `id Software` içindeki `Software` odak olmaktan çıkarıldı; Türkçe açıklamadaki açık `First Person Shooter` terimi ve iki `online` kullanımı kaydedildi. Bunlar örnekleme ipuçlarıdır; morfolojik analiz veya BPE etiketi değildir.

Çevrilmiş Njuz hicvi açıkça hiciv olarak işaretlendi; gerçek tutuklama haberi diye sunulmadı. Önceki kaynak girişinin ham metni ölçülecek alıntıdan ayrı bağlam notu olarak eklendi. Konuşma dökümlerinin belirsiz aktarımı, çift dilli yanıtlar, ekran görüntüsüne bağımlı açıklamalar, kaynakta görünür `25pik` kırık bağlantı etiketi ve kod biçiminde yazılmış Türkçe açıklamalar görünür tutuldu. İnsan incelemesi bunları gerekçeli reddedebilir; kaynak kusurları modelin dil hatası diye otomatik etiketlenmez.

## Örtüşme ve kontroller

Havuz aynı 628 kayıttır. Ön elemeye uygun 581, engelli 47 kayıt vardır; önceki 46 engelin hiçbiri kaldırılmadı. Yeni öneri 84 farklı kaynak ailesinden, her alanda 12 ve alanda yayıncı başına en fazla 3 metinden oluşuyor. 83 kaynak kimliği korundu, bir yedek alındı. İş paketi 8.382 boşlukla ayrılan birim içerir; bu sayı saf Türkçe lexical sözcük sayısı veya başarı paydası değildir.

Bütün havuz aynı tarihsel indeks ve eşiklerle yeniden tarandı: 96 tarihsel uyarı, 213 havuz çifti. Altı çiftin kanıtı değişti; standart komutlar, sonlu ortak başlıklar ve zaten tek aileye bağlı APT kılavuzuyla açıklanıyor. Açıklanmamış otomatik örtüşme yok. Tam kaynak gövdeleri değişmediğinden önceki tam kaynak taraması makbuzları korunuyor. Bu, indeks dışındaki çeviri/yeniden basım veya bütün eğitim geçmişi için bağımsızlık kanıtı değildir. Kapalı TEST açılmadı.

13 test geçti: bütün 628 kaynak dilimi/hash/ofsetleri, izinli değişiklik kümesi, tam örnek sınırları, sabit yedek seçimi, aile/yayıncı sınırları, eski engellerin korunması, iki paketin aynı ham metni taşıması, yanlış ham değişikliklerin reddi, boş şablonun tamamlanmış gönderim sayılmaması, komutların HTML'de veri kalması ve iki ajanın insan incelemesi yerine kabul edilmemesi. ZIP içerikleri ve bütün ebeveyn makbuzları da doğrulandı.

## Somut teslim ve kalan iş

İncelemeye başla (yerel kayıt) iki ayrı indirilebilir pakete bağlanır. Her pakette 84 metinlik güvenli statik HTML okuyucu, yönerge ve boş JSON formu var. Etiket önerisi, model çıktısı, otomatik sözcük sınıfı veya kök–ek cevabı yok. İncelemeciler kendi kimlik/rol/katılım ve körlük beyanlarını dolduracak.

Bu dosyalar **sürümü sabitlenmiş ham çalışma paketi**dir; **nihai bağımsız değerlendirme kümesi kilitlenmiş değildir**. P36 kaynak geçmişi alanı insan beyanı gerektiriyor. Sahte `clear` değeri yazılmadı; mevcut P36 doğrulayıcısının 84 kaydı da bekleyen beyan nedeniyle reddettiği ayrıca sınandı. İki kişinin adı atanmış olsa da tamamlanmış insan incelemesi ve insan gold birimi hâlâ 0.

Sonraki adım: iki paketin önce kaynak incelemesi bölümlerini almak; kabul/ret ve köken kararlarını yeni sürümde işlemek, gerekiyorsa sabit sırayla yedek seçmek ve nihai ham kümeyi dondurmak. Ardından bağımsız kök/işlevsel ek/fiziksel yol ve yalnız sözlükten ID eşlemesi hazırlanır. İki insan kaydı ve uyuşmazlık çözümü tamamlandıktan sonra tek sabit P21 ölçümü yapılır.

P21, A1, bütün A3 puanları/seçimleri, ID/sözlük/ham sınırlar/BPE ve A2 eşikleri değişmedi. Çıkarım, eğitim veya yeni başarım iddiası yok. P8–P41 dosyaları korunuyor; yalnız P42 dosyaları eklendi.
