# P499 · Bağlantı varsayımı ve sayı okuması

## Kapsam

P498’deki 3.532 bağlantıdan K05.4 biçimine uyan 423’ünde 1.206 aday çifti var. P441 bu bağlantıların tamamını varsayım olarak kaydetti. Geri kalan 3.109 bağlantı değişmeden taşınır. P435 kayıtlarından karar işlevine yalnız mevcut sol ve sağ adaylar verilir. Kaynak yolları, bağlam metni ve önceki kaynak değerlendirmeleri çiftlerin karşılaştırılmasında kullanılmaz. Kaynak puanlaması iki iz dosyası kaydedildikten sonra yapılır.

## Aynı aday çiftine uygulanan dört koşul

| Ad | İşlem |
|---|---|
| once | P498’in geçerli çiftlerini koru. |
| ilgi | Sol yolunda NUMBER_PL ve hemen ardından CASE_GEN bulunan çiftleri ayır. |
| zorla | İlgi kümesinde sağ yolun tek iyelik olayı POSS_3_PLUR olsun. Bu varsayımın bedelini ölç. |
| temkinli | Sol adaylarda ikinci tekil iyelik veya çoğul ilgi dışındaki bir ilgi okuması varsa ertele. Diğerlerinde ilgi kümesini koru. |

Son iki koşul aynı ilgi kümesinden ayrı ayrı başlar. Birinin kaybını diğerine ekleme. Boş kalan kümeler de ölçülür. Dört koşulun hiçbiri üretim kararı olarak uygulanmaz.

- K05.1 çoğul ad ve tekil iyelik, K05.2 çoğul ad ve çoğul iyelik, K05.3 tekil ad ve çoğul iyelik biçimidir. P416 biçim koşulları kullanılır. Bir bağlantı birden fazla dal içerebilir. “Bankacıların bir bölümü” gibi çoğul işaret taşımayan tekil iyelikli başlar üçlünün dışında kalabilir.
- K05.4 sol uçtaki bir biçimdir. K05.5 rakiplerini tam sol aday kümesinde ara. Ayrıca aynı kökte, aynı türlerde ve aynı çoğul zincirinin sonunda ilgi ile ikinci tekil iyeliğin yer değiştirdiği yolları say. Bu ayrım tek başına gerçek kişi uyumunu kanıtlamaz.
- Sağdaki üçlü için yalnız bir iyelik olayı bulunan yollarda, bitişik sayı ve iyelik olaylarını kaldırdıktan sonra kök, başlangıç türü, önceki olaylar, dış ekler ve bitiş türü aynı kalmalı. En az bir üyesi ilgili çiftlerde görülen ailelerde, mevcut üçlüyle bağlı üçlüyü ayrı say. Ayrı adaylardan gelen iki uç yeni bir çifte dönüştürülmez.

## Kaynak ve kontroller

İki ucun kaynak yolu P435’te mevcutsa, tam çifti aynı bağlantıda ara. Eksik aday ve karşılaştırma dışı kayıtları ayrı say. Tek farklı çift, boş öneri ve önceki çiftin kaybı ayrı anlamlar taşır. Kayıplar önceki eşleşmeler üzerinden hesaplanır. Bir bağlantıdaki kaynak biçimlerinin bulunması sözdizimsel ilişkinin doğrulandığı anlamına gelmez.

[P457’nin](../p457_ad_sahip_sayisi/KOSU-INCELEMESI.md) altı doğal hedefinde ve “tarihin verilerini” kontrolünde aynı sayı ailesini denetle. Son örnekte “tarihin” ilgi okuması kabul edilirse tekil uyum koşulunu sınarken alternatifleri işaretle. [P467’nin](../p467_kisi_istek_iyelik/KOSU-INCELEMESI.md) altı ikinci kişi örneğinde önceki tercih ve bağlantı korunuyor mu bak. “Niyetin” için eski kaynak ayrımını sakla. Bu gruplar 423 bağlantıya eklenmez.

Üç yazım ve 52 eski aday eksikliği ayrıdır. P498’in diğer sözcük incelemeleri tekrar çalıştırılmaz. Bu çalışma TRAIN geliştirme kayıtlarına ve önceki kontrollere dayanır.
