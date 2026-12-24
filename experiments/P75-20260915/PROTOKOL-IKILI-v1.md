# P75 ikili protokol v1

Bu yürütücü bir doğrulama aracıdır. Başlık: 8 bayt P75A23v1. Ardından native RSS, özel bellek, tepe RSS için üç U64 gelir. Sayılar little-endian; metin/ham bayt çerçevesi U32 byte uzunluğu ile başlar.

Argümanlar: P75 bin/a23_plan_v1.exe, P71 data/weights-f32.bin, P73 data klasörü, P74 data klasörü. Büyük tablolar salt okunur paylaşılır.

P74'ün 0xffffffff ve 1..15 komutları korunur. Ham metin işlemleri için aşağıdakiler eklendi.

## Komut 16 — birleşik ham plan ve sınır

İstek: U32 metin sayısı; çerçeveli UTF-8 metinler.

Her metnin yanıtı:

1. U32 korunmuş aralık sayısı; her aralıkta start/end/kind U32.
2. U32 birim sayısı; her birimde start/end/kind/group/index U32. None için 0xffffffff.
3. U32 grup sayısı; her grupta U32 sözcük sayısı ve çerçeveli UTF-8 sözcükler.
4. U32 ortografik sınır sayısı; her kayıtta unit-index/reason/group-start/group-end/morph-members U32.

Konumlar ham Unicode kod noktası ofsetleridir. Kind sırası data/kinds.json içinde: LAYOUT, WORD, ABBREVIATION, IDENTIFIER, HYPHENATED, PUNCTUATION, URL, EMAIL, NUMBER, ORDINAL, CODE_FENCE, INLINE_CODE, LONG_RUN.

Sınır nedenleri P74 ile aynı: 0 SINGLE_WORD, 1 UNRESOLVED_ORTHOGRAPHIC_GROUP, 2 UNRESOLVED_ABBREVIATION.

Korunmuş aralıklar önce start/end/reason-metni sırasıyla sıralanır. Yalnız gerçekten örtüşen aralıklar birleştirilir; bitişik aralıklar ayrı kalır. Birleşirken sıralamadaki ilk neden korunur. Büyük/küçük harfe duyarlı korunan URL kuralı, segmentasyonun duyarsız URL kuralından ayrıdır.

## Komut 17 — doğrudan segmentasyon

İstek: U32 metin sayısı ve metinler; ardından U32 kısaltma sayısı ve çerçeveli kısaltmalar.

Yanıt: Her metin için U32 span sayısı; start/end/kind U32 üçlüleri.

Doğrudan segmentasyonun ayrı sınanması, korunmuş bir kod/URL bölgesindeki segmentasyon hatasının plan tarafından gizlenmesini önler. P19 her zaman sabit boş kısaltma kümesini kullanır; özel küme yalnız fonksiyon sözleşmesi testidir.

## Komut 18 — doğrudan korunmuş aralıklar

İstek: U32 metin sayısı ve metinler. Her yanıt U32 aralık sayısı ve start/end/kind U32 üçlüleridir.

## Komut 19 — yeni Unicode özellikleri

İstek: U32 skaler sayısı ve U32 kod noktaları. Yanıt her skaler için U32 bayrak değeridir.

Bayraklar: word_character=1, regex w=2, regex d=4, isdigit=8, islower=16, isupper=32, re.I ile h/t/p/s/w harflerine tek karakter eşleşmesi=64/128/256/512/1024. Tablolar Python 3.11 / Unicode 14.0.0 üzerinden oluşturulmuştur; bütün geçerli skalerlerle karşılaştırılır. P74 Unicode tabloları korunur.

## Bellek ve kapsam

Ham plan grup metinlerinin ikinci kopyasını tutmaz; orijinal karakter konumlarından çıktı üretir. P20 kayıtları geçerli P19 morfoloji birimlerinin tek boşluksuz kümede bulunması sözleşmesiyle sıralı yazılır. İkinci unit vektörü veya BTreeMap kurulmaz. Eski P74 genel boundary modülü yerinde durur. Bu yeni yazma yolunun bütün değerleri eski Python boundary fonksiyonuyla karşılaştırılır.

İstekler tamamen okunmadan yanıt yazılmaz; iki yönlü boruda kilitlenme önlenir. Her plan sırayla işlenir; kalıcı ham plan önbelleği eklenmez. Batch başına 1024 metin, çerçeve başına 16 MiB, özel kısaltmalarda 10000 kayıt; özellik sorgusunda 4096 skaler sınırı vardır. Bunlar deney arayüzünün sınırlarıdır, kararlı API'ye yeni sınır eklenmemiştir.

Python köprüsü native planı Context/Unit nesnelerine çevirir. A1, fiziksel yol tercihinin JSON'u, sonuç nesneleri/tip/metin köprüsü ve referans doğrulayıcı Python'da kalır. Bu yüzden native RSS tam tokenizer RSS'i değildir.
