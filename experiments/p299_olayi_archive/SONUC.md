# P299 · “Olayı” hangi cümlelerde nesne?

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Konum konum gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Küçük harfle “olayı” yazılan 39 TRAIN konumunun 28’inde belirtme durumu öneriyoruz. 11’inde iyelik veya tamlama yolunu koruyoruz.** Kaynak, 39 konumun tamamında üçüncü tekil iyelik seçmiş. P15 ve P21’de her konumda belirtme adayı da var.

28 öneriye P298’deki iki “olayı duysa” örneği dahil. **26 yeni öneri** var. “Bu olayı yakından görmemize…” cümlesi 3.217.70/1 ve 3.217.212/1 adreslerinde birebir tekrarlanıyor. İki adres de korundu. 28 öneri 27 farklı cümleye, 26 yeni öneri 25 farklı cümleye karşılık geliyor.

| TRAIN yazılışı | Konum | Belirtme önerisi | İyelik veya tamlama | Farklı cümle metni |
|---|---:|---:|---:|---:|
| olayı | 39 | 28 | 11 | 38 |
| Olayı | 24 | 5 | 19 | 23 |

İkinci satır ayrı taramadır. İki yazılış bir cümlede birlikte geçtiği için toplamda 62 cümle adresi ve 60 farklı cümle metni var. Yorumlar mevcut geliştirme verisi üzerinde ajan taslağıdır.

## Aynı sözcükte iki farklı görev

Birbirini izleyen iki TRAIN cümlesi ayrımı açıkça gösteriyor.

| Adres | İfade | Çözüm |
|---|---|---|
| 3.159.30/3 | “istimlak **olayını** basından öğrendiğim” | olay + ı + nı · tamlama ve belirtme |
| 3.159.31/3 | “istimlak **olayı** hikâye edilirken” | olay + ı · tamlama, edilgen yapıda özne |
| 3.159.37/6 | “bu **olayı** protesto ediyor” | olay + ı · belirtme önerisi |

“İstimlak olayı” bir ad tamlaması. Öğrenilen şey bu tamlama olduğunda sonuna bir de belirtme eki geliyor. “Bu olayı protesto ediyor” cümlesinde ise olay doğrudan protesto edilen şey. Aynı harf dizisi, farklı görevler taşıyor.

[Desen kayıtları](DESENLER.md) içinde “tamlama” ile kişisel sahiplik anlamını ayırdık. Örneğin “Menemen olayı”, “bayrak olayı” ve “bu boşanma olayı” için kaynakta kullanılan POSS_3_SING, tamlama ekini karşılıyor.

## Nesneyi belirlerken

- **Yüklemi bul.** “Olayı içeren günlüğe gidin” cümlesinde günlük gidilecek yer, olay ise “içeren” sözcüğünün nesnesi.
- **Aradaki sözcükleri hesaba kat.** “Bu olayı yemeğe davet ettiğimiz yabancı konuklar duysa” örneğinde nesne ile eylem arasına beş sözcük giriyor.
- **Belirleyicinin neye bağlandığını kontrol et.** “Bu” veya “o” hemen soldayken 10 konumun tamamında belirtme önerildi. “Bu denetim olayı” ve “bu boşanma olayı” içinde işaret sözcüğü tamlamanın tümüne bağlanıyor.
- **Teknik yönergeleri ayrıca oku.** “Vermek istediğiniz olayı, ardından da Olayı Ver’i tıklatın” cümlesinde iki ayrı sözcük adresi var. İkinci kullanım bir komutun içinde. Bu cümle ve “bir grup olayı ... sıralayabilirsiniz” örneği, ikinci bir incelemeye açık olarak işaretlendi.

Bu ipuçları birer bağlam gözlemidir. P21’e otomatik bir kural eklenmedi.

## Dört aday ve aynı yüzey

| P21 yolu | Yüzey | Tam eğitimde yol sayısı |
|---|---|---:|
| olay/NOUN + CASE_ACC | olay + ı | 0 |
| olay/NOUN + POSS_3_SING | olay + ı | 63 |
| ol/VERB + VN_AY + CASE_ACC | ol + ay + ı | 0 |
| ol/VERB + VN_AY + POSS_3_SING | ol + ay + ı | 0 |

63, iki yazılışın aynı kanonik yol altında birleşmiş sayısıdır. 39 küçük harfli ve 24 büyük harfli konumun hepsinde sözlüksel **olay** adı bağlama uyuyor. Bu örneklerde ol- fiilinden türetim önermedik. [Desen kayıtları](DESENLER.md) ayrı bir karşılaştırma. “Rezil olayım” fiille, “algılama olayım” iyelikle okunabiliyor.

P15’te küçük harfli 39 konumda ikişer aday var. [Desen kayıtları](DESENLER.md) ek bir özel ad adayı bulunuyor. Kaynak onu seçmemiş. P21’in kayıtlı dört yolu içinde özel ad yok. Büyük harfli grubun 23’ü aynı teknik belgede. 16 “Kapanma Olayı” ve üç “Güvenilirlik Olayı” için tamlama yolunu koruduk. Üç cümle başında ve iki “Olayı Ver” komutunda belirtme önerdik. Bitişik noktalama veya kesmeyle ayrılmış bir hedef yazılışı bulunmadı.

## Kayıtlı seçimin sınırı

[Desen kayıtları](DESENLER.md) konumunda P21 iyelik yolunu seçmiş. Sekizi de kaynak etiketiyle aynı.

| Bölüm | Konum | Bağlamda belirtme önerisi | Canlı kabul |
|---|---:|---:|---:|
| İç değerlendirme | 4 | 4 | — |
| CALIB | 2 | 1 | — |
| DEV | 2 | 0 | 2 |

İç değerlendirmedeki dört adres 39 konumun içinde. CALIB’deki “olayı Başbakan Erdoğan’a iletiyor” için belirtme önerisi ayrı tutuldu. Her örnekte dört aday yarıştığı için ayrı bileşen puanlarının en güçlü rakibi değişebilir. Tek bir komşunun kararı nasıl etkilediği bu kayıtlardan çıkarılamaz.

BOUN ve IMST TRAIN’de 11 “olayı” tanığı var. Sekizinde belirtme, üçünde iyelik kaydı bulunuyor. İyelik etiketli örneklerden birinde sözdizimsel bağ nesne. Bu dış kayıtlar, etiketlerin ayrıca denetlenmesi gerektiğini gösteriyor.

## Devam

**P300’de “olayları” ve “Olayları” biçimlerini inceleyelim.** P15’te 57 küçük, altı büyük harfli konum var. 41’i üçüncü tekil iyelik, 20’si belirtme, ikisi üçüncü çoğul iyelik etiketli. [Desen kayıtları](DESENLER.md) DEV 3.144.44/14 “etkileşimleri ve olayları anlatan” örneğinde P21 belirtme seçmiş, kaynak iyelik göstermiş. Bu seçim kabul dışında kalmış.

P299’da 559 ilgili adresin altısı önceki arşivden geldi. 553 yeni adresle toplam **24.527 kayıt ve 159 kart** oldu. Kaynaklar, eğitim etiketleri, P21, ID’ler ve modeller değişmedi. Yeni deney başlatılmadı. Kapalı TEST açılmadı.
