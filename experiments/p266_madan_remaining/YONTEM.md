# P266 · Arşiv incelemesinin kapsamı

[Sonuç](SONUC.md) · Bağlamlar (yerel kayıt) · Adaylar (yerel kayıt) · İlk notlar (yerel kayıt) · Okuma kaydı (yerel kayıt) · P15 ve P21 hedefleri (yerel kayıt) · [Karşılaştırma](karsilastirma.json)

## 1 · Önceden tanımlı liste

P265 bağlam seçimi (yerel kayıt) içinde `selection.screened` tablosunun `filter=ELIGIBLE` ve `review=false` satırlarını aldım. Her biçimde `after_sentence_exclusion` sayısını kontrol ettim. 44 ham yazılışın 140 konumunu korudum. Kısa bağlamın ilginçliğine, kaynak etiketine veya tahmin sonucuna göre eleme yapmadım. P265 ön taramasında kısa bağlamlar görülmüştü.

P262–P264’ün yazılış ve cümle dışlamaları geçerli. “Yüklemeden” için sıklık tablosundaki dört kaydın 2.1.6745/17 konumu daha önce görülen cümlede olduğu için çıkarıldı. Diğer üçü kaldı. R029’un cümlesinde P265 B03 ile ayrı bir hedef sözcük var. R139 önceki çalışmada bir komşu cümle olarak okunmuştu. Bu iki sözcüğün kendisi P265 hedefi değildi.

140 konum 55 belgede 135 cümleye karşılık geliyor. 2.1 belgesinden 51 konum var. R022/R128, R033/R035, R121/R122, R126/R127 ve R137/R138 aynı cümledeki ayrı konumlar. Son üçünde aynı yazılış tekrarlanıyor. R137 ve R138 aynı haber başlığının yinelenmesi. Cümle ortaklığını gösterip her eğitim satırını kendi konumunda tuttum. Aynı sözcük dizisi ile aynı hedef dizininin ikinci bir belge veya cümle kimliğinde tekrarı yok.

## 2 · İlk okuma

P15 iç TRAIN kayıtlarından cümle kimliği, belge, ham sözcükler ve hedef dizini gösterildi. Aday kümeleri, P11 aday arşivi ve P21 değişikliklerinden model puanı kullanılmadan alındı. P15’in hedef çözümlemesi ve P21’in eğitim maskesi ilk notlar yazılırken gösterilmedi. R001, R002, R037 ve R046 için çevre cümleleri de okundu. İlk notlar (yerel kayıt) bu cümlelerin kimliklerini içeriyor.

- **Z** eylemin yapılmaması, durumun korunması, koşul, gereksinim yokluğu veya tarz. “Fazla para harcamadan” gibi derece bildiren örneklerde eylemin hiç gerçekleşmediğini varsaymadım.
- **AD** bir ad veya adlaşmış eylemle kurulan ayrılma ilişkisi. Bu ilk okumada AD öne çıkmadı.
- **T+** “önce”, “evvel”, “önceki” gibi açık zaman işaretleri. Araya başka bir eylemin girdiği ortak bağlantılar da bu grupta.
- **T0** bağlamdan çıkarılan zaman sınırı veya “çok geçmeden” gibi kısa süre anlatımı. Kısa süre kalıplarını burada zaman işleviyle tuttum.
- **K** deyim, söylem kalıbı veya bütününde başka anlam veren olumsuzluk. **B** birden çok okumanın açık kalması.

T+, T0, K ve B için tam yol seçmedim. Z için Z, AD için A veya N ile işlev uyumu aranacağı önceden kaydedildi. Bağlamları, adayları, 140 gerekçeyi ve 18 karşılaştırma çiftini ilk aşamada dosyaya kaydettim. Okuma kaydının (yerel kayıt) SHA-256 özeti `244f210d9530189a375630d8c3b947594853d54547535c5fa2109a81ac537368`. Kaynak etiketlerini açmadan önce ve karşılaştırmadan sonra dosya özetleri kontrol edildi. Bu denetim kayıtların tutarlılığını gösterir. Bağımsız zaman damgası veya insan değerlendirmesi sağlamaz.

## 3 · Kaynağın ve eğitim hedefinin doğrulanması

P8 kaynak okuyucusu (yerel kayıt) yarı otomatik etiketlenmiş TrMor kaynağındaki hedefi ayrı okur, sonra adayları sıralayıp tekrarları kaldırır. Bu yüzden P15’te bir adayın listenin ilk veya ikinci sırasında bulunması, kaynak tercihinin nasıl oluştuğunu açıklamaz. P12 (yerel kayıt) ilk etiketi saklar. P14 (yerel kayıt) ve P15 (yerel kayıt) inceleme düzeltmelerini kaydeder. P266’da bu kodlar yalnız okundu. Ham karma veri dosyası açılmadı.

140 konumun tamamında P15 kalite alanı ORIGINAL, ilk ve mevcut etiket aynı. Her konumun P15 aday listesinde hem olumsuz zarf-fiil hem aynı tabanda adlaşma ve ayrılma var. P21 için de kök, kök türü ve önceki ekleri korunmuş karşı yol doğrulandı. Adlaşma yolu VN_MA ve CASE_ABL ile, zarf-fiil yolu CONV_MADAN ile sonlanıyor. Birden fazla taban varsa eğitim hedefiyle aynı taban üzerinden eşlendi. Diğer adaylar envanterde (yerel kayıt) saklandı.

P21’in 140 örneğinde belge ve sözcük konumu, ham yazılış, tüm kanonik aday anahtarları, `EXACT_WORD` hizası ve `inner_group=0` koşulu doğrulandı. Eğitim dizilerinde `starts` aralığının uzunluğu aday sayısıyla eşit. `good` dizisinde her aralıkta tek olumlu anahtar var ve o da kaydedilmiş hedef. Sıklık tablosu eğitim maskesinin yerine kullanılmadı.

## 4 · Birleşik sayım ve sınır

P265’in ortak kök adayı bulunan B33–B35 kayıtları birleşik sayıma katılmadı. P265’ten 32 ve P266’dan 140 konumun 172 ayrı cümle/sözcük adresi var. 166 ayrı cümle kimliği ve 164 ayrı bağlam imzası elde edildi. Aynı ham yazılış içindeki P15 kaynak etiketi, P21 tam eğitim anahtarı ve tam aday kümesi karşılaştırıldı. B23/R080 örneği etiketler açıldıktan sonra ayrıca seçildi.

İlk okumalar ajan taslağıdır. Herhangi bir modelin seçimi, A2 kabulü veya başarımı ölçülmedi. Aynı yazılışta hedefin sabit olması, bu örneklerdeki gözlemdir. Kaynağın etiketi hangi yöntemle belirlediğini veya modelin hangi özellikleri öğrendiğini tek başına kanıtlamaz.
