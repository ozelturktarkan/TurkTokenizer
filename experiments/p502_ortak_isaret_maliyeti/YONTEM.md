# P502 · Karşılaştırma yöntemi

## Kapsam

P501 ile aynı 364.498 kaynak konumu ve 295.907 uygun konum esas alınır. Yalnız P15 TRAIN’in ham yazımları, P21 metin sınırları, P424’ün doğruladığı aday önbelleği ve P501’de eşleşmiş işaretler öneri katmanına girer. P416’nın üç yazım ve 52 aday eksikliği kontrolü hedef veya bağlam olarak kullanılamaz. Üçü de aynı olan ön geçiş, TRAIN ve teklif sonrası bit alanlarının yüzey bölümü A3’e açık alanla karşılaştırılır.

P417’nin 62 dalından en az bir gözlem tanımı olan 18 dal ele alınır. 44 dal için bu tablodan sonuç çıkarılamaz. Hiçbir dalın bütün sözdizimi ve anlam koşulları yalnız gözlem bitlerinden çıkarılamaz. Buradaki bağlar sınanacak varsayımlardır.

## Dört koşul

| Koşul | Öneri üreten kanıt |
|---|---|
| yuzey | Üç yüzey işareti ve P416 dalına uyan adaylar. K13 ve K15 için bağlamsız karşılaştırma. |
| bicim | Yüzey, adayların ortak biçimi ve karşıt çift uzlaşısı. Her dalın gözlenebilir koşulları ve kendi aday biçimi aranır. |
| ortak | Aynı biçim uzlaşısına ek olarak aşağıdaki bağlam ve o bağlamla uyumlu bir aday gerekir. |
| yol | Aynı bağlam korunur. Bir adayın gerekli işaretleri kendi üzerinde birlikte taşıması yeterlidir. Karşıt çiftte aynı kökten uyumlu iki aday gerekir. |

Son iki koşul arasındaki fark ana karşılaştırmadır. Yüzey ve biçim satırları tek başlarına karar vermek için tasarlanmadı. Dört koşul aynı aday listesini kullanır. Bir adaydan ötekine ek aktarılamaz.

## Bağlam varsayımları

- K02.2 için hemen solda yalın belirleyici ve küçük harfle başlayan çekimli ad aranır. K04.2 ilgi ekli sol aday ile dış hâlsiz üçüncü kişi iyeliğini eşler. Birinci ve ikinci kişi zamir okumaları bu bağlantıyı desteklemez.
- K05.1 ve K05.2 için “o” zamirinin ilgi ve çoğul ilgi okumaları ayrılır. K05.4, çoğul ilgi adayına hemen sağdaki üçüncü kişi iyeliğini dayanak alır. P500 karşılaştırmasında sağ adres de aynı olmalıdır. Sol aday desteği iki ucun birlikte doğruluğunu ölçmez.
- K08.4 için olumsuz eylem adı, ilgi, üçüncü tekil iyelik ve sağda ilgeç adayı aranır. K11.1 ve K11.2 aynı tabanlı olumlu ve olumsuz geniş zaman çiftine sağdaki eylem kanıtını ekler.
- K12.1 için P468’in zaman ve eylem çerçevesi, K13.3–5 için P469’un ayrılma, zaman ve eylem ayrımı, K13.6 için aynı pencere içinde eylem aranır.
- K15.2 ve K15.3 için sağdaki ad ve yüklem adayları karşılaştırılır. İkisi de mümkünse bu bağ kurulmaz. K15.4’te yeterlik veya “mümkün” ile derece ve P471 nitelik yordamı birlikte kullanılır. K16.2–3 için P472’nin gelecek zaman, niteleme ve içerik çözümlemesi kullanılır.

Doğrudan komşularda aynı grup ve uygun boşluk aranır. Eski yordamlar kendi pencere kurallarını korur. Yeni sözlük veya aday eklenmez. Olumlu oyların ortak adayı yoksa çelişki kaydedilir ve öneri verilmez. Kesişen önerilerde tek seçim zorlanmadan tüm destekli adaylar saklanır. Dal tablosu birleştirme öncesidir. Koşul tablosunda aynı adres bir kez sayılır.

## İz sonrası ölçüm

`izler.jsonl.gz` her cümle için bir satır saklar. Yalnız biçim eşleşmesi olan konumlarda ayrıntı bulunur. Sayısal yollar konumdaki sıralı P21 anahtarlarının sıfır tabanlı indisleridir. İz kapandıktan sonra P435 kaynak kayıtları adres, belge ve içerik imzasıyla eşlenir.

- `kosullar.tsv` öneri, tekil ve çoklu yolları, çelişkileri, erişilir kaynağı, kaynak desteğini, yanlış tek öneriyi ve aday eksiklerini ayırır. Tek önerinin doğruluğu için payda yalnız erişilir kaynaklı tek önerilerdir.
- `dallar_18.tsv` dal başına uzlaşıyı, olası biçimi ve bağlamla desteklenen konumları gösterir. `etki.tsv` ardışık üç geçişte desteğin gelişini ve kaybını, tekten çokluya geçişi ve yeni yanlış tek önerileri sayar. `degisim.tsv` son iki koşul arasında değişen, çelişen, yanlış tek öneri üreten veya eski seçiciyi düzeltebilecek konumları listeler.
- Önceki grup, P496 bağlam önerisi bulunan adreslerle P498 TRAIN önerilerinin birleşimidir. Adres ve yazımın tam eşleşmesi gerekir. Bölünmüş alt birimler birleştirilmez. Dışarıdaki öneriler kendiliğinden hata sayılmaz. P435’te eski seçim ve erişilir kaynak varsa tek önerinin o seçimin yerini alması halinde doğacak olası kazanç ve bozulma ayrı sayılır.
- `koruma.tsv` dışlanan 55 kontrolün yanında P494’ün altı açık bağını, P493’ün yedi rakibini ve P496’nın on çoklu çözümünü gösterir. Bu son 23 adresin kimlikleri karar vermede kullanılmaz.
- `girdiler.json` yerel tarama ve alt işlemlerin sürelerini içerir. Ortak önbellek, metin hazırlama, iz yazımı ve günlükler nedeniyle alt sürelerin toplamı duvar süresini vermez. Karşılaştırma süresi ayrıca raporlanır. Başlangıç denetimi ve son makbuz taraması ölçüme girmez.

Yeni yanlış tek öneri, kayıp veya çelişki varsa riskli karar ertelenir. Aday desteği tek başına başarı garantisi vermez. TRAIN geliştirme verisidir. Model puanı üretilmez, sözlük, etiket, fiziksel yol ve üretim değiştirilmez.
