# P550 · Bildirim yüklemi, çoğul ad ve ortak baş

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P549 incelemesi](../p549_kok_ve_yan_cumle/KOSU-INCELEMESI.md)

Bu klasördeki **BASLAT.cmd** tek bir yerel CPU koşusu açar. Durum status.json, günlük runs altındaki koşu klasöründe run.log içindedir. Koşu bittiğinde SONUC.md ve ETIKETLER.md oluşur. Aynı hazırlıkla yeniden açılırsa makbuzla kapanan öneriler yeniden hesaplanmaz.

## Paydalar

- P549’da kaynakla uyuşan 137 kontrolü, yeni toplamdan bağımsız olarak tek tek denetle. 146 konum P543 A’nın ayrılmış ana kayıtlarındaki tam aday çiftleridir. Her adreste P543 A ilk seçiminden başla. P549’la ve ilk seçimle ayrı karşılaştır.
- Dokuz cümledeki 10 hedef 146 kontrolün içindedir. Üç eski kaybın geri kazanılması, beş açık fırsatta yeni eşleşme ve iki kazanımın korunması ayrı sayılır. İki kazanım 137’nin içindedir. Diğer 136 konumda 135 korunacak eşleşme ve bir açık uyuşmazlık vardır.
- Panel 412 DEV ve 103 web konumundan oluşur. 390 DEV ve 99 web eşleşmesi için hem aynı kanonik çözümlemeyi hem fiziksel token dizisini ara. Önce P549’dan devam et. Sonra yalnız -DIK için P185’e dönerek yeniden bulmayı ölç. Diğer iki desen önceki seçimde kalır. Tekil olmayan fiziksel öneride başlangıç korunur. 15 eksik kaynak yolunu seçici kaybı sayma.
- Önceki dört “sandığın” notunu ayrı tut. Bunlar P549’dan aktarılır, yeni kazanım veya düzeltme sayılmaz.

## Karar süreci

P549’un düzeltilmiş bağlam eşlemesi ve P21 önbelleği kullanılır. Eski dizindeki 180 adresin yalnızca 146 ayrılmış konumu için karşılaştırma yapılır. P549’un ilk adayları, kök alternatifleri ve bağlam kayıtları doğrulanır. Dokuz cümlenin adresleri, grup adları, önceki başarı, puan farkı ve kaynak etiketleri karar işlevine verilmez. Ölçüm öneriler kapatıldıktan sonra yapılır.

1. İki -DIK adayının kökü, çatı ve türetim dizisi, kişi ve dış çekimi eşleşmelidir. Geniş sütun dilsel yorumu gösterir. Dar seçim, ilgi eki taşıyan bir ad kökü rakibi yoksa ve ikinci kanıt yeterliyse mevcut iki aday arasında değişebilir. Geri kalan durumlarda ilk seçimi tutar.
2. Edilgen bildirim yüklemi içerik okumasına işaret edebilir. Dar değişiklik için aynı çözümleme yolunda yeterlik ve çekimli yüklem birlikte aranır. İlişki sözcüğüyle kurulan bildirimlerde iyelik ve bulunma aynı ad yolunda doğrulanır. Bunlar bu deneyde sınanan varsayımlardır.
3. Yalın çoğul ile türemiş eylem aynı biçimde yarışıyorsa çoğul okumasını ayrıca izle. Dar öneri için virgülden sonra aynı kişide iyelik ve yönelme taşıyan koşut olayla ayrı yüklem aranır. Tek başına çoğul bilgi vermez.
4. Bağlaç sonrası olası çekimli fiilde, ad ile iyelikli baş veya sıfat-fiil ile ad bağlantısı varsa bu rakibi kayda geçirip aramayı sürdür. Kişi uyumlu ikinci -DIK ve bildirim adı ortak bağ için kanıttır. Belirsiz sınırı zorlama. Koşul için bulunma hâlli kalıpla virgül ve sonraki çekimli yüklemi birlikte incele. Yer, başlık ve paylaşılan ad gibi zayıf niteleme yorumlarını da raporla.

Kurallar bu örnekler görüldükten sonra tasarlandı. Geliştirme denetimi bağımsız sonuç vermez. Geniş yorum ile kaynak uyuşmazlığı tek başına etiket hatası göstermez. Eğitim, model puanlama, A2 kalibrasyonu, BPE uygulaması, üretim değişikliği ve kapalı TEST kullanımı yoktur. P21 sabit ve P185 mevcut A2’siyle deney tabanıdır.

## Çıktılar

- hedef_10.tsv ve kontrol_146.tsv ilk seçim, P549, geniş okuma, dar öneri, karar nedeni ve kaynak karşılaştırmalarını içerir.
- panel_515.tsv iki başlangıcı, kanonik yolları ve dizileri gösterir. P547 sütunu P549’un aynen devraldığı eski yolu korur.
- kok_4.tsv önceki dört öneriyi ayrı saklar. ETIKETLER.md her hedef için gerekçeyi ve bağlamı gösterir.
- oneriler.json, oneri_makbuzu.json, kontroller.json, sonuclar.json ve receipt.json kayıtları yeniden doğrulamaya ayrılmıştır. Kaybedilen eşleşme olursa sonuç raporuna yazılır.
