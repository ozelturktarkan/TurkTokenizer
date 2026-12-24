# P545 incelemesi · Hangi kararlar aynı bağlam bilgisiyle ayrılabilir?

**İlk hedef sağdaki ad başını ve cümledeki görevi doğrulamak.** 515 konumun hepsinde P21 ile P185 aynı kanonik çözümlemeyi önerdi. P21 bu konumları BPE’ye bıraktı, P185 kendi A2 kapısıyla morfolojik çözümü kabul etti. Bu seçilmiş örneklerde kabul farkını A2 yarattı. A3 sıralamasında iyileştirme için yalnız 16 konumda kaynak yolu mevcut.

Koşu (yerel kayıt) · 31 bağlam ve yorum (yerel kayıt) · 25 benzer kontrol (yerel kayıt) · [Sayısal döküm](kosu_incelemesi.json) · [Koşu makbuzu](runs/20261223T032739225059Z/receipt.json)

| Panel | Yeni kabul | Korunan eşleşme | A1’de yol yok | Aday var, aynı kimlikler | Aday var, farklı kimlikler |
|---|---:|---:|---:|---:|---:|
| DEV | 412 | 388 | 12 | 1 | 11 |
| P225 web | 103 | 96 | 3 | 2 | 2 |
| Toplam | 515 | 484 | 15 | 3 | 13 |

31 uyuşmazlık 26 farklı yazıma ve 22 belgeye ait. Erişilebilir 16 referansın 14’ü ikinci sırada. “Kemerini” üçüncü, “sandıkları” beşinci. Yalnız ilk iki adayı karşılaştırmak ikisini atlar. Puan farkı tek başına güven ölçüsü sağlamıyor. Örneğin “kaybettiği” için fark 0,165 iken “kazandığın” için 4,026.

DEV’de kanonik anahtar karşılaştırılır. DEV için aynı kimlik, seçilen dizinin referans adayının olası kodlamaları arasında bulunmasıdır. Webde P225’in kayıtlı dizisiyle doğrudan karşılaştırma yapılır ve tam eşleşme için anahtar da aranır. P225’te 103 konumun 98’inde kimlikler aynı, 96’sında kanonik anahtar da aynı. **İki ek kimlik eşleşmesi 96 kazanıma yeniden eklenmez.** Bu sayılar yeni kabullerle sınırlıdır. Genel doğruluk, bağımsız test veya BPE karşısında dil modeli kazancı ölçülmedi.

## Erişilebilir 16 yol için dört inceleme grubu

| Grup | DEV | Web | Aynı yapıda koruma | Öncelikli ayrım |
|---|---:|---:|---:|---|
| A · Sıfat-fiilin sağındaki ad | 1 | 2 | 0 | Adlaşmış fiilimsi ile adı niteleyen fiilimsi |
| B · Çoğul, kişi ve iyelik | 4 | 0 | 5 | Adın sayısı, sahibin sayısı ve nesne hâli |
| C · Kök, tür ve türetme | 5 | 1 | 7 | Sözlüksel biçim, adlaşma, ek fiil ve çatı |
| D · Cümledeki görev | 2 | 1 | 13 | Bağlaç, çekimli fiil, zamir, belirleyici ve özel ad |

Gruplar inceleme için oluşturuldu. Aşağıdaki dilsel yorumlar ajan taslağıdır. Kaynak etiketi, aday sırası veya önerilen düzeltme kesin doğru kabul edilmedi.

### A · Sağdaki ad başı

“Kaybettiği pazarı”, “gönderdiğin Peygamberine” ve “kazandığın şeyler” aynı yapıda. Her birinde iyelik aynı kalıyor. Birinci sırada ad, ikinci sırada sıfat çözümü bulunuyor. Her iki yol aynı kimlik dizisini veriyor. Açık bir ad başına bağlanan -DIK biçimini ayırmak morfolojik etiketi iyileştirebilir. Bu üç konumda dil modeline giden token dizisi değişmez.

Dış hâl ekini ve öbek sınırını da denetle. “İçerdiği bir özellik” araya belirleyici girebildiğini, “olmadığının incelenmesi” ise sonraki adın tek başına niteleme kanıtı vermediğini gösteriyor. -DIK içeren 10 koruma bu daha geniş sınama için önemlidir.

### B · Çoğul ve iyelik

“Vardıklarını” ve “ettiklerini” aynı tür ve ek sırasıyla seçilmiş. İkisinde de ikinci sıra kaynakla eşleşiyor, fakat istenen değişiklik farklı. İlkinde çoğul eki kalkıyor, ikincisinde iyelik üçüncü tekile dönüyor. Koşut yüklemlerin öznesini ve dış hâli ayrı incele. “Sandıkları” için uzak ad başı ve tekrarlanan yapı, “kemerini” için iyelik sahibinin kim olduğu belirleyici olabilir. “Beline … kemerini gerdanına” üçüncü kişiyi destekliyor. İkinci kişiye zorlamak riskli.

### C · Kök ve türetme

“Katılmayan arkadaşlar” için katıl- kökü, “kapalı alanda tutulmayan” için edilgen tut-ul- okuması güçlü. İki örnekte ek dizisi aynı rakipleri barındırıyor. Özneyle ilişkiyi ve eylemin aldığı tümleçleri karşılaştır. “Her bakımdan yerindedir” değerlendirme bildiriyor. “Kendi alanınızda” bağlamı ise sözlüksel alan adını destekliyor. “Mükellefin”, “atıklarla” ve “Karşımızda” için ad ve adlaşmış sıfat ayrımını yalnız çekimden çıkarmak güç.

### D · Cümledeki görev

“İster … ister …” örneğinde iki paralel ayrılma öbeği ve “biriktirin” yüklemi bağlaç okumasını destekliyor. Tekrarı tek başına yeterli sayma. “O, … kalsın” bağımsız özneyle, “Kırmızı lahananın” nitelemeyle uyumlu. Kaynağın belirleyici ve özel ad tercihlerini otomatik hedef yapmadan ayrıca incele.

## Koruma grubundan gelen uyarılar

25 ayrı doğru konumda (22 DEV, 3 web) seçilen yol ile kodlanabilen bir rakibinin yapısı, 16 uyuşmazlıktan birinin seçilen ve referans yollarıyla örtüşüyor. Eşleştirme iki yol için de başlangıç türü, sıralı ekler ve geçiş türleri, son tür ve iki kökün birbirine eşit olup olmadığını kullanıyor. Sözcük, puan ve sıra eşleştirmede kullanılmadı. Yön korundu. Bu sayı beklenen kayıp sayısı değildir.

- Zamirden belirleyiciye geçişin karşısında altı “o/O” ve üç “bu/BU” var. Sıfattan özel ada geçişin karşısında dört kontrol var.
- “Mükellefin” ile aynı ad ve adlaşmış sıfat ayrımını, ilgi ekiyle birlikte altı koruma taşıyor. Dış çekim türü serbest bırakılırsa aynı köklü ad ve sıfır türetimli sıfat arasında kalan 46 koruma var.
- P181_PAIRED_ACCEPT 30 uyuşmazlığın ve 472 kazanımın ortak kabul gerekçesi. Tek adaylı 10 uyuşmazlığa karşılık 236 koruma bulunuyor. Ek seçici de 515 konumun tümünde ana seçimle aynı fikirde. Bunların hiçbiri tek başına güvenli bir ret ölçütü sunmuyor.

## A1’de sunulmayan 15 yol

| İlk eksik bileşen | DEV | Web | Örnekler |
|---|---:|---:|---|
| Kök | 2 | 1 | OLAN × 2, karıştırmamak |
| Kök türü | 6 | 1 | pet × 5, alakart, tipo |
| Ek zinciri | 4 | 1 | geçirmelidirler, üzerlerinde, İçeri, gözdağı, kuşburnu |

İlk eksik bileşen, tüm adaylar içindeki en uzun ortak öneğe göre belirlendi. Beş “pet” bir belgeden, iki “OLAN” başka bir belgeden geliyor. Başlıktaki “OLAN” için özel ad etiketi kuşkulu. “Gözdağı” ve “kuşburnu”nda birleşik ad sonundaki iyeliğin nasıl temsil edildiği incelenmeli. Bu 15 konumda A3 kaynağı seçemez. Kaynağın eksikliği çalışma anında bilinemeyeceğinden A2 için doğrudan ret koşulu olarak kullanılamaz. BPE’ye dönüş ayrı raporlanmalı.

## Önerilen P546

Tek deneyde dört grubun tümünü aynı yöntemle incele. Önce ham cümle ve kullanılabilir adaylarla öbek sınırını, ad başını, yüklemi ve koşut yapıları çıkar. Sonra her adayın kendi kök, tür ve ek zincirinin bu ilişkilerle uyumunu denetle. Yetersiz kanıtta P185 kararını koru. Mevcut kararın yanında alternatif öneriyi kaydet. Kaynakları, adresleri, bu inceleme gruplarını ve kaynak sırasını karar mekanizmasına verme.

İlk inceleme önceliği aynı kimlikleri paylaşan üç niteleme ile “ister”, “Katılmayan” ve “yerindedir” olsun. Diğer 10 erişilebilir örnekte dilsel belirsizliği ayrıca kaydet. 15 eksik yolu ayrı izle. 484 kazanımın tamamını, özellikle 25 benzer kontrolü karşılaştır. Kanonik değişim, fiziksel değişim, kayıp ve BPE’ye dönüşü ayrı say. Yeni bir A3 seçilirse uçtan uca kullanımdan önce ona özgü A2 gerekir.

Koşu 20261223T032739225059Z. 299 kaynak, 12 paket dosyası, 29 sınamanın kaydı ve 12 çıktı doğrulandı. 422 cümledeki iki taramadan 515 adres karşılaştırıldı. Yeni deney, eğitim, A2 kalibrasyonu, eşik araması, etiket değişikliği veya kapalı TEST erişimi yapılmadı.
