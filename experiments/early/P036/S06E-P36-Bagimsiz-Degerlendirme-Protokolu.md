# P36 — Bağımsız değerlendirme protokolü hazır

**Protokol, etiketleme yönergesi ve veri kabul kontrolleri tamamlandı. Yeni bağımsız değerlendirme henüz yapılmadı.** Mevcut A2 roles varyasyon döngüsü kapatıldı; seçilen P21 ve kilitli A1/A3/ID/BPE düzeni korunuyor. Bu aşama model geliştirme veya paketleme içermiyor.

## Ne ölçülecek?

Yedi alan ayrı izlenecek: sıradan Türkçe, sohbet, teknik metin, özel ad/marka, yabancı sözcük, kod/URL ve bileşik sözcükler. Her alandan 12 ayrı kaynak belge/oturum, toplam 84 hedefleniyor. Bir kaynak grubundan bir alıntı ve alan başına aynı yayıncıdan en çok 3 belge. Bu, ilk değerlendirmenin iş yükü tercihidir; istatistiksel güç veya %90 garantisi değildir.

Alıntı hedefi 80–160 boşlukla ayrılan birim; tam bağlamı bozmayacak uzunluk istisnaları gerekçeli kaydedilir. Odak alanlarında en az 3 ilgili aralık işaretlenir. Kaynak havuzu model çalışmadan dondurulur; tohum3601 ile sabit hash sırası ve kaynak sınırlarıyla seçim yapılır. Alanlara ait oranlar ayrı, dengeli alan ortalaması ve havuz toplamı ayrıca verilir. Bu dengeli havuz Türkçedeki gerçek kullanım sıklığını temsil ettiği iddiasını taşımaz.

Birincil ölçüt **bağımsız kaynak biriminin tamamında doğru kök+işlevsel ek yolu ve sıralı ID'lerle morfolojik kabul**. Bütün lexical kaynak birimleri paydada kalır. Ek olarak, çözümlenmiş morfolojik hedefler içindeki doğru kabul oranı gösterilir; temsil edilemeyen gold okumalar bu paydadan çıkarılmaz.

Herhangi bir alt parçada MORPH ID yayımlanan kaynak birimleri, temkinli kabul doğruluğu paydasına girer. Tam uyuşmaz, kabul edilmiş belirsiz ve kısmi MORPH ayrı sayılır. Bir doğru alt parça bütün sözcüğün başarısı sayılmaz. BPE ile kayıpsız kodlama morfolojik başarıya eklenmez: her şeyi BPE'ye göndermek sıfır morfolojik kapsamdır. Kod/URL korunma ve sızıntı ölçütleri ayrı tutulur.

Yabancı sözcük veya marka etiketi otomatik BPE etiketi değildir; çözülebilen Türkçe ekli biçimler morfoloji hedefi olabilir. Ayrı yazılan birleşik yapının üyeleri ve bütün öbeğin davranışı ayrı değerlendirilir; aynı metin paydada tekrar sayılmaz.

## Kaynak ve etiket bağımsızlığı

Yeni metinler doğal ve kaynağı belirli olacak; modelin yazdığı, eski örnekten türettiği veya yeniden ifade ettiği metinler ana kümeye alınmayacak. Belge/oturum geçmişi, kullanım dayanağı, kaynak grubu ve önceki deneylerde görülme durumu kayıtlı olacak. Model çıktısına göre metin seçilmeyecek, zor örnekler çıkarılmayacak.

Altın etiketler P21 adayları/puanları/kararları görülmeden hazırlanacak. Ana insan referanslı sonuç için iki ayrı kör insan incelemesi; anlaşmazlıkta üçüncü inceleme veya açık belirsiz etiket gerekiyor. **Bu incelemeciler henüz atanmış değil.** Kaynak bağımsızlığı ile etiket güvenilirliği ayrı koşullar. AI yardımı veya ajan değerlendirmesi açıkça etiketlenecek; insan incelemesi gibi sunulmayacak. ID eşlemesi sabit sözlükten yapılacak; doğru etiket A1'in sunduğu adaylarla sınırlandırılmayacak.

Sürekli aynı değerlendirme sonucuyla model seçmek bağımsız ölçüm yerine seçim yanlılığı üretebilir. Yeni kümenin geliştirme için kullanılmaması kuralı [Cawley ve Talbot'un model seçimi incelemesiyle](https://www.jmlr.org/papers/v11/cawley10a.html) uyumludur. Kaynak/amaç/toplama/kullanım sınırlarının belgelenmesi [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) yaklaşımından yararlanır. Bu çalışmalar P21 için sayısal güvence sağlamaz.

## Hazırlanan örtüşme dizini

| Bilinen geçmiş kaynak | Bağlam kaydı |
|---|---:|
| natural_train | 27512 |
| natural_calib | 2441 |
| natural_dev | 1985 |
| authored_train | 576 |
| authored_validation | 288 |
| authored_regression | 261 |

Toplam **33,063 kayıt**, **31,986 farklı normalize bağlam** dizinlendi. Ham SHA-256, Türkçe harf/NFC/noktalama-boşluk normalizasyonu ve beş sözcüklük ortak dizi içerme denetimi var. Her kaynağın bütün dosya özeti protokol kaydına bağlı. Dizin 12,426,670 byte; metnin kendisini kopyalamak yerine parmak izlerini tutuyor.

Yeni belgenin tamamı ve tanımlanmış cümle/tur/blokları hem bu geçmişe hem yeni havuzun kendi kayıtlarına karşı taranıyor. Eşleşmeler karantinaya ayrılıyor; otomatik temiz görünen kayıt da kaynak geçmişi incelemesini gerektiriyor. Bu dizin **bütün tarihsel kaynakları kapsamıyor**: daha eski/indekslenmemiş veri, yerel istem, yeniden anlatım, kaynak akrabalığı ve sözlük kökeni ayrıca incelenmeli. Eski kapalı TEST açılmadı ve onunla örtüşme kontrolü yapıldığı iddia edilmiyor.

## Çalışan araçlar ve sınırları

- `intake.py`: metin/özet, ofset, panel, kaynak ve körlük metadata kontrolü; geçmiş/havuz örtüşme raporu. Sonuç `inference_allowed:false` bırakır.
- `select_documents`: sabit sıralı, kaynak/yayıncı sınırına uyan seçim. Yalnız son kaynak incelemesinden geçmiş havuza uygulanmalı; kendi başına örtüşme onayı değildir.
- `annotation.py`: tam kaynak kapsaması, etiket/gözden geçirme kayıtları, ID/anahtar biçimi ve birleşik üye kontrolü. İnsan beyanlarının veya dilsel yorumun doğruluğunu ispatlamaz.
- `metrics.py`: tam sözcük/kısmi sözcük/BPE/belirsiz/korunmuş aralık sayımı. Gerçek P21 adaptörü, decode-kayıpsızlık denetimi ve belge bootstrap uygulaması sonraki aşamada kurulacak; bu modülün testleri model başarımı değildir.

**21 yazılım testi geçti.** Dizinin kayıt sayısı, benzersiz kimlikleri ve normalize bağlam sayısı doğrulandı; altı geçmiş kaynak türünden bilinen metinlerin hem aynısı hem boşluk varyantı yakalandı. Bunlar yeni değerlendirme örnekleri değildir. P21 kilidi ve P15/P17/P21/P35 makbuzları tekrar doğrulandı.

## Bundan sonraki sıra

1. Kullanılmamış doğal metinlerin kaynak havuzunu edin; köken/örtüşme denetimini tamamla ve 84 seçilmiş ham belgeyi dondur.
2. Gerçek incelemeci kapasitesini belirle; kör dilsel etiketleme ve sabit ID eşlemesini tamamlayıp gold sürümünü dondur.
3. Kilitli P21'i bir kez çalıştır; tam geri dönüş ve korunan aralık denetimleriyle birlikte alan sonuçlarını ve belirsizliği raporla.
4. Paketleme kararını bu somut sonuçlara göre ver. Yeniden geliştirme gerekirse değerlendirme kümesini tüketilmiş olarak işaretle; yeni bağımsız iddia için yeni küme ayır.

Şu an yeni belge **0**, insan gold birimi **0**, yeni bağımsız başarım ölçümü **0**. Bu aşamada tamamlanan iş protokol ve veri kabul hazırlığıdır. %90+ uzun vadeli amaç; yeni bir kabul kotası veya karma havuzda BPE≤%10 zorlaması yok.

Ayrıntılı tarif: protocol.json (yerel kayıt). Uygulama yönergesi: annotation-handbook.md (yerel kayıt). Durum: readiness.json (yerel kayıt).
