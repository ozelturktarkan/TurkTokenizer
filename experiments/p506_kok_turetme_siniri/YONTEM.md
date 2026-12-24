# P506 · Yöntem ve yorum sınırları

## Kapsam

[P505 incelemesindeki](../p505_tdk_toplu_denetim/KOSU-INCELEMESI.md) 91 konum, 71 ham yazım, 53 kök ve 30 belge sabitlendi. P504’teki 42 ve P505’teki 49 destekli konum adresleriyle birer kez kullanılır. P505’te “diğer 34” arasında kalan 24 eski kök farkı bu kez ana tablodadır. 10 sıfat kontrolü, 132 ayrı yol ve 78 dışlama adresi bu çalışmanın dışındadır.

Konumlar ve hipotezler daha önce görülmüş geliştirme kayıtlarından seçildi. Hedefler hazırlıkta yalnız dosya yapısı ve kapsam denetimi için okunur. Tarama modülü `hedefler.json` içindeki adres ve ham yazımı kullanır. Grup, altın anahtar, kayıtlı öneri ve ajan yorumu taramadaki seçimleri belirlemez. P504’ten 14 ve P505’ten 409 yerel sorgu kullanılır. İki odak maddesinin ek özel ad bilgisi mevcut kayda bağlanır. Yalnız NFC ve Türkçe küçük harf sonrasında tam eşleşen madde ve açık tür etiketi dikkate alınır. Eksik özel ad alanı `?` ile gösterilir.

## Aynı kökten türetmeye izin veren sınırlar

1. Ham TRAIN yüzeyini adresiyle doğrula. Donmuş P21 sağlayıcısından her farklı yazımın adaylarını oku. Aynı kanonik anahtarı veren farklı fiziksel yolların tanıklarını bir araya getir.
2. Adayın kökünden başlayarak fiziksel ek parçalarını sırayla izle. Sadece gerçek ek bitimlerinde bir sözlük maddesi ara. Özgün kökü özel ad olan, yerleşim parçası veya miras alınmış iyeliği bulunan yolları kısaltma. Görünür ek ile olay kaydı farklıysa ilerleme. Sıfat sonrası sıfır adlaşması fiziksel yüzey tüketmez.
3. Dar inceleme `N_AGENT`, `N_NESS_PLACE`, `A_NESS`, `RELATED`, `WITH` ve `WITHOUT` ile sınırlıdır. Geniş inceleme ayrıca `VN_MA`, `PART_AN`, `PART_AOR` ve sıfat sonrası `ZERO_NOUN` geçişlerini izler. Geniş geçiş kullanıldıysa aynı sınır dar hanesine yazılmaz. TDK özel ad işareti 1 olan karşılıklar yalnız döküme yazılır. Eski 14 maddeden özel ad alanı bilinmeyenlerin belirsizliği sürer.
4. Yüzeyin baştan sınır noktasına kadar olan yazımı ve ara tür sözlükle uyumlu olmalı. “gençliğ + imden” gibi örneklerde yalnız fiziksel ekte değişim kaydı varsa ve sonraki yüzey ünlüyle başlıyorsa son ğ için k olasılığını da dene. Kalan olayların sırası, ara türleri ve son tür değişmez. Çoğul, iyelik, hâl ve diğer çekimler asla tüketilmez.
5. İzi kapattıktan sonra karşılaştırma görünümünü hedef anahtarıyla sınayıp kayıtlı öneri ile diğer adayları ayır. Örneğin “banka + cı + lık” içindeki ilk türetme “bankacı” başına uyabilir. Sonraki “lık” hâlâ denetlenir. “çalışanlarınca” yolundaki ek çoğulu silerek eşleşme kurmak yasaktır.

Özgün P21 anahtarı, önceki seçim ve türetme karşılaştırması ayrı sütunlardır. Bir konumda birden çok tanık olsa bile her toplama o konum bir kez girer. “Yalnız başka aday” eski seçimin eşleşmediği, farklı bir P21 yolundan aynı karşılaştırmanın kurulabildiği konumdur. Eski seçimin yanında başka uyumlu adaylar varsa `other_matches` alanında görülür. Arama eksikse, eski aday sayısı uyuşmazsa, önceki seçim bulunamazsa veya daha önce yok sayılan kaynak anahtarı doğrudan görünürse konum işaretlenir ve sınır eşleşmesi sayımına alınmaz.

## Dört grup

- **52 sınır** içinde 31 konumda ek dizisi sonu eşleşmişti. 21’inde kaynak yalındı ve eski yol aynı türle bitiyordu. Bu iki gözlem kök sınırını tek başına ispatlamaz. Tam sınır ve tür denetiminin kaçında kaldığını ölç.
- **6 uyuşmazlık** içinde “gurbetçileri”, ikinci “dişçinin”, “askerliklerini”, “bendenize”, “evcilik” ve “idarecilerince” var. İlk fark sütunu aynı kökte türü, ardından sayı, iyelik, hâl, kişi ve ek fiili bu öncelikle işaretler. Tam diziler ayrıca saklanır. Eski öneriden çıkan bir eşleşme yeniden inceleme gerektirir.
- **12 tür rakibi** için kök türü değiştirilmez. Emir yolu varsa bir önceki sözcükte yönelme adayı aranır. Örneğin “doktorunuza danışın” için bu, fiil okumasına yönelik bağlam işaretidir. Sağ ve sol büyük harf ve son noktalama da kaydedilir. Aynı yazım ve sağ komşu farklı kaynak yollarıyla görünürse yalnız inceleme işareti konur.
- **21 boş konum** için ham yüzey, Türkçe büyük ve küçük harf, ilk harf ve isim taslağının ayırdığı sınırda kesme denemeleri yapılır. Aynı kökü bulma, ekler ve son türle uyuşma, kök türü dahil tam yol ayrı ölçülür. Bunlar yazım önerisi değildir.

Sınırlı isim taslağı tüm ham biçimlerde yerel isim maddelerinden yalın, çoğul, bazı hâl, iyelik, -deki ve geçmiş ek fiil olasılıklarını karşılaştırır. Ünlü uyumunu ve bazı tampon sesleri kullanır. Kök ses değişimleri, tüm türler ve morfotaktiğin tamamı kapsam dışıdır. Taslak, özellikle birden fazla okuma ve sıfat veya fiil rakibi varken tek başına karar veremez. Ana sınır sayımına dahil edilmez.

## Karar

Bir eşleşme morfolojik yapı için inceleme kanıtıdır. Sözlük ekleme, etiket değiştirme veya doğruluk artışı kararı vermez. [Kararlı P21](../early/P021/README-STABLE.md), 345.127 kimlik, A1 sözleşmesi ve tam yol değerlendirmesi sabit. P503 kararı (yerel kayıt) geçerli. Ağ, eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST kullanımı yok.
