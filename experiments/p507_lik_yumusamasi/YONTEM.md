# P507 · Ek çiftlerinin karşılaştırılması

## Soru ve dayanak

[P506](../p506_kok_turetme_siniri/KOSU-INCELEMESI.md) 52 ana konumun 43’ünde kayıtlı seçimden, ikisinde yalnız diğer adaylardan yapısal eşleşme elde etti. Yedi konum açık kaldı. Örneğin “adaylığını” biçiminde “adaylık” ile “aday + lığ” arasındaki bağı incelemek istiyoruz. P506’daki yöntem ğ için ek bir dönüşüm izi arıyordu. [Sabit ek tablosunda](../../registry/s05-v0.3.1.json) bu ekin ünlü öncesi biçimi ayrı kimlik taşıyabiliyor.

Deney, P506’nın seçilmiş 91 konumunda yürür. Hedef listesi [inceleme kaydından](../p506_kok_turetme_siniri/kosu_incelemesi.json) gelir. P506’da birbirinden farklı iki yedili grup vardı. Bu deneyin hedefleri, ana grupta hiçbir eşleşme bulunmayan yedi konumdur. Yalnız farklı adayla karşılık bulan yedi konum kontrollerde kalır.

## Karşılaştırma

1. Hazırlıkta P506 makbuzunu, önceki paketleri ve girdi yapılarını doğrula. Tarama aşamasında adres, ham yazım ve P506’nın yerel sözlük karşılıklarını kullan. Hedef anahtarı, eski seçim ve hedef grubu fiziksel eşleştirmeye verilmez. Önceki 423 sorgunun önbelleği kullanılır.
2. Ad tabanlı `N_NESS_PLACE` ve sıfat tabanlı `A_NESS` olaylarında dört ünlü için sekiz çift kur. Sert biçim için ünsüz veya sözcük sonu, yumuşak biçim için ünlü koşulu aranır. Kayıtlar aynı sınıfı, ünlü uyumunu, giriş türlerini ve NOUN çıkışını gerektirir. Çift kimlikleri kilitli kayıtlarla yüklü P21 arasında karşılaştırılır.
3. Önceki izler reddedilmiş sınırların fiziksel kimliğini içermediği için 71 farklı ham biçimin donmuş sağlayıcıdaki fiziksel parçalarını oku. Kanonik aday anahtarları ve anahtar başına fiziksel yol sayısı P506 ile uyuşmazsa dur. A2 ve A3 çalıştırılmaz.
4. P506’nın izin verdiği türetmelerin sonuna kadar fiziksel parçaları sırayla izle. Özel ad kökü, miras alınan iyelik ve yerleşim parçaları kapsam dışıdır. Sıfat sonrası sıfır adlaşması dışında görünür olay ve fiziksel parça uyuşmalıdır. Çoğul, hâl, iyelik ve fiil çekimi bu taramayı durdurur. Sınırdan önce birden çok türetme olabilir.
5. Yumuşak kaydın kimliği, ekin gerçek yazımı, gövdenin son ünlüsü, giriş ve çıkış türü ile sağdaki ünlüyü birlikte doğrula. Ekin karşılığını, yalnız bu çiftin k ile biten yüzeyini kullanarak ara. Tam yazım ve türle yerel sözlük kanıtı gerekir. Özel ad işareti 1 ise koru. Daha eski maddelerdeki bilinmeyen özel ad alanı `?` olarak kalır.
6. Elde edilen karşılaştırma anahtarında kalan bütün olaylar, sıraları, tür geçişleri ve son tür aynen korunur. `realization_rules` alanı kaydedilir. Ek çiftinin kendi kimliği yeterli kanıt sağladığında bu alanın ayrıca dolu olması gerekmez. Her ğ harfine uygulanan bir yazım değişikliği yoktur.
7. Fiziksel izleri kapattıktan sonra P506’nın özel ad koruması dışındaki karşılaştırmalarını başlangıç kümesi al. Yeni çiftlerin sağladığı görünümleri ekle. Bu eklemeli tasarımda önceki bağlantıların korunması beklenir. Özellikle yeni ve istenmeyen eşleşmeleri kontrol et. İlk 43 eşleşmenin korunması tek başına genelleme kanıtı oluşturmaz.

## Ölçüm ve sınırlar

Kayıtlı öneriden kaynak anahtarına ulaşma ile yalnız farklı bir adaydan ulaşma ayrı sayılır. Birden çok kayıt veya fiziksel yol aynı konumun sayısını artırmaz. Mevcut seçim uyumlu olsa bile diğer uyumlu adayların kimlikleri değişirse raporlanır. Tüm karşılaştırma kümesindeki değişiklik ile yalnız kaynakla uyuşan kümedeki değişiklik ayrı gösterilir. Kontrollerde yeni bir eşleşme otomatik olarak doğru kabul edilmez.

`fiziksel_izler.tsv` taramada ulaşılan iki ek ailesinin kayıtlarını gösterir. Başka bir olay yüzünden sınırdan önce duran yollar bu tabloda satır üretmeyebilir. Tüm konumlar ana tabloda kalır. `record` gözlenen fiziksel kimlik, `partner` doğrulanan k karşılığı, `rest` kalan yazım, `view` karşılaştırma anahtarıdır. `chosen` eski seçimi, `matches` bu görünümün hedefle tam uyuşmasını gösterir.

Hedefler daha önce görülen iç geliştirme sonuçlarından seçildi. Bu sınırlı inceleme yeni aday, model puanı veya bağımsız başarı ölçümü üretmez. [P21](../early/P021/README-STABLE.md), 345.127 kimlik ve P503 kararı (yerel kayıt) korunur. Eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST kullanımı yok.
