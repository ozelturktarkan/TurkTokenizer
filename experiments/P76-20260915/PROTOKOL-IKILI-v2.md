# P76 ikili protokol V2

V1 sözlük veri dosyaları ve bütün değerler aynen korunur. Native kaynak src-v2, yürütücü bin/a1_lexicon_v2.exe; kaynak/test/veri özetleri protocol-v2.json, binary özeti binary-v2.json içindedir. Başlangıç başlığı P76A23v2 olarak değişti. 1–22 komutlarının tel biçimi V1 ile aynıdır; ayrıntıları PROTOKOL-IKILI-v1.md içinde.

## Sınırlı okuma önbelleği

Store.map ortak okuma yolu; anahtar tablo türü ve özgün anahtar metnidir. Başarılı payload veya None (kayıt yok) tam olarak tutulur. Veri salt okunur ve dondurulmuştur. FIFO çıkarma politikası, en fazla 128 giriş ve 65.536 bayt ayrılmış Rust kapasitesi sınırı uygular. Sınır, önceden ayrılmış giriş vektörünün kapasite çarpı yapı boyutunu, anahtarların String kapasitelerini ve varsa payload Vec kapasitelerini toplar. Daha büyük değer/anahtar okunur fakat önbelleğe alınmaz. Allocator başlıkları/yuvarlamaları ve geçici istek/sonuç kopyaları süreç RSS ölçümüne ayrıca girer.

Önbellek yalnız tablo payload'larını saklar; bütün Lexeme nesneleri/sözlük veya regresyon yanıtları RAM'e alınmaz. Lexeme dosyasının ofsetleri de dosyadan okunur. P75 hesap modülleri değişmedi.

Komut 23: ek giriş yok. Yedi U64 döner: isabet, dosya sorgusu, mevcut giriş sayısı, mevcut kapasite baytı, tepe kapasite baytı, çıkarılan kayıt sayısı, büyük olduğu için saklanmayan değer sayısı. Python doğrulayıcı her istatistik okumasında 128/65.536 sınırlarını kontrol eder. Süreç kapanışında istatistik ve gerçek RSS ayrı ayrı kaydedilir.

## V1 kanıtı ve V2 test gerekçesi

V1 temel/pilot testleri geçti. Tam regresyon yoğun tekrarlı okumalar görüldüğü için bilinçli durduruldu; tamamlanmış 50 metin/4.808 aday çağrısı eşitti. Stop kaydı ve EOF sonucu ayrı tutulur; V1 kaynakları veya sonuçları değiştirilmez. Eşitlik hatası tespit edilmedi.

Önbellek yeni çalışma davranışı getirdiği için V2 bütün kayıtları/kök seçimlerini tekrar karşılaştırır. Ek 313 sorgu isabet, None, FIFO çıkarma, yeniden sorgu ve 70.009 baytlık büyük anahtarın saklanmadan okunmasını kontrol eder. Sonraki tam regresyon 2.084 metin/67.594 aday çağrısını eski P59 referansıyla karşılaştırır. Birleşik yoğun plan ölçümü aynı süreçte sözlük/A3/A2/codec çalıştıktan sonra yapılır.

Bunlar sonlu testlerdir; her boyutta girdi için süreç bellek garantisi veya hız kazancı iddiası yoktur. Tam tokenizer hedefi için dışarıda kalan A1 durum/geçiş/DFS/projeksiyon/replay ve Python sonuç köprüsü ayrıca taşınmalıdır. Kapalı TEST açılmaz; model, ID, kaynak, sözlük veya dilsel kurallar değişmez.