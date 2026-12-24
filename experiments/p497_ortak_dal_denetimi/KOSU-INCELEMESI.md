# P497 · 26 eski dalın ortak aday denetimi

**348 TRAIN konumunda 186 tek yol, 65 çoklu yol, 94 önerisiz konum ve üç inceleme var.** 26 dalın tamamı kayıtlarla temsil edildi. Bu çalışma arşivdeki önerilerin bağdaşmasını ölçüyor. Ham metinde kapsama ve bağımsız doğruluk henüz ölçülmedi.

[Koşu](SONUC.md) · 26 dal (yerel kayıt) · Üç uyuşmazlık (yerel kayıt) · Bağlar (yerel kayıt)

## Hangi kayıtlar karşılaştırıldı?

- 539 arşiv satırından 310 farklı ana adres alındı. 16 paketteki 349 ize, ikilemelerin ikinci sözcükleri için 44 iz eklenince toplam 393 oldu. 385 TRAIN izi 348 hedefte toplandı. Dört CALIB çiftindeki sekiz sözcük ayrı tutuldu. Altısında öneri var.
- 235 adreste tek kayıt öneri verdi. 15 adreste öneri kümeleri aynıydı. “Tanımlama” için P451’deki üç yoldan ikisi P452 ile ortaktı. Dolu kümeler arasında boş kesişim görülmedi. Aynı kayıtların tekrarı bağımsız kanıt sayılmadı.
- P496 ile adresi ve yazımı ortak 20 konumda P496 önerisi yok. Dolayısıyla iki panel arasında doğrudan karşılaştırılabilen dolu sözcük önerisi sayısı sıfır. Eski 65 ve P496’daki 10 çoklu adres farklı deneylere ait.

## Üç uyarı neden oluştu?

P497 aktarımı P465’teki hedef önerilerini tek K08.2 koşulunda topladı. [P465’in iki ayrı bağlantı türü](../p465_eylem_adi_tamlama/KOSU-INCELEMESI.md) böylece aynı biçim koşuluna girdi. Eksiz adın VN_MA taşımaması beklenir. Üçü de adaylar içinde mevcut. K03.3 koşulu sağdaki iyelikli başta sınanır.

| Öbek | Eylem adı yolları | Eksiz ad | İki okumanın desteklediği baş yolu sayıları |
|---|---:|---:|---|
| bağlama noktası | 2 | 1 | 1 ve 1 |
| açıklama alanına | 4 | 1 | 2 ve 1 |
| Karşılaştırma tabanı | 5 | 1 | 2 ve 1 |

“Bağlama”nın kayıtlı kaynak yolu eksiz ad. Yalnız eylem adlarını tutmak bu yolu kaybettirir. Diğer iki örnekte ikinci kişi iyelikli başlar yalnız eski eylem adı seçeneğinde bulunuyor. Başları topluca bütün adaylarla çarpmak, arşivde bulunmayan çiftler üretir. “Karşılaştırma” için P464’ün beş eylem adı da aynı adreste. Dar bir incelemenin sessiz kaldığı eksiz ad ayrıca gösterilmeli.

## Bağlar ve koruma

P441’in 3.532 bağlantısının 3.520’sinde toplam 12.880 çift K03.1 ve K03.2 biçim koşullarını geçti. Diğer 12 bağlantı P441’in temkinli seçiminde zaten boştu. 3.516 bağlantıda ek sözcük önerisi yoktu. Dört bağlantıda yalnız sağ uç için birer öneri vardı ve her biri bir çiftle bağdaştı. İki ucu da ek öneriyle sınanan bağlantı yok. 423 bağlantıda K05.4 çoğul ve ilgi eki biçimi görüldü. Bu gözlem tek başına sahip sayısını belirlemiyor. K18.1’de beş, K18.2’de yedi ilişki ayrı kaldı.

P496’daki 10 çoklu öneri, altı açık ilişki ve 60 varlık kontrolü taşındı. Üç yazım ve 52 eski aday eksikliği dışarıda. Yol haritasında (yerel kayıt) ortak girdi, 98 işaretin erişilebilirliği, tam TRAIN kapsamı ve görülmemiş sözcük denetimleri açık.

## İzleyen adım

P498’de P465’in beş öbeğinde her seçeneği kendi hedefi, başı ve aday çiftleriyle denetle. 15 K08.2 izini birlikte izle. Kayıtlı kaynak çiftini yalnız son ölçümde aç. Eşgüdümde “donanım”ı “uygulama”ya taşıma. Tek yola zorlamadan hem dar kesişimi hem korunan alternatifleri raporla.

Koşu `20261220T221748978783Z` için 2.876 kaynak, 16 paket dosyası, 12 çıktı ve 35 sınama kaydı doğrulandı. Bu bir ajan incelemesidir. Deney tekrarlanmadı. P21, etiketler ve üretim sabit. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
