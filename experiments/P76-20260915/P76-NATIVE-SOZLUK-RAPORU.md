# P76 — A1 sözlük katmanı ve kök seçimi

**A1 sözlük okuma, kök bulma/sıralama ve ad okuması kabulü aynı native Rust sürecine eklendi. Tam tokenizer için <10 MiB hedefi hâlâ açık.**

Tamamlanan sürüm **V2**. V1 temel kontrolleri, 12 pilot ve 50 metin /4.808 aday çağrısı eşitti; yoğun tekrarlanan disk okumaları görülünce koşu bilinçli durduruldu. V1 kaynak/protokol/binary/sonuç dosyaları aynen korunur. regression-failure-v1.json, bu amaçlı süreç durdurmasının EOF sonucudur; tespit edilmiş bir eşitlik farkı değildir. Durdurma gerekçesi regression-stop-v1.json içindedir.

V2, en fazla **128 kayıt /64 KiB ayrılmış kapasite** tutan FIFO okuma önbelleği ekler. Hem bulunan payload hem yok sonuçları saklanır. Veri sabit olduğundan kayıt çıkarma hesaplanan değeri değiştirmez. Bütün temel kontroller bu değişiklik nedeniyle V2 içinde tekrarlandı; V1/V2 kök izleri de eşit. Önbellek isabetleri, kayıt çıkarma, yeniden sorgu ve kapasiteyi aşan anahtarın saklanmadan okunması için 313 ek sorgu geçti.

P21'in sabit verilerinden türetilmiş P70 imajı tek seferlik aktarımda kullanıldı. Native yürütücü artık bütün Lexeme alanlarını, by_stem, seed_index, replay_lexemes, name_readings ve bağlı kök kayıtlarını doğrudan salt okunur dosyalardan okuyabiliyor. SQLite/pickle yalnız doğrulanmış eski imajın aktarımında kullanıldı; native yürütücü bunlara bağlı değil.

Kök araması Unicode karakter sınırlarındaki önekleri tarar, aynı ID'nin son değerini korur, sonuçları azalan kök uzunluğu/artan ID sırasıyla sıralar. Bağlı kökler özgün sözlük sırasıyla eklenir. Büyük harf, PROPN ve kesme konumu için grammar_p11._entry_allowed aynı şekilde yürütülür. Bu kontroller adayları değiştiren yeni kurallar değildir; mevcut fonksiyonun birebir taşımasıdır.

## Doğrulama

- **421.195 kayıt**: 118.647 giriş, 63.929 by_stem, 70.148 seed_index, 118.668 replay_lexemes, 49.782 name_readings, 21 bağlı kök anahtarı. Bütün alanlar, türler, liste sıraları ve ad okuması sözlük alan sırası eşit. Ek **48 eksik/özel anahtar** kontrolü geçti.
- **118.668 farklı tam Lexeme değeri** için seed_variants kümeleri eşit. Yalnız ID ile tekilleştirme yapılmadı. Ek **928 sentetik dal birleşimi**; ses düşmesi, yumuşama, ikizleşme, de/ye, ben/sen, o/bu/şu, küçültme kökleri ve Unicode bağlamları geçti.
- **142,437 kök seçimi**: bütün 70.148 seed_index anahtarı, bütün 63.929 gövdenin büyük harf/kesme bağlamı, 3,360 uç durum ve 5.000 sabit tohumlu rastgele bağlam. Toplam **1,240,923 kayıt** için sıra ve kabul bayrağı eşit.
- **12 pilot** ve **2.084 mevcut geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. Yeni native sözlük verileri ve kabul edilmiş kökler gerçek A1 DFS/projeksiyon/replay yoluna verildi. Yalnız yan çıktı karşılaştırması yapılmadı.
- Tam regresyonda **25,977 kök sorgusu**, **232,895 giriş kökü**, **115,552 kabul edilmiş kök** ve **6,704,296 sözlük sorgusu** native yürüdü. Önbellekler nedeniyle kök sorgu sayısı toplam aday çağrısıyla aynı olmak zorunda değildir.
- Bütün aday/puan/karar/tam sonuç özetleri P59 referansıyla eşleşti. **193.977 adayın 581.931 puanı**, **3.263.952 A2 ara özelliği**, **61.584 logit**, token ID'leri ve UTF-8 geri dönüşü aynı.
- Aynı süreçte A1 sözlük/A3/A2/codec 12 pilotun birleştirilmiş metninde çalıştırıldı; ardından 23 yoğun ham plan **3 tur / 69 kez** aynı süreçte işlendi. Tam sonuç, ham plan, segmentasyon, korunmuş aralıklar ve sınırlar eşit.
- P75'in main dışındaki **18 Rust modülü** bayt düzeyinde korundu. Bitmiş P75 testleri yeniden çalıştırılmadı; yeni birleşik P76 yolu ölçüldü.
- Kapalı TEST kullanılmadı. Bunlar mevcut regresyonda davranış eşitliği kontrolleridir; yeni bağımsız morfoloji doğruluğu ölçümü değildir.

## Bellek ve disk

| Ölçüm | MiB |
|---|---:|
| Birleşik native süreç yükleme RSS | 7.762 |
| Tam regresyon sonunda native RSS | 8.879 |
| Tam regresyon native tepe RSS | 9.168 |
| Son native özel bellek | 5.348 |
| Bütün P76 süreçlerinin en yüksek tepe RSS'i | 9.418 |
| Birleşik yoğun plan kontrolü tepe RSS | 9.367 |
| P76 sözlük dosyalarının disk alanı | 39.170 |
| Son tam tokenizer ölçümü — P70 uzun akış sonu RSS | 91.051 |

A3'ün bütün **4 MiB ağırlıkları**, A2, frekans/codec dosyaları, BPE, ham plan/P20 ve yeni sözlük katmanı aynı native süreçtedir. Büyük sözlük RAM'e alınmaz; küçük ikili aramalar ve gerektiği kadar kayıt okunur. Tekrarlanan tablo yanıtları sınırlı V2 önbelleğine girebilir. Ofset dizisi de dosyadadır. Kaynak model/katsayılar/ID/kurallar/kapsam değişmedi.

Tam regresyonda önbellek **4,566,625 isabet**, **2,683,248 dosya sorgusu**, **2,683,120 kayıt çıkarma** yaptı. Tepe saklanan kapasite **15,407 bayt**. 64 KiB sınırı vektör yapılarını, anahtar ve payload kapasitelerini sayar; allocator yönetim yükü ve geçici çıktı kopyaları ayrıca gerçek RSS ölçümüne girer. Bu sayılar işlem istatistiğidir; kontrollü bir hız karşılaştırması değildir.

Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin dosya önbelleği süreç RSS'ine dahil değildir; toplam makine RAM tasarrufu iddia edilmez. Bunlar sonlu girdilerde gözlenen ölçümlerdir, her büyüklükte metin için bellek üst sınırı değildir. Önceki native süreçle küçük farklar tek başına kesin maliyet/kazanç ölçümü değildir. Hız karşılaştırması yapılmadı.

## Kalan kapsam ve sonraki adım

**Bu ölçüm tam tokenizer belleği değildir.** A1 normalleştirme/erken girdi denetimi, morfotaktik başlangıç durumu/sınıflar/geçişler/bağlamlar, DFS, aday projeksiyonu ve typed replay hâlâ Python çalışma zamanına bağlıdır. Bazı fonksiyonlar P66 Cython derlemesinden geçer; bunlar Python nesnelerini kullanır ve bağımsız Rust süreç belleğinin dışındadır. Tercih JSON'u, ad kaynak bilgisinin JSON'dan sonuç nesnesine çevrilmesi, çıktı nesneleri ve doğrulayıcı da Python'da kalır.

Native seed_variants fonksiyonu bütün kayıtlarda ayrıca doğrulandı; kök seçiminde dondurulmuş seed_index kullanılır; kalan Python önek kuralları hâlâ Python seed_variants yardımcısını çağırır. Python Map/Sequence iterasyonları doğrulama köprüsünde referansa bağlıdır; bağımsız genel üretim API'si değildir. Seçili kararlı yükleyici değiştirilmedi. Toplam Python+native sistemin <10 MiB olduğu söylenemez.

Sonraki ayrı deney, aynı sözlük biçimini paylaşarak A1 başlangıç durumu, izin verilen sınıflar, yüzey/kök dönüşümleri ve önek uygunluğu gibi saf kuralları taşıyabilir; daha sonra geçiş/bağlam/DFS/projeksiyon/replay tamamlanmalıdır. Kaynak zinciri ve sonraki parça için karşılaştırma planı reporting/next-a1-slice.json içinde; bu bir kaynak haritasıdır, yeni kural uygulaması değildir. Sözlük/ID/aday kapsamı değiştirilmemeli. Tam hedef ancak bütün bu yol Python alt süreç desteği olmadan çalıştırılıp ölçülünce kapanabilir.

## Makbuzlar

protocol-v2.json runtime/test/veri kaynaklarını, derleyiciyi ve model kimliklerini; binary-v2.json yürütücüyü sabitler. data/build.json aktarılan her tablonun kökeni/özetini kaydeder. Bütün sonuçlar results dizinindedir. Kapanışta eski makbuzlar, protokol, bütün 2.084 sonuç satırı ve kaynak özetleri doğrulandı.

P70 44, P71 15, P72 29, P73 36, P74 42, P75 52, P69 42 ve C: 323 korunan dosya değişmedi. Yeni deney/veri/derleme/geçici/sonuç dosyaları V: üzerindedir. C: tarafında yalnız küçük devam notu vardır. Bitmiş P76 koşularını yeniden çalıştırma.
