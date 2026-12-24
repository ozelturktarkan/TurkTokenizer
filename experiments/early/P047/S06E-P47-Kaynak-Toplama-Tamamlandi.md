# P47 — Kaynak toplama tamamlandı

**Kapasite 84/84; yedi alanın her birinde 12 kaynak var. Sohbet açığı kapandı.** Önceki 81 çalışma metni ve havuzdaki 628 kayıt aynen korunmuştur. Kaynak arama döngüsü tamamlandı; somut bir kaynak reddi olmadıkça yeniden kaynak avına dönülmez.

## Eklenen kaynaklar

Scratch'in Türkçe forumundan altı özgün konu HTML'si kaydedildi. Beş konu metin adayına dönüştü; görsel metin alternatifi eksik olan bir konu dışarıda bırakıldı. Sabit `SHA256(3601|panel|id)` sırası üç yeni kaynağı seçti; ikisi yedekte kaldı.

| Seçilen konuşma | Sözcük | Kapsam |
|---|---:|---|
| Scratchte Olsa Güzel Olucak Blok |36| Üç tam ileti; kaynak kod bloğu ve alıntısı korunur. |
| Video olarak kaydetme |33| İki iletilik kısa konuşmanın tamamı. |
| Scratchden Forum Kaldırıldı mı? |127| İlk soru ve ardışık ilk yanıtın tamamı; kalan yanıt tam kaynak taramasında. |

Kısa sohbet/kod istisnası P36 protokolünde zaten vardı. Sözcük hedefini doldurmak için yapay metin, başka konudan yanıt veya dil düzeltmesi eklenmedi. Konu başlıkları bağlam olarak sunulur. Kaynakta bulunan iç içe alıntılar ve kısa satırlar korunur; ayrı profil, imza, arayüz ve düzenleme tarihi alanları ham iletiye karıştırılmaz. Konuşmacı ve ileti bağlantıları atıflarda kayıtlıdır. Altı yakalama ve bir dışlama `acquisition-summary.json` içinde bulunur.

## Kullanım dayanağı ve örtüşme

Scratch'in 2026'da kullanım koşulları değişmiş. Güncel bütün içerik için eski lisans varsayılmadı. Alınan iletiler 2017–2019 tarihli; yakalanan sayfalarda 2023 sonrası düzenleme işareti yok. Arşivlenmiş birincil koşulların4.1 maddesi forum iletilerini kullanıcı katkısına dahil eder;4.3 CC BY-SA2.0 dayanağıdır. Eski koşullar, güncel koşullar ve CC lisans metni ayrı yakalama/hash kayıtlarıyla tutulur. Atıf, lisans ve HTML'den düz metne aktarım açıklaması paketlere eklendi. Bu ön kaynak incelemesi, her iletinin tarihsel baytlarıyla bağımsız karşılaştırıldığı veya kişisel kullanım kabulünün tamamlandığı iddiası değildir.

633 adayın yeni simetrik taramasında96 geçmiş eşleşmesi ve218 havuz çifti var. Önceki213 çiftin tanıkları aynı; yeni5 eşleşme yalnız “Teşekkürler” ortak ifadesidir ve önceden gerekçelendirilmiş sonlu ifade kaydıyla açıklanır. Beş yeni konunun başlığı ve tüm ileti gövdelerinin geçmiş indeks taramasında eşleşme yok. Çözümsüz örtüşme0; sonlu indeks dışındaki kullanım hakkında kesin bağımsızlık iddiası yok. Kapalı TEST açılmadı.

Havuz577 ön aday ve56 engelli kayıttan oluşur. Önceki9 kalite engeli korunur. Yayıncı başına panelde en fazla3, tüm kümede kaynak ailesi başına1 ve sabit örnekleme sırası değişmedi. Yeni yayıncı Scratch'in üç sohbet yuvası kullanıldı; eski yayıncılar yapay biçimde bölünmedi.

## Teslim ve doğrulama

`results_architecture_p47/Incelemeci-A-P47.zip` ve `Incelemeci-B-P47.zip` hazır. Her biri84 metinlik okuyucu, yalnız3 yeni metnin okuyucusu,84 birebir UTF-8 dosyası, atıflar, kaynak inceleme JSON'u ve sıra eşlemesini içerir. Tarkan Özel ilk incelemeci ve Kurucu Mimar, Batuhan Saygın ikinci incelemecidir. Önceki metinlerin hash ve ofsetleri aynı; yeni kaynaklar sabit sıraya girdiği için ekran sıra numaraları eşleme dosyasında gösterilir.

23 kontrol geçti:14 mevcut kaynak teslimi ve9 yeni aktarım/bütünlük kontrolü. Kod başındaki boşlukları genel trim ile silebilen bir çıkarıcı kusuru, sentetik kontrolle bulunup düzeltildi; beş gerçek kaynak çıktısı aynı kaldı. Özgün HTML'den yeniden üretim,633 kaynak dilimi/ofset/odak aralığı, okuyucu metinleri,168 UTF-8 kopyası, iki ZIP ve önceki makbuzlar doğrulandı. Tarayıcı görsel QA yapılmış sayılmıyor.

**Tamamlanan iş kaynak toplamadır.** İnsan kaynak/kullanım/maruziyet kararları ve bağımsız morfolojik gold henüz tamamlanmadı. Bu alanlara onay uydurulmadı. Sıradaki aşama hazır84 kaynak için gerçek kaynak kararları, ardından kabul edilmiş ham küme kilidi ve bağımsız morfoloji incelemesidir. P21/A1/A3/A2 eşikleri, ID'ler, sözlük ve BPE sabit; eğitim veya model çıkarımı yapılmadı.
