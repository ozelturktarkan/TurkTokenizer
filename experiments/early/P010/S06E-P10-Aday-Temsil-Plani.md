# P10 — kalan aday ve temsil boşlukları

Amaç: TRAIN üzerinde gösterilebilen sistematik eksikleri gidermek; değişen adaylarla seçiciyi ve güven kapısını birlikte yeniden eğitmek. Yaklaşık %90 doğru morfolojik kabul hedefi korunur. BPE kotası uygulanmaz. P10 ayrı deneysel pakettir.

## Değişiklikler

- Şapka işareti atılmış yazılışlar, kaynak sözlükten ayrı kimlikli aday olarak üretilir. Özgün lemma, sözlük satırı ve kimlik adayda tutulur; girdi değiştirilmez. Aynı düz kök/lemma/türde zaten kayıt varsa varyant eklenmez: mevcut işlevsel anahtar `kâr/kar` anlam ayrımını öğretemez. `CompoundP3sg` kayıtları bu genişletmenin dışındadır.
- Kaynak sözlüğün `Time` alt türü ve kaynak dil bilgisindeki dört yön adı, uygun kök durumunda `-ki` yoluna erişir.
- İlgi zamirinden sonraki hâl eklerinde `n` bağlayıcısının kapsamı düzeltilir. Açık çoğuldan sonra bu bağlayıcı zorlanmaz.
- Açık `Reciprocal` sözlük girdisi ile mevcut fiil tabanı eşleşirse işteşlik yolu açılır. Her fiile serbest işteşlik eklenmez.
- `de/ye` köklerinde mevcut `nil` edilgen kaydı lisanslanır. Çatıyla türemiş ünsüz sonlu fiilin geniş zamanında tabanın tek heceli `Ar` varsayımı kullanılmaz.
- Kaynağın aynı `Able+Neg` etiketiyle gösterdiği `-(y)A+mA` ve `-(y)Abil+mA`, işlevsel düzeyde aynı sırayı taşır. Gerçek ek kayıtları, ham yüzeyler ve ID'ler ayrı kalır. Olumsuzluk-yeterlik sırası ters çevrilmez. `değildi` türü köksel olumsuz ek fiilin zaman sınırı ayrıca düzeltilir.

## Dayanaklar ve sınırlar

Pinli `upstream/base/data/TurkishMorphotactics.java`: zaman ilgisi 730–744, ilgi zamiri 1204–1215, türemiş fiilde geniş zaman 1853–1860, `de/ye` edilgeni 2159–2160. İşteşlik sözlükteki açık özniteliğe dayanır. Java'daki genel üretken işteşlik kuralı kapalıdır; burada yalnız sözlüğün doğruladığı taban-türev çiftleri açılır.

[TDK düzeltme işareti açıklaması](https://tdk.gov.tr/icerik/yazim-kurallari/duzeltme-isareti/) işaretin anlam ve söyleyiş ayrımlarını da taşıdığını gösterir. Bütün lemmalarda şapka silme eşdeğerliği uygulanmaz. Varyant ekleme, standart yazımın değiştiği iddiası değildir.

Kaynak etiketindeki yabancı özel adı isim sayma, sözlükselleşmiş kökü parçalanmış kökle topluca eşitleme veya hatalı etiketi sözlüğe ekleme yapılmaz. Ekten sonra gelen kesme işareti ve çok sözcüklü bileşik yapıları ayrı çalışma gerektirir.

## Dondurma, eğitim, ölçüm

P8 belge bölmeleri ve tekrar dışlamaları korunur; kapalı bölüm açılmaz. A1 tasarımı aynı 512 TRAIN cümlesinden ve pinli kaynaklardan yapılır. DEV/CALIB sözcükleri yalnız etiketsiz aday üretimine girer; ID uzantısına bu bölümlerden yeni yüzey eklenmez.

19 sözleşme kontrolü eski davranışları ve yeni pozitif/negatif örnekleri birlikte sınar. Bütün 74.967 farklı yüzey yeniden analiz edilir. Seçici aynı özellik ailesi ve eğitim bütçesiyle sıfırdan öğrenilir. Yeni seçicinin CALIB kararlarıyla risk modeli ve eşik yeniden öğrenilir. DEV'e göre kural/eşik ayarı yapılmaz.

ID uzantısı P9'un 233.255 kaydından sonra eklenir. P9 uzantısı yeniden sıralanmaz. BPE ham bayt kodlaması bağımsız kalır. Ret durumunda morfolojik ID yayımlanmaz.

Karşılaştırma aynı DEV üzerinde hem ortak P10 referansıyla hem özgün P9 referansıyla raporlanır. Aday erişimi, doğru seçim, doğru MORPH kapsamı, kabul içi uyuşmazlık, gerilemeler ve ID geri çözümü ayrı ölçülür. Yarı otomatik TrMor etiket uyumu, insan doğrulamalı karakter sınırı/ek ID doğruluğuyla aynı değildir.
