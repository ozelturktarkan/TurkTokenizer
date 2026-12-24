# P560 · İki A3 kolu, iki A2 ve 9/3 durdurma planı

**Birlikte inceleme taslağı.** Eğitim, yeni puanlama, kalibrasyon ve eşik araması yapılmadı. Dosyalar P558’in kayıtlı dizinlerinden hazırlanmıştır. Bu aşamada otomatik başlatma yok.

[Özellik tasarımı](OZELLIKLER.md) · [9/3 durdurma](DURDURMA.md) · [A2 kalibrasyonu](A2.md) · [Makinece okunabilir plan](plan.json) · Belge rolleri (yerel kayıt) · [Hazırlık özeti](ozet.json)

## Birlikte karar vereceğimiz öneri

İki A3 kolunu da aynı ayrımda sıfırdan eğitelim. Her iki kol için 9/3 erken durdurmayı aynı sıklıkta kullanalım. İki geçerli A3 kaydını karşılaştırdıktan sonra her birine kendi A2’sini kuralım. İki aşama arasına inceleme noktası koyalım. A3’ün tek başına önde olması güvenli kabulü garanti etmez.

| Karar | A kolu | B kolu |
|---|---|---|
| A1, sözlük, kimlikler, BPE | Donmuş P21 | Aynı |
| A3 özellikleri | P21 temel matrisi | Aynı matris ve 52 yeni bağlam sütunu |
| A3 hedefi | Mevcut kanonik adaylardan kaynak yolunu seçmek | Aynı |
| Başlangıç ve bütçe | Sıfır ağırlık, en fazla 250 yineleme | Aynı |
| En iyi kayıt | 17 durdurma belgesinin ortalama kaybı | Aynı belgeler, ayrı sayaçlar |
| A2 | A3-A’nın geri yüklenen ağırlıklarına bağlı A2-A | A3-B’ye bağlı A2-B |

B’de dört ayrım var. Bunlar eylem adının sayısı ve iyeliği, iyelik ve belirtme, -DIK biçiminde ad ve sıfat, edilgen gelecek zamanda yüklem ve sıfat-fiil. P559’daki örnekler bu ayrımları seçmemize yardım etti. Adresleri ve kaynak yanıtlarını modele vermeyeceğiz. Özellikler yalnız ham sözcükler ve hedefin kanonik yollarıyla hesaplanacak.

[P558 incelemesinde](../p558_genel_egitim_hazirligi/KOSU-INCELEMESI.md) eski P543 B, iç değerlendirmede dört eşleşme kazanırken üç iç rolün toplamında üç eşleşme geride kaldı. [P559’da](../p559_cogul_ve_yuklem/KOSU-INCELEMESI.md) üç çoğul biçim de eski modelin öğrenme grubundaydı. Bu yüzden P543 A tarihsel referans olarak korunuyor ve P560 için yeni temel kol öneriliyor.

## Veri ayrımı

| Rol | Belge | Örnek veya ön konum | Kullanım |
|---|---:|---:|---|
| A3 doğal öğrenme | 203 | 174.247 | 787.621 aday satırı |
| A3 durdurma | 17 | 10.247 | 44.790 aday satırı, yalnız doğrulama |
| P17 yardımcı | ayrı | 576 | 1.494 aday satırı, yalnız öğrenme |
| A2 uyarlama | 17 | 6.165 | Beş grup içinde yalnız diğer belgelerden tahmin |
| A2 eşik | 17 | 7.024 | 32 ek puan dışı konum ayrıca izlenir |
| İç değerlendirme | 17 | 4.989 | Altı ek puan dışı konum ayrıca izlenir |

P558’in 184.494 doğal örneği ilk iki satırda tam olarak bölündü. P558’in adres ve içerik korumaları önce uygulanır. Belge rolü tek başına bir örneği tekrar içeri alamaz. 17 durdurma belgesinin seçiminde etiket ve model puanı kullanılmadı. Belge kimliğinin ilk bölümüne göre mevcut iç değerlendirmenin 1 + 16 dağılımı izlendi. Farklı belgeler arasında ortak içerik taşıyanlar ve yardımcı metinle kesişenler durdurma seçimine katılmadı. Kalanlar sabit SHA-256 sırasıyla seçildi. 0 ve 2 önekli belge grupları yalnız öğrenmede temsil ediliyor. Bu ayrım bütün alanlarda genelleme iddiasına yetmez.

A2 uyarlama, eşik ve iç değerlendirme rolleri A3’ün öğrenmesine veya en iyi kayıt seçimine girmeyecek. A3’ün kontrol cümleleri dışındaki asıl iç karşılaştırması 3.347 matris örneğinde yapılacak. 7.053 örneğin tamamını ve koruma cümlelerini ayrı gösterelim. A2 ön konumlarına tek adaylı yerler ve doğru adayı eksik örnekler de girdiği için sayıları farklıdır.

## Eğitim ve bütçe

[P543 süreleri](../p543_kontrollu_a3/KOSU-INCELEMESI.md) bu bilgisayardaki en yakın geçmiş ölçüm. A 166 yinelemeyi 152,7 saniyede, B 149 yinelemeyi 137,7 saniyede tamamladı. Toplam 395,2 saniyenin 290,3 saniyesi optimizasyona gitti. A2 bu sürede yoktu. Geçmiş ortalama yineleme süreleriyle iki kolun da 250’ye ulaşması yalnız optimizasyonda yaklaşık 461 saniye eder. Yeni durdurma ve kalibrasyon maliyetleri ayrıca gelir.

| Gelecek iş | İş miktarı | Planlama payı |
|---|---|---:|
| Kaynak kontrolü, matris hazırlığı, özellik kapsamı | İki ortak dizin, B için 52 ek sütun | 2–5 dk |
| İki A3 eğitimi ve en iyi kayıt | Kol başına en fazla 250 yineleme, 50 doğrulama | 6–12 dk |
| İki A2 ve eşik | Toplam 24 lojistik uyarlama ve 2 olasılık dönüşümü | 4–8 dk |
| İç değerlendirme ve rapor | Sabit kararlar, belge bazlı karşılaştırma | 3–5 dk |

**İlk iki aşamanın toplamı 8–17 dakika, dört satırın toplamı 15–30 dakika olarak planlandı.** İki çalışma arasında kullanıcı değerlendirmesi için geçen süre dahil değil. A2 ve rapor payları ölçülmemiş tahminlerdir. 45 dakika ayırmak temkinli olur. Bu süre zorunlu kesme sınırı değildir. Tam DEV, web ve dil modeli karşılaştırmaları, önbelleğin baştan üretilmesi ve nihai büyük eğitim bu bütçenin dışındadır.

Yerel CPU, tek iş parçacığı ve sırayla iki kol öneriliyor. GPU veya ücretli servis gerekmiyor. Geçici planlama payı olarak 8 GiB kullanılabilir RAM ve 2 GiB boş disk öngördüm. Bunlar ölçülmüş tepe değerleri değil. Bir float32 ağırlık kaydı yaklaşık 4 MiB. Matrisler, geçici kopyalar ve karar izleri daha büyük kalemlerdir. Gelecek koşunun ilk bölümünde geçen süre, bellek ve yazılan dosya boyutları ölçülüp kalan süre tahmini güncellenmeli.

A3 için önceki L-BFGS-B ayarları, doğal ortalama çapraz entropi + 0,02 × yardımcı ortalama çapraz entropi + 0,000001 × ağırlık kareleri toplamı önerildi. İki kolda aynı öğrenme sırası ve sınırlamalar kullanılacak. Beş tamamlanmış yinelemede bir doğrulama yapılacak. Normal sabır 9, joker 3. İyileşmede ikisi de sıfırlanacak. Önceki optimizasyonun doğal yakınsaması da geçerli olacak. 9/3’ün kazanç veya zaman tasarrufu sağlayıp sağlamadığını bu iki kol tek başına ölçmez.

## Karşılaştırma nasıl okunacak?

- A3’te kaynak anahtarının ilk seçimde eşleşmesi, aday başına sıralama ve örnek başına negatif log olasılığı raporlanacak. Yeni yüzey ve yeni kök gruplarını eski P543 listesinden taşımayalım. Öğrenmedeki doğal ve yardımcı girdilerle yeniden belirleyelim. Ham bağlamda görülen yüzeyleri ve yalnız aday havuzunda görülen kökleri ayrıca belirtelim.
- Yeni yüzey, eğitim girdilerindeki sözcük ve bağlamlarda Türkçe küçük harfle hiç görülmemiş biçimdir. Dar yeni kök kesitinde ayrıca kaynak kökü öğrenme hedeflerinde ve öğrenme aday havuzunda bulunmayacak. Kök ve türün P21 sözlüğünde bulunması ayrıca raporlanacak. P21’de doğru aday yoksa seçici başarımının dışında tutulacak.
- 22 örnek, içlerindeki 17 geri kazanım, 142/146 kontrol ve 489/515 panel eşleşmesi önceki deneylerin koruma hedefleridir. Aynı yöntem ve aynı başlangıçla ölçülebilenleri karşılaştır. Ham A3, eski kurallı sonuç ve A2 sonrası kabul ayrı sütunlarda kalsın. Kayıpları net kazançla gizleme.
- P559’un üç çoğul örneği, “yapılacak”ın alternatif okuması ve adaysız “vaadetmekte” ayrıca izlenecek. Bir yolun alternatif olması ilk seçim başarısı sayılmayacak. Yazım hipotezi aday eklemeyecek.
- Yeni puanlayıcılarla karşılaştırmada [P185](../p544_a3_katki_ayrimi/P185-KARAR.md) uçtan uca geliştirme tabanıdır. Kabul edilen yanlış ve belirsiz örnekler, doğru kabul, BPE dönüşü, kimlik dizileri ve sınırlar birlikte değerlendirilecek. P200 bit/bayt ölçüsü ayrı bir çalışmadır.
- İç gruplar ve daha önce görülmüş DEV ile P225 geliştirme verisidir. Kapalı TEST kullanılmayacak. Üretime geçiş veya otomatik kazanan seçimi yok.

## Şu anki durum

P560 yalnız plan, veri ataması ve kaynak makbuzu içerir. Eğitim başlatıcısı ve onay kaydı oluşturulmadı. [Hazırlık](preparation.json) bu sürümün dosyalarına bağlıdır. Önce iki A3 kolunu ve 9/3 ayarlarını birlikte değerlendirelim. Sonraki adım, kullanıcı onaylarsa iki kontrollü A3 koşusunun paketini hazırlamak. A2 aşaması için önce A3 sonuçlarını inceleyelim.
