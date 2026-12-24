# P77 — A1 başlangıç ve yüzey kuralları

**Başlangıç durumu, sıralı ek sınıfları, kök/yüzey dönüşümü ve önek uygunluğu Rust sürecine taşındı. Tam tokenizer için 10 MiB altı hedefi hâlâ açık.**

P77, P76'nın native sözlük/A3/A2/codec/ham metin bileşenlerine dört A1 yardımcı zincirini ekler: _initial, _classes, _changed_stem ve _prefix_ok. Bütün etkili üst sınıf uygulamalarının sırası korunur. Native seed_variants artık önek istisnalarında da kullanılır. Türkçe fonetik/circumflex, son ünlü ve dört yönlü ünlü uyumu yardımcıları da Rust'tadır.

## Davranış eşitliği

- Bütün **118.668 tam sözlük değeri** için başlangıç Node'u ve ek sınıf sırası eşit. Ek 352 sentetik başlangıç/özellik önceliği ve 2.040 sınıf birleşimi geçti.
- Donmuş **742 etkin kayıt / 752 kayıt-morfem çifti**, 127 kök/özellik seçeneği ve beş durum biçimiyle **477.520 yüzey kontrolü** geçti. Çapraz çarpım yardımcı fonksiyon dallarını sınar; her birleşimin dilbilgisel bir yol olduğu iddia edilmez.
- 159 mevcut tam sözcüksel izin ve olumsuz kontrollerle **318 adım**, kabul edilen 477 sonraki sınıf listesi eşit. Yeni izin eklenmedi.
- **31.080 önek kontrolü**, **4.112 fonetik/Unicode bağlamı** eşit. Ses düşmesi, daralma, küçültme kökleri, ben/sen, o/bu/şu, de/ye, yumuşama ve ikizleşmenin sekiz iz türü sınandı.
- **12 pilot**, ardından mevcut **2.084 geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. Bütün tam sonuç/aday/puan/karar özetleri P59 referansıyla eşleşti; token ID'leri ve UTF-8 geri dönüşü aynı.
- **193.977 adayın 581.931 puanı**, **3.263.952 A2 ara özelliği**, **61.584 logit** eşit.
- Gerçek A1 arama/replay yolunda **69,710,768 native yüzey adımı**, **186,312 başlangıç**, **873,939 sonraki sınıf listesi** kullanıldı.
- Ek olarak **26,064 tam ham analiz**, bağımsız özgün Python/P66 çağrısıyla karşılaştırıldı. **758,372 ziyaret edilen durum**, arama tamamlanma bayrakları ve **0 bütçe durması** dahil tüm ham sonuç eşitti.
- Aynı native süreçte birleştirilmiş 12 pilot çalıştırıldıktan sonra **3 tur / 69 yoğun metin planı** geçti. Ham plan, segmentasyon, korunmuş aralıklar ve ortografik sınırlar eşit.

Bunlar mevcut regresyonun davranış eşitliği kontrolleridir. Kapalı TEST açılmadı; yeni bağımsız morfoloji doğruluğu ölçümü veya daha yüksek doğruluk iddiası yok.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Native süreç yükleme RSS | 7.770 |
| Tam regresyon sonunda native RSS | 8.793 |
| Tam regresyon native tepe RSS | 9.242 |
| Son native özel bellek | 5.469 |
| Bütün P77 kontrollerindeki en yüksek native tepe RSS | 9.398 |
| Birleşik yoğun plan kontrolü tepe RSS | 9.398 |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | 91.051 |

Özgün A3'ün bütün **4 MiB ağırlıkları**, önceki bileşenler ve P77 kuralları aynı native sürece dahildir. P76'nın 41,072,865 bayt sözlük dosyaları salt okunur paylaşılır; kopyalanmaz. Yeni 1.580 birleşik kök ID'si, 159 izin ve bayrak dosyaları toplam **57,194 bayttır**. Ofsetler ve tablolardaki değerler gerektiğinde dosyadan okunur.

Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin dosya önbelleği süreç RSS'ine dahil değildir. Ölçümler bu sonlu girdilerde gözlenmiştir; sınırsız metin için sabit bellek garantisi değildir. Hız karşılaştırması yapılmadı. Ayrı doğrulama süreçlerinin birlikte çalışması nedeniyle süreler performans kıyası olarak kullanılmamalıdır. Tek mevcut metindeki cProfile kaydı yalnız doğrulama maliyetinin incelenmesidir; o sürecin tepe belleği de bütün P77 kontrolleri üst sınırına dahildir.

**Rust sürecinin ölçümü, toplam tokenizer belleği değildir.** Tam Node nesneleri, geçiş/bağlam kuralları, DFS, projeksiyon, typed replay döngüsü, bazı JSON/sonuç nesneleri ve üretim yükleyicisi Python'a bağlıdır. Python ve doğrulama sürecinin belleği yukarıdaki native RSS'e dahil değildir. 228,734 MiB'den 10 MiB altına inen tam motor sonucu henüz yoktur; son tam motor P70 ölçümüdür.

## Bağlantı ve kalan iş

Doğrulama köprüsü özgün DFS/replay fonksiyonlarının özel AST kopyalarını kullanır. Native başlangıç ve yüzey çıktıları gerçek aramada kullanılır. Sınıf/kayıt/morfem sırası ve yığına ekleme sırası korunur. Her durum için en fazla 32 saf geçiş seçeneği önceden hesaplanıp tek native sorguda işlenir; uygun önekler için sonraki sınıflar birlikte döner. Kaynak kod, kurallar, bütçeler ve modeller değişmez. Tam ham analiz karşılaştırması bu çağrı gruplamasının arama sonucunu/ziyaret sayısını değiştirmediğini de sınar.

Geliştirme sırasında replay AST eşleştirmesi, aynı değişken adlarını kullanan son durum döngüsünü de yakalıyordu. Eşleştirme yalnız kök dönüşümü içeren döngüyle sınırlandı; protokol dondurulmadan önce bağlantının kurulup geri alınması doğrulandı. Donmuş V1 temel/pilot/tam regresyon/yoğun plan kontrolleri başarılıdır.

P76'nın main dışındaki **19 modülü** bayt düzeyinde korunur. Yeni Rust yüzey modülü ve ana protokol girişi eklenir. Seçili P21 yükleyicisi, model katsayıları, 345.127 ID, aday kapsamı ve sabit kilitler korunmuştur.

Sonraki adım, geçiş/bağlam/son durum denetim zincirlerinin aynı davranışla taşınmasıdır. **19 yöntem gövdesi / 326 kaynak satırı** reporting/next-a1-slice-complete.json içinde haritalandı. Bu harita uygulama değildir. Ardından DFS, aday projeksiyonu/replay ve bağımsız üretim API'si tamamlanıp tam süreç ölçülmelidir.

## Kanıtlar

protocol-v1.json kaynak/test/veri/derleyici/model kimliklerini, binary-v1.json yürütücüyü sabitler. results dizini tüm sonuçları ve 2.084 satırlık karşılaştırma izini tutar. release-receipt.json kapanış dosyalarını sabitler.

Eski makbuzlar ve **C üzerindeki 323 korunan dosya** doğrulandı; P70 44, P71 15, P72 29, P73 36, P74 42, P75 52, P76 91 ve P69 42 dosya değişmedi. Yeni deney/derleme/veri/geçici/sonuç dosyaları V diskindedir; C'ye yalnız küçük devam notu yazılır. Bitmiş P77 koşularını yeniden çalıştırma.
