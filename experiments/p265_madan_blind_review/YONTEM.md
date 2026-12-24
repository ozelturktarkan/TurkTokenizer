# P265 · İnceleme sırası ve sınırlar

[Sonuç](SONUC.md) · Etiketsiz bağlamlar (yerel kayıt) · Adaylar (yerel kayıt) · İlk notlar (yerel kayıt) · Okuma kaydı (yerel kayıt) · Kaynak ve eğitim hedefleri (yerel kayıt)

## 1 · Konumları seçme

- P21 belge planındaki iç TRAIN belgelerini kullandım. Kaynak metin P15 repaired-train arşivi. İlk geçişte kaynak cümlelerinden yalnız kimlik, belge ve ham sözcükler gösterildi. Seçilen konumların P15 çözümlemelerini, etiket sırasını, eğitim hedeflerini ve sıklıklarını ilk okumada kullanmadım. Adayların hangi yolları sunduğunu gördüm.
- P262’deki iç “-madan/-meden” kesitinin ve P262–P264 doğal tanıklarının 48 yazılışını Türkçe küçük harfle dışarıda tuttum. Kalan 162 ham yazılışın 63’ünde en az iki konum vardı. Büyük harfli ve küçük harfli ham yazılışlar tek çifte birleştirilmedi.
- Bu 189 konumdan, önceki çalışmalarda farklı bir sözcük için de olsa görülen üç cümle çıkarıldı. “Beklemeden” ve “çekinmeden” tek kaldı. “Yüklemeden” için üç konum kaldı. “Anlayamadan” ve “varamadan” için arşivde aranan iki yol yoktu.
- Her Z/A çiftinde kök, kök türü ve son olaylardan önceki ek dizisinin aynı olmasını aradım. Z sonu CONV_MADAN, A sonu VN_MA ve CASE_ABL. N doğrudan ad köküyle CASE_ABL. P11 aday arşivi ve varsa P21 değişiklik kaydı esas alındı. Adayları sıralayan bir model çalıştırılmadı.
- “Açıklamadan”, “değiştirmeden” ve “soyunmadan” için en az bir adayın kök yazılışı önceki çiftlerle ortaktı. Bu üçü dışarıda kalınca 56 yazılışta 172 konum kaldı. Buradaki yeni kök ifadesi yalnız P262–P264’teki karşılaştırma kümelerine göre kullanılır. Eğitimde hiç görülmemiş kök anlamına gelmez.
- Kısa bağlamlarda ad, kaynak, neden, niteleme veya zaman karşıtlığı olabileceğini düşündüğüm sekiz yazılışı ve dört kontrol yazılışını seçtim. Seçilen her yazılışın kalan tüm konumlarını aldım. Bu amaçlı bir incelemedir. Ayrıca “açıklamadan” için aç köküyle örtüşmeyi koruyarak üç konumu ayrı değerlendirdim. Bağlam dosyasında (yerel kayıt) seçim ve eleme bilgisi bulunuyor.

## 2 · Etiketleri görmeden not alma

İlk geçişte olayın gerçekleşme durumu, zaman ilişkisi, bağlantı kurulan sözcükler, işlev ve aday yolu için ayrı alanlar kullandım. B03–B07 ve B10 için aynı belgedeki çevre cümlelerini de ham metin olarak okudum. Bunları ayrı hedef veya modele verilmiş özellik saymadım.

İlk notları ve 18 çifti dosyaya kaydettim. Bağlam, aday ve ilk not dosyalarının SHA-256 özetlerini okuma kaydına (yerel kayıt) yazdım. Bu kaydın özeti `f6b10439c29361f4482fa5d5eeb96df28b0cbf89f1ca4a1b5cf321abf13a0ad8`. Kaynak karşılaştırmasından önce ve sonra bu özetleri denetledim. Bu kayıt dosya tutarlılığını denetlemeye yarıyor. Bağımsız zaman damgası, bağımsız hakem veya yeni değerlendirme verisi sağlamıyor.

## 3 · Kaynak ve eğitim maskesi

P15 kaydını cümle kimliği ve sıfırdan başlayan sözcük sırasıyla eşledim. Her konumda belgeyi, tüm sözcük dizisini ve hedef yazılışı kontrol ettim. 35 kaydın tamamında kalite alanı ORIGINAL ve ilk etiket mevcut etiketle aynı. Her kaynak aday listesinde WithoutHavingDoneSo mevcut.

P21 example-metadata ile training-labels dizilerinde her konum için belge grubu 0, doğrudan sözcük hizası EXACT_WORD, aynı ham yazılış, aynı aday anahtarları, doğru dizin aralığı ve tek olumlu hedef doğrulandı. Her yazılışın tüm örneklerinde aynı P15 aday sırası ve aynı tam P21 hedefi vardı. Bu inceleme, hedeflerin neden sabit kaldığını veya bir otomasyon kullanılıp kullanılmadığını belirlemiyor.

İlk okuma Z olduğunda Z, AD olduğunda A veya N ile işlev eşleşmesi aradım. Kök ve temsil sorunlarını ayrıca gösterdim. T+, T0, K ve B için uyum kararı vermedim. B10/B11 ile B31/B32’nin sözcük dizileri ve P21 bağlam imzaları kendi aralarında aynı. Tekrarsız sayımda ikinci konumları çıkardım. Yakın anlatımları birebir tekrar saymadım.

[Karşılaştırma dosyasında](karsilastirma.json) konumlar, çiftler, tam anahtarlar ve kararlar, [makbuzda](receipt.json) kullanılan dosyaların özetleri bulunur.
