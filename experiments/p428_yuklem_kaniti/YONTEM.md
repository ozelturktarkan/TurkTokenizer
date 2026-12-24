# P428 · Rakip okuma varken yüklem kanıtı

## Sabit karşılaştırma

[P427 incelemesinde](../p427_icin_kalan/KOSU-INCELEMESI.md) “geçiş yapmak için” ve “sunduğu projeler hakkında” kesitlerinde tek yüklem dayanağı bağlamla uyuşmadı. P428, bu sorunun çözümünde ne kadar kanıt kaybettiğimizi ölçer.

[Hazırlık](hazirla.py) P427’nin tamamlanmış koşusunu ve denetim makbuzunu doğrular. Kaynak kontrolündeki 3.149.36/1 “Bunu için” dışarıda tutulur. Ölçüm kümesinde (yerel kayıt) 29 bağlantı, 28 farklı içerik ve sekiz belge var. Aynı metni taşıyan 2.1.4382/7 ile 2.1.4987/7 ayrı adresler olarak korunur.

Yalnız P427’de kaydedilen 26 yüklem konumundaki 41 çekimli yol karşılaştırılır. Önerilen başı izleyen en çok beş konum ve önceki durma noktaları sabit. Önceki sözcük ve varsa onun hemen solundaki tamlayan bu aralığın başından geriye taşamaz. Önerilen baş, ilk yüklem adayının sol komşusu olabilir. Noktalama, ayrılmış adres ve eksik aday sınırları değişmez. Yeni aday, yeni yüklem veya etiket üretilmez.

## Ortak algoritma

[Yüklem denetimi](yuklem.py) aday anahtarları üzerinde çalışır. Sözcük listesi, adres, belge ve örnek beklentisi almaz.

| Yöntem | Hangi yolun yüklem desteği zayıf sayılır? |
|---|---|
| P427 | Hiçbiri. Kayıtlı çekimli yollar başlangıçtır. |
| KABA | Bütün ikinci çoğul emirler ve aynı konumda çoğul ad bulunan üçüncü tekil geniş zamanlar. Ayrım gözetmeyen bir kuralın kaybını gösterir. |
| EMIR | İkinci çoğul emirle aynı yüzeyde yalın ilgeç adayı bulunur ve bir önceki sözcüğün bütün adayları mastarla sonlanan adlardır. |
| COGUL | Fiil yapımı + geniş zaman + üçüncü tekil kişi yolunun aynı gövdeli çoğul ad rakibi vardır ve bir önceki sözcük bu adı niteleyebilir. |
| BAGLAM | EMIR ve COGUL birlikte uygulanır. Yalnız iki denetimden de geçen yollar yüklem desteği verir. |

Çoğul karşılaştırmasında kök, kök türü, önceki olaylar ve hedef türleri eşleşir. Ad gövdesinde `MAKE` ile `NUMBER_PL`, sıfat gövdesinde `A_MAKE` ile `ZERO_NOUN + NUMBER_PL` karşılaştırılır. Niteleyici olarak yalın sıfat, belirleyici, sayı, -An sıfat-fiili veya iyelikli -DIK / -AcAK sıfat-fiili aranır. Son grupta bir önceki tamlayanın kişi uyumu ayrıca kaydedilir. Bu ek iz tek başına kararı değiştirmez.

Bir konumda tek bir güvenilir çekimli yol kalması desteği korur. Aynı bağlantıdaki başka bir konum da bağımsız destek verebilir. P427’de açık kalan yedi bağ her yöntemde açık kalır. Önceki 22 askıdan yalnız son yüklem desteğini yitirenler çıkar. Her sütun aynı başlangıçla karşılaştırılır.

## Beklentiler ve karşı örnekler

Önceden kaydedilen sekiz beklenti (yerel kayıt) altı cümleden gelir. Değerler, ilgili konumun yüklem kanıtı sağlayıp sağlamamasına ilişkin ajan yorumudur. [Karar izleri](incele.py) diske yazıldıktan sonra beklentiler rapora eklenir. Beklentiyle uyuşmamak geçerli bir deney sonucudur.

- “Geçiş yapmak için” kesitinde ikinci “için”in emir desteğinin zayıflaması, “veri hücresi seçin” kesitinde talimatın korunması beklenir.
- “Mimarın sunduğu projeler hakkında” içinde “sunduğu” niteleyici adayıdır. “Hakkında” sözcüğü örneğin dilsel yorumuna yardımcı olur. Algoritma bu sözcüğe özel bir kural kullanmaz.
- “Bazı şeyler yapmak istiyorum” içinde “şeyler”in çekimli desteği zayıflasa bile “istiyorum”un desteği ayrıca ölçülür.
- “Değişkenleri ve seçenekleri açıklar” içinde doğrudan fiil yolunun korunması beklenir.
- “Anlamı olan işlemler veya diğer görevler” içinde iki çoğul ad okuması ayrı ayrı izlenir. P427’de sol desteği eksik olan bağ zaten açıktır.

## Sayımlar ve yorum

P427’de 143 bağın 113’ü eski askı, 22’si yeni askı, yedisi açık ve biri kaynak kontrolünde. Her sütunda 143’lük genel tabloda 113 eski askı ve bir açık kaynak kontrolü taşınır. Dört önceki örnek, iki doğal ve beş kurma kontrol yeniden puanlanmaz. P417’nin üç yazım ve 52 aday eksikliği adresi de ayrı kalır.

[Yapısal kontroller](kontrol.py) kullanıcı koşusunda çalışır. Sonuçlar yol, konum, bağlantı ve farklı içerik düzeyinde raporlanır. 2.1 belgesindeki yoğunluk ile diğer belgelerin verileri ayrıca gösterilir. Kayıtlar geliştirmede kullanıldı. Bağımsız doğruluk veya yanlış kabul oranı ölçülmez. Sağ başın kendisinin doğru seçilip seçilmediği açık bir konudur.

P424 eşgüdüm engeli geçerlidir. Yüklem desteği kaybı doğru tamlama iddiası oluşturmaz. P21, A1, A2/A3 ve eğitim verisi değişmez. Kapalı TEST kullanılmaz.
