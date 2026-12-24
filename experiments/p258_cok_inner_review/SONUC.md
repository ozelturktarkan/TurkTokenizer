# P258 · “Çok” yeni bağlamlarda nasıl çözümlenmiş?

15 Aralık 2026 · P21 iç seçicisinin kayıtlı önerileri · Ajan incelemesi

**160 konumun 141’inde “çok” için önerilen tam yol kaynakla eşleşti (%88,1).** Aynı yazılışla eğitim metinlerinde bulunmayan 15 sağ sözcüğün 14’ünde A1 kaynak yolu üretebilmiş. Bu 14’ün 11’inde kayıtlı öneri kaynakla uyumlu. Beşinde zaten tek aday var. Seçicinin birden fazla aday arasından doğru yolu bulduğu kısım **6/9**.

19 uyuşmazlığın yorumu ve 160 kayıt (yerel kayıt) · Bağlam taslağı (yerel kayıt) · Yollar ve eğitimdeki karşılıkları (yerel kayıt) · [Sayımlar](summary.json) · [Makbuz](receipt.json)

## Hangi bilgi gerçekten yeniydi?

“Çok” sözcüğü seçiciye tanıdık. P21’in iç eğitimindeki doğal örnekler arasında 1.261 kez geçiyor. Ayrılan 39 belgedeki sağ komşular ve bu komşularla kurulan ikililer ise her zaman eğitimde yok. Aşağıdaki satırlar birbirini dışlıyor. İlk iki sayısal sütun farklı sözcüklere ait.

| Eğitimde bulunan bilgi | “çok” uyumu | Sağ sözcüğün tam yol uyumu | Belge | Farklı sağ biçim |
|---|---:|---:|---:|---:|
| Aynı “çok + sağ sözcük” ikilisi var | 103/110 | 109/110 | 34 | 54 |
| Sağ biçim var, ikili yok | 27/35 | 35/35 | 22 | 33 |
| Sağ biçim de yok | 11/15 | 11/15 | 12 | 15 |
| **Toplam** | **141/160** | **155/160** | **39** | **102** |

İkili eğitimde geçtiğinde 103/110, geçmediğinde 38/50 hedef eşleşiyor. Gruplar bağlam ve etiket bileşimi bakımından farklı. Bu fark, modelin hangi örnekleri ezberlediğini göstermez. Aynı ikilide de hatalar var. “Çok şeyler” eğitimde bir kez DET olarak geçmesine rağmen iç model tekrarlanan alıntıda iki kez ADV önermiş. “Çok şey” için eğitimde 7 ADJ ve 5 DET kaydı var. İkilinin kendisi etiket seçmeye yetmiyor.

### Yeni sağ biçimlerin çözümlemesi

15 konumda “çok”un eşleştiği 11 örnek ile komşunun eşleştiği 11 örnek kısmen farklı. **10 konumda ikisi birden eşleşiyor.** “İnatlaşıyor” örneğinde yalnız hedef, “beğenerek” örneğinde yalnız sağ komşu kaynakla uyumlu. “Zorda”, “paraleldirler” ve “kayıtdışı” örneklerinde iki öneri de kaynaktan ayrılıyor.

| Sağ sözcükteki durum | Sayı | Örnekler |
|---|---:|---|
| Kaynak yolu tek aday | 5 | çirkindi, beğenerek, meraklıyım, ünlüdür, ilimizin |
| Birden fazla aday, kaynak yolu seçilmiş | 6 | üzen, ağlamış, düğmeliyse, benzetiyorum, yakınlaşıp, panikler |
| Birden fazla aday, başka yol seçilmiş | 3 | zorda, inatlaşıyor, paraleldirler |
| Kaynak yolu adaylar arasında yok | 1 | kayıtdışı |

“Düğmeliyse” örneğinde `düğme` ad kökü, `WITH → COP_COND → AGR_3_SING` zinciriyle seçilmiş. Eğitim sıklıklarında kök aynı türle 141, bu ek deseni farklı kökler dahil 16 kez geçiyor. Bu, tanıdık bir kök ve ek zincirinin yeni bir biçimde bir araya geldiği somut örneklerden biri.

15 sağ sözcüğün 14’ünün kaynak kökü aynı türle iç eğitim sıklıklarında var. On beşinin de kaynak ek deseni görülmüş. “Kayıtdışı” için kaynaktaki eksiz sıfat yolu erişilemezken seçilen yol ad ve iyelik eki taşıyor. Bu tek kayıttan bilinmeyen köklere ilişkin başarı oranı çıkarılamaz. A1 sözlüğünün sözcüğü içerip içermediği ayrıca incelenmelidir.

“Zorda”, “inatlaşıyor” ve “paraleldirler” için son türler kaynakla aynı. Ayrışma kök türünde başlıyor. Yalnız son türe bakmak bu üç sorunu örter. “Panikler” için ise “o daha çok panikler” bağlamında fiil okuması güçlü olmasına karşın model ve kaynak çoğul ad yolunda birleşiyor. Kaynak uyumu dilsel doğruluğu tek başına garanti etmiyor.

## Hedefteki 19 uyuşmazlık

| “çok” kaynak türü | Öneri ADV | Öneri DET | Kaynakla aynı |
|---|---:|---:|---:|
| ADV · zarf | 122 | 1 | 122/123 |
| DET · belirleyici | 8 | 19 | 19/27 |
| ADJ · sıfat | 6 | 1 | 0/7 |
| PROPN · özel ad | 3 | 0 | 0/3 |

Bütün hedeflerde arama tamamlanmış ve kaynak yolu adaylar arasında. İç A3 bu örneklerde yalnız ADV ve DET seçmiş. ADJ ve PROPN kaynaklı 10 örnekten bazıları başlık, özel ad kapsamı veya etiketleme ayrımı içeriyor. 19 uyuşmazlığın 15’inde sağdaki sözcüğün tam yolu zaten kaynakla eşleşiyor.

Bağlamları hedefin etiketi ve iç A3 önerisi gösterilmeden önce grupladım. Nitelik veya zarf derecesi olarak okunanlarda 94/101, eylemin derecesi veya sıklığında 17/19, ad öbeğinde miktarda 14/19 kaynak uyumu var. Diğerleri birden fazla okuma, karşılaştırma, yüklemde miktar ve “az çok” kalıbı. Bu işlevler sözcük türlerine bire bir çevrilemez. Önceki incelemelerden bilinen örnekler bulunduğu için taslak bağımsız bir insan değerlendirmesi sayılamaz.

### Hangi örnekler üzerinde çalışmalı?

- **4 konumda seçici hatası yorumu güçlü.** “Çok canlar yanıyor” ile iki kez geçen “çok şeyler yazılacak” miktar bildiriyor. Model kaynak DET yerine ADV önermiş. “Erkekler çok yakışıklı” örneğinde ise nitelik derecesi var. Model kaynak ADV yerine DET önermiş. Bunlar üç ayrı belge ve üç farklı bağlam.
- **9 konumda kaynak etiketi incelenmeli.** Örneğin “çok severek”, “çok beğenerek” ve “çok popüler” zarf okumasını destekliyor. “SİSTEMİN ÖNÜ ÇOK AÇIK” başlığında büyük harf özel ad kanıtı sağlamıyor.
- **6 konumda yorum henüz kesinleşmedi.** İki kalıp veya karşılaştırma, iki ADJ/DET ayrımı ve iki başlık veya adlandırma sınırı bulunuyor. Bu kayıtların tamamı tek tek açıklandı (yerel kayıt).

Sınıflamalar ajan taslağıdır. 19 uyuşmazlık resmi sayımda korundu. Modelin kaynakla eşleştiği bazı kuşkulu örnekler de ayrıca kaydedildi.

## Tekrarların etkisi

| Sayım | Hedef uyumu | Uyuşmazlık |
|---|---:|---:|
| Tüm konumlar | 141/160 (%88,1) | 19 |
| Aynı metin ve birim yalnız bir kez | 140/159 (%88,1) | 19 |
| İşaretlenen beş tekrar çifti birer kez | 137/155 (%88,4) | 18 |

Son satırda “çok şeyler” alıntısı, kredi riski haberindeki başlık ve iki aktarım, ayrıca “Çok akıllı bir kadın” tekrarı birleştirildi. Tekilleştirme aynı belge içindeki belirgin tekrarlarla sınırlı. Aynı cümlede ayrı işlevler üstlenen “çok” konumları korunuyor. Tekrarlar toplamı az etkiliyor ama “çok şeyler” için iki ayrı kanıt izlenimi yaratıyor.

## Kapsam ve yöntem

1. P257’nin 160 konumu (yerel kayıt) kimlik, birim, kaynak sözcük sırası, ham metin, sınır, belge ve bağlam imzasıyla eşleştirildi. P21 iç modelinin (yerel kayıt) doğal eğitim maskesinde 220 belgeden 189.155 örnek var. 160 hedefin tümü bu maskenin dışında. 39 belge ve 150 bağlam imzası eğitimdekilerle kesişmiyor.
2. Birim ile kaynak arşivindeki A3 önerileri karşılaştırıldı. P21’in **tam** modeli bu konumları eğitimde kullandı. Burada yalnız iç modelin kayıtlı önerileri (yerel kayıt) okundu. P185/P249 sonuçları veya A2 kabulleri bu sayılara katılmadı. 57 fit, 54 threshold ve 49 assessment kaydı iç seçicinin eğitimi dışında kaldı. Bu belge grupları geliştirmede daha önce kullanıldı.
3. Türkçe büyük ve küçük harfler birleştirildi. İkili varlığı kalan 1.225 P257 konumunda, sağ biçim varlığı P21 iç eğitim sıklıklarında arandı. 220 doğal eğitim belgesinin ham sözcükleri ve 576 P17 eğitim örneği ayrıca tarandı. Üç grubun üyeliği iki kayıtta da aynı çıktı. 15 biçim için noktalama sınırlarında da yazılı eşleşme bulunmadı. Bu tanım sabit sözlüğü, olası yazım çeşitlerini veya tüm geçmiş model geliştirmelerini kapsamıyor.
4. Ek deseni, kök türü ile başlayıp sıralı ek olaylarını ve son türü içeriyor. Eşleşme içinse kök dahil tam kanonik yol gerekiyor. Yeni çıkarım, eğitim, eşik seçimi veya kapalı TEST kullanımı yok. P21, kaynak etiketleri ve P255’in DEV sonucu değişmedi.

**P259 önerisi.** Aynı iç arşivde bu kez yalnız “çok”tan sonrasıyla sınırlamadan yeni biçimlerdeki kök türü rekabetini incele. Özellikle ad ve sıfatın aynı son türe gittiği durumlarda hangi bağlamın ayırt edici olduğuna bak. Kaynak adayı bulunmayanları, tek adaylıları ve seçicinin gerçekten karar verdiği çok adaylıları ayrı say. “Zorda”, “inatlaşıyor” ve “paraleldirler” bu ayrımı kontrol etmek için ilk üç örnek.
