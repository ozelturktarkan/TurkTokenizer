# P419 · Koşu incelemesi

17 Aralık 2026 · Ana TRAIN · Koşu sonucu (yerel kayıt) · [32 varsayımın ayrıntısı](kosu_incelemesi.json) · [16 konumun önceki incelemesi](INCELEME.md) · [Denetim makbuzu](kosu_inceleme_makbuzu.json)

**101 hedefte önceki tamlayan adresleriyle eşleşen koşullu varsayım sayısı 5’ten 22’ye çıktı.** Önceki 5 varsayım korundu. Rakip baş denetimi 7, fiilimsi denetimi 9, iki denetimin birlikte uygulanması 1 ek hedefi açtı. Kapsam dışındaki 7 yeni varsayımda ise iki açık sorun gördük. Otomatik seçim yapılmadı.

## Sayıların anlamı

| Görünüm | Hedefte varsayım | Adres kümesi eşleşti | Engelli | Yerel çift yok | Hedef dışı varsayım |
|---|---:|---:|---:|---:|---:|
| P418 · Önceki | 5 | 5 | 52 | 44 | 3 |
| R · Rakip baş | 12 | 12 | 45 | 44 | 6 |
| F · Fiilimsi | 14 | 14 | 43 | 44 | 4 |
| RF · Birlikte | **22** | **22** | **35** | **44** | **10** |

Önceki taslakta açık tamlayanı bulunan 55 hedefin **22’si (%40)** koşullu varsayıma ulaştı. P418’de bu sayı 5/55 (%9,1) idi. Diğer 33 hedefin 29’unda kapsam engeli sürüyor, 4’ünde yerel çift yok. Önceden açık bağı bulunmayan 46 hedefe yeni varsayım gelmedi. Yinelenen metin ve konumlar tekilleştirildiğinde 98 hedefte yine 22 eşleşme var.

- “Bölümü / bölümü” grubunda 1’den 9’a, “bölümünü” grubunda 4’ten 8’e, “kısmı” grubunda 0’dan 5’e çıkıldı.
- 22 koşullu eşleşmenin her birinde uçların birlikte izin verdiği tek tamlanan anahtarı arşivdeki tercihle uyuştu. K03.1 ve K03.2 bu koşulla etkinleşti. K04.2 ve K05.4 etkinleşmedi.
- **Destekli bağ sayısı 0.** Her eşleşmede en az bir rakip tamlanan okuması var. Bir bağlantıyı varsayarak anahtarları daraltmak o bağlantının doğruluğunu bağımsız olarak kanıtlamaz.
- 196 kayıtlı çiftin hiçbiri silinmedi veya eklenmedi. Bu nedenle P418’deki 50/55 eksiksiz aday kapsamı aynı kaldı. P419 mevcut çiftlerin değerlendirilme biçimini değiştirdi.

## İki denetimin birlikte kazandırdığı hedef

**3.352.6/4 · “Böyle düşünen bankacıların bir bölümü …”** [P392’deki bağlam](../p392_bankacilar_bolumu_kismi_archive/SONUC.md) ile birlikte okunabilir. R, “görüşmelerinin” ve “yaratacağını” rakiplerinin aradaki öbeği atladığını görüyor. F, “bankacıların” için meslek adı, çoğul ve ilgi yolunu koruyor. R tek başına fiilimsi uyarısını, F tek başına çoklu baş uyarısını açık bıraktı. İki koşul birlikte ele alınınca “bankacıların → bölümü” varsayımı kaldı.

Bu örnek ilk 16 konumun dışında. Aynı söz dizimi, 16 örnekteki “Bankacıların bir bölümü” kaydında da var. Başka köklere genelleme için bağımsız bir sınama sayılmaz.

## 101 hedef dışındaki yedi yeni varsayım

Bu bölüm cümlelerin ve kayıtlı anahtarların ajan incelemesidir. Kaynak biçimbilim etiketleri karşılaştırma amaçlıdır. Bu yedi konum için bağımsız insan kararı yoktur.

| Baş adresi | Öbek | Denetim | Bağlam yorumu |
|---|---|---|---|
| 2.1.2004/11 | dizin hizmeti | R | **Yanıltıcı.** “Dizin” yalın ad olarak “hizmeti” ile belirtisiz tamlama kuruyor. Aday çiftinde sol uç “diz + CASE_GEN”e inmiş. |
| 2.1.3413/6 | diskin parlak kaplamasında | RF | Bağlama uygun. “Diskin” ile “kaplamasında” uyumlu. Tamlananın kök türü için iki yol sürüyor. |
| 2.1.3446/6 | diskin parlak kaplamasında | RF | Aynı metin ve sözcük sırası ikinci adreste tekrarlanıyor. Ayrı bir dilsel örnek olarak sayılmamalı. |
| 2.1.4349/13 | mürekkebin üzerine | F | Konum bildiren iyelikli “üzerine” ile uyumlu. Sol kök türü iki adayda farklı. |
| 3.148.7/10 | benim suç duyurusunda | R | **Yanıltıcı.** “Benim” zamiri “bulunmamı” ile birinci kişi uyumu kuruyor. “Suç duyurusu” ayrı bir tamlama. Varsayım “ben”i ad sayarak “duyurusunda”ya bağlıyor. |
| 3.321.36/15 | Yeni Rakı’nın üreticisi | R | Bağlama uygun. Ürün adının sınırı ve “üreticisi”nin türetim yolu ayrıca ele alınmalı. |
| 3.352.6/25 | işlerin rayına gireceğini | RF | **Belirsiz.** “Rayına girmek” kalıbında “işlerin” yan cümlenin öznesi olarak “gireceğini” ile de ilişki kurabiliyor. “Rayına”ya doğrudan iyelik bağı kesinleştirilmemeli. |

Yeni yedi adreste dört bağlama uygun, iki yanıltıcı ve bir belirsiz okuma var. İlk grupta aynı disk cümlesi iki kez geçtiği için yedi adres altı farklı metin ve konum çiftine karşılık geliyor. Bu sayımlardan doğruluk yüzdesi üretmedik.

## Önceki kontroller ve öneri

P418’in 5 varsayımı korundu. Önceki 12 fazla çift ve tüm adaylarında fiilimsi işareti görülen 4 kontrol konumu kapalı kaldı. “Daraltmak için diski” örneğinde “için → diski” yanıltıcı varsayımı sürüyor. P418’den kalan diğer iki hedef dışı varsayım “şeyin değişimini” ve “listesinin altında” idi. Üç yazım önerisi ve 52 eski aday eksikliği ayrı kalıyor.

**P420 önerisi** tamlayanın sözcük türü ile sağdaki fiilimsi başın kişi uyumunu birlikte denetlemek. İlk olarak “benim → bulunmamı” ve “işlerin → gireceğini” için P418’deki uzak aday çiftlerini inceleyelim. Rakip başta fiilimsi varsa aradaki ad öbeği o fiilimsinin tamamlayıcısı olabilir. “Dizin hizmeti” ile “daraltmak için diski” örneklerinde sol taraftaki yalın ad ve ilgeç okumalarını da saklayalım. Bir adayın varlığını tek başına engel yapmadan kararın bu okumalara bağlı olup olmadığını raporlayalım. 22 eşleşmeyi ve önceki kontrol gruplarını birlikte izleyelim. P420 henüz başlatılmadı.

## Doğrulama

[Hazırlık](preparation.json) ve [koşu makbuzuna](runs/20261217T191611886176Z/receipt.json) bağlı 49 kaynak, 10 paket dosyası ve 4 koşu çıktısı doğrulandı. 25 yapay sınamanın kaydı var. [Dosya denetimi](kosu_denetimi.py) P418 ve P419’da aynı 196 çiftin saklandığını ve dört görünümdeki sayımların hedef kayıtlarıyla uyuştuğunu denetler. Deney yeniden çalıştırılmadı. P21, modeller, etiketler ve kapalı TEST değişmedi. Bu sonuçlar geliştirme arşivine aittir.
