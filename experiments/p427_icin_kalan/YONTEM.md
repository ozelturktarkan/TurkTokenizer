# P427 · İlgi ve ilgeç okumalarını ayırmak için bağlam kanıtları

## Başlangıç ve kapsam

P426’nın tamamlanan koşusundan (yerel kayıt) COMMON sütunu alındı. 143 TRAIN bağının 15’i P425’in koşullu EK hesabında, 98’i COMMON ile askıda. 113 bağ tekrar puanlanmaz. P424’teki asıl eşgüdüm engeli bütün bu bağlantılarda sürüyor.

Kalan adresler (yerel kayıt) 30 bağlantı, 29 farklı içerik ve dokuz belge içeriyor. 2.1 belgesindeki 22 bağdan 2.1.4382/7 ve 2.1.4987/7 aynı metni ve aynı konumu taşıyor. Adres, metin imzası, imza ile birim çifti ve belge sayıları ayrı hesaplanır. Gruplar P426’nın ajan taslağıdır. Ön grup adları ve adresler biçimbilim kararına girdi olmaz.

| Ön inceleme | Bağ | Kayıtlı adaylarda görülen ayrım |
|---|---:|---|
| “hissetmem için beni”, “izlemem için beni” | 2 | -me + birinci tekil iyelik ile olumsuz geniş zaman + birinci tekil kişi aynı yüzeyde yarışıyor. “İzlemem” için izle- ve iz + yapım eki yolları birbirine karıştırılmamalı. |
| “düzenleme ve silme için araç çubuğu”, “standart sapma için normal dağılımı” | 2 | İyeliksiz isim-fiil ve olumsuz emir birlikte var. “Silme” için yalın ad ve zarf da kayıtlı. İlkinde paralel isim-fiiller, ikincisinde sıfat ve ad öbeği olasılıkları incelenir. |
| Diğer bağlamlar | 25 | “Bu komut”, “dosyalar ve klasörler”, “sokak köpekleri” farklı sol destekler sunar. Sağda “verileri” gibi belirtme adayları veya “veri hücresi” gibi yerel öbekler bulunabilir. |
| “Bunu için okul alışverişi” | 1 | “Bunu” için belirtme durumundaki adıl ile ad kökenli adaylar var. Kaynak değişmeden kalır. Bu konum P417’nin eski yazım kontrollerine eklenmez. |

## Ölçüm

[Hazırlık](hazirla.py) P426 denetim makbuzunu, önceki paketleri, kayıtlı bağlantıları ve P21 sözleşmesini doğrular. Önbellek (yerel kayıt) gerekli yüzeyler için P11 TRAIN kayıtlarını ve bunların üzerine P21 aday değişimlerini kullanır. Çalıştırıcı eski deneyleri çağırmaz.

[Bağlam denetimi](baglam.py) aynı P21 grubunda ilerler. Sol uçtan üç sözcük geriye ve önerilen baştan en çok beş sözcük ileriye bakar. Noktalama, korumalı aralık, ayrılmış kontrol adresi, bire bir eşlenmeyen birim veya eksik aday aramayı o yönde durdurur. İki sözcük arasındaki yatay boşluk korunur.

Her yeni askı için merkezde yalın ilgeç adayı ve P425’te önerilen gerçek ilgi–üçüncü kişi iyelik çifti birlikte bulunmalı. Sol ve sağ kanıtlar aşağıdaki sırayla eklenir.

1. **SOL** aynı kök, kök türü ve türetim dizisi üzerinde iyelikli -ma / -me ile olumsuz geniş zamanın birinci tekil kişi yollarını eşleştirir. Diğer olasılık niteleyici + ad, ad + üçüncü kişi iyelikli ad ya da bağlaçla sıralanan iki ad öbeğidir. Yalın -ma / -me ve olumsuz emir çifti ayrıca kayda girer. Bu çift kendi başına askı üretemez.
2. **IKI_YAN** sol desteğe ek olarak birinci tekil yarışmasında hemen sağdaki başta aynı kişiyle uyumlu belirtme durumunda adıl arar. “Beni” nesne olabilir. Özne ile nesnenin aynı kişiye gönderimi zorunlu bir dilbilgisi kuralı sayılmaz. Diğer bağlarda önerilen başın aynı gövdeli belirtme adayı veya “için” ile baş arasındaki son sözcüğün yerel niteleyici ya da ad olabilmesi aranır.
3. **BIRLIKTE** ilk iki koşula ek olarak önerilen başı izleyen en çok beş konumda aynı aday üzerinde zaman veya kip, varsa ek fiil ve kişi zinciri arar. Emirde yalnız ikinci çoğul kabul edilir. Bir çekimli yolun varlığı, yüklemin kesin olarak bulunduğunu göstermez.

Üç sütun da aynı COMMON başlangıcından hesaplanır. 29 uygun bağ içindeki yeni askı ve açık kalanlar ayrı raporlanır. 143’lük tabloda toplam askı 113 ile yeni askıların toplamıdır. Açık sayısına ayrıca kaynaktaki bir adres dahildir. Her yeni askı koşullu bir önerinin ertelenmesidir. Hiçbir aday seçilmez, elenmez veya etiketlenmez.

## Denetim

[Koşu](incele.py) “açıklamak”, “yeltenmemesi”, “söylediğim” ve “yansıtmadıkları” örneklerini eski askılar içinde izler. “Bizim düşüncemiz” ve “teröristlerin liderlerini” yeniden bağlam denetimine girer. Beş kurma kesitte beklenen yollar P426 ile karşılaştırılır. Bunlarda önerilmiş gerçek bir sağ bağlantı bulunmadığından yalnız aday koruması sınanır. P417’nin üç yazım ve 52 aday eksikliği adresi bağlam kanıtı olamaz.

[Yapısal sınamalar](kontrol.py) yapay anahtarlarla gövde ve kişi eşleşmesini, yanlış bağları, iç içe koşulları ve sınırları denetler. Koşu bitince özellikle geniş ve dar sütunların ayrıştığı satırlara ve 2.1 belgesi dışındaki desteğe bakılmalı. Bu geliştirme verisinden bağımsız doğruluk veya yeni sözcüklere genelleme sonucu çıkarılamaz. P21, A1, A2/A3 ve kapalı TEST korunur.
