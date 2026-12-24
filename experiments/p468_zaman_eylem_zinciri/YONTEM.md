# P468 · Üçüncü dörtlü paket

## Önceden ayrılan kayıtlar

| Dal | Ana konum | Beklenti ve karşılaştırma |
|---|---:|---|
| K12.1 | 138 | P340’ın 139 konumundan P416 yazım kontrolü “sorunları giderken” çıkarıldı. Beklenen fiil yolu ve zaman dayanağı arşivden alınır. |
| K12.2 | 5 | P435’ten üç “çocukken”, bir “küçükken” ve bir “yaşındayken”. Cümle içindeki yüklem adresleri P467 incelemesinde ajan beklentisi olarak kaydedildi. |
| K14.1 | 6 | “Kayıp gidiyordu” ve P357’nin eylem zincirlerinden “uzayıp”, “uçup”, “kaybolup”, “çıkıp”, “geçip” ile çekimli git- örnekleri. |
| K14.2 | 3 | “Ekonomik kayıp”, “yakın bir kayıp” ve “ekonomik kayıplarımız”. Başın solundaki niteleyici beklenir. |

Üç tekrarı tekilleştirince 149 ana metin kalır. P359’daki “kayıptır” ad yüklemi ayrı kontrol olarak kalır. Son türü fiil olan bu yol K14.2’nin ad son türü şartını karşılamaz. Üç yazım ile 52 eski aday eksikliği hedef ya da kanıt olarak kullanılmaz.

## Karar ve ölçüm

Metinler ve mevcut adaylar bir kez okunur. P453 önbelleği, gerektiğinde sabit P21 kullanılır. Sözcük adresi P21 aralığıyla örtüşmezse anahtar eklenmez. P340’ın bağlam sınıfları, beklenen görev, konum ve kaynak yolları taramanın girdisi değildir. Örnekleri seçmek ve ölçmek için önceden görülmüş TRAIN kayıtları kullanılır.

- **Zaman bağı** için aynı grupta önce sağda, ardından solda en fazla 16 birim içinde kişi ve çekim taşıyan bir yüklem adayı aranır. En fazla bir virgül geçilebilir. Başka kayıttaki yüklem tahmin edilmez. P340’ın üç sonraki kayıt bağı ile başlık, konuşma ve içerik ipuçları toplamda tutulur. Türlerine göre sonuçlar karsilastirma.json içindedir.
- **K12.1** aynı anahtarda fiil, geniş zaman ve zarf-fiil sırası ister. Ek bağlam için yön, hâl, nesne, hareket, belirteç veya yardımcı fiil ipucu aranır. Bu deneme sınırlı bir fiil listesi kullanır. Yalın adın gerçek nesne veya özne olduğunu tek başına kanıtlamaz.
- **K12.2** için ad veya sıfat köklü durum, zaman yüklemi ve rakip geniş zamanlı fiil bulunmaması aranır. P435’teki kaynak yolları CONV_KEN, P416’daki kural COP_WHILE kullanır. Durum yorumu, aynı tabanda COP_WHILE adayının önerilmesi ve kaynak anahtarı desteği ayrı raporlanır. Kaynak ile kural anahtarı birbirine dönüştürülmez.
- **K14.1** için aynı grupta hemen ardından gelen çekimli hareket fiili, -Ip yolu ve ortak özne olasılığı aranır. Bitişiklik ve hareket sınıfı ortak özne için bir varsayım sağlar. Gerçek gönderge ayrıca doğrulanmış sayılmaz.
- **K14.2** için bir sıfat adayı, gerekirse aradaki “bir” ve ardından ad başı aranır. Başta -Ip rakibi veya iyelikli çoğul yapı aranır. Hareket zinciri önce değerlendirilir.

Görev eşleşmesi dalı, bağ eşleşmesi hem dalı hem karşı uç adresini gerektirir. Tam tercih ancak mevcut anahtar aynı bağlantıda desteklendiyse sayılır. K12.2 için fiziksel tercih etiketi uydurulmadı. İlgili sütundaki çizgi bu nedenle sıfır başarım anlamına gelmez. Bir bağla uyumlu tek öneri, aday evreninde tek anahtar bulunduğunu göstermez. Yanlış bağ, erteleme, fiziksel aday ve hedef dışı öneriler ayrı kaydedilir.

## P467 koruması

Kayıtlı 298 birimde önceki kararlar korunur. Yalnız ertelenen konumlarda iki ek bağlam denetlenir.

1. Aynı gruptaki iki eksiz adın virgülle sıralanması, nesne alabilen birinci tekil istek adayıyla birlikte değerlendirilir. “Domates, biber ekeyim” için görev ve yol ölçülür.
2. Yalın “ben”, sayıyla başlayan süre sıfatı, nominal öbek ve “bir” ile kurulan ad yükleminde hizalanmış sayısal birim geçilebilir. “Ben 30 yıllık öğretmen bir bayanım” için özne adresi ve ad yüklemi yolu birlikte ölçülür. Diğer sözcük dışı sınırlar korunur.

İki eski erteleme, 28 doğru karar, altı kontrol ve diğer birimler ayrı tutulur. P467’nin özgün sonuçları değiştirilmez. Bu çalışma ajan taslağıdır. Bağımsız başarı, üretime geçiş veya eğitim kararı vermez.
