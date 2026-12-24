# P74 doğrulama yürütücüsü — ikili protokol v1

Bu süreç üretim API'si değildir. Bütün sayılar little-endian. U32 uzunluklu çerçeveler UTF-8 metin veya ham bayt taşır. Çıkış başlığı 8 bayt P74A23v1; ardından RSS, özel bellek, tepe RSS için üç U64 gelir.

Argümanlar: P74 bin/a23_codec_v1.exe, P71 data/weights-f32.bin, P73 data klasörü, P74 data klasörü.

P73'ten korunan komutlar: 1 gerçek A3 seçim; 3 zorlanmış puanlarla seçim; 2 A2 karar; 4 frekans kaydı; 5 matematik probu; 6 isupper; 7 bellek; 0xffffffff son bellek ve çıkış. P74 temel testi eski 4/5/6 testlerini yeniden çalıştırmaz.

## Değişen A3 istek alanı

P73'te dışarıdan gelen encodable bool yerine her adayın gerçek parts listesi gönderilir:
U32 parça sayısı; her parçada çerçeveli kind, key, surface. LAYOUT key boş olabilir. Native sorgu bool'u hesaplar. Codec flag kapalıysa false olur.

A3 yanıtının başında her giriş adayı için kodlanabilirlik U32'si vardır. Sonrasında P73'teki bütün puan/karar/evidence alanları aynı sırayla gelir. Python köprüsü kodlanabilirliği özgün codec üzerinde yeniden hesaplayıp karşılaştırır; native kararı kullanır.

## Yeni komutlar

| Komut | İstek | Yanıt |
|---|---|---|
| 8 | U32 adet, her biri çerçeveli ham bayt | Her girdi için U32 adet + U32 global ID dizisi |
| 9 | U32 adet, çerçeveli kind + NUL + key anahtarları | Her anahtar için U32 ID; bulunamadı = 0xffffffff |
| 10 | U32 adet, U32 ID dizisi | Her ID için U32 mevcut, varsa çerçeveli yüzey baytları |
| 11 | U32 adet, U32 ID dizisi | U32 geçerli, geçerliyse çerçeveli çözülmüş baytlar |
| 12 | U32 adet, her biri parts listesi | Her yol için U32 kodlanabilir |
| 13 | Parts listesi, çerçeveli ham UTF-8 | U32 durum: 0 ve ID dizisi; 1 morfoloji vocab miss; 2 roundtrip hatası |
| 14 | Çerçeveli metin, U32 birim sayısı; her birimde start/end/kind U32 | U32 kayıt sayısı; her kayıtta birim indeksi, neden, grup başlangıcı/sonu, morfoloji üye sayısı |
| 15 | U32 adet, Unicode skaler U32'ler | Her skaler için özellik bayrakları U32 + çerçeveli casefold metni |

Komut 14: konumlar ham Unicode kod noktası ofsetleridir; kind 0 diğer, 1 WORD, 2 ABBREVIATION. Neden 0 P20_SINGLE_WORD_BOUNDARY, 1 P20_UNRESOLVED_ORTHOGRAPHIC_GROUP, 2 P20_UNRESOLVED_ABBREVIATION. Komut 15: bayraklar isalpha=1, isalnum=2, isspace=4. Unicode 14.0.0 tabloları kullanılır.

Komut 10, ayrılmış 0..7 ID'lerinin yüzeylerini de envanter testi için okuyabilir. Komut 11 bu ayrılmış ID'leri ve 345127 veya üzerini reddeder. Python'un bool/int ayrımı, yineleyici davranışı ve UTF-8 metin hatası Python giriş köprüsünde korunur; bu Rust protokolüne genel Python nesneleri gönderilmez.

## Dosyalar ve bellek

surfaces.bin: 8 bayt P74SUR1 NUL, U64 count, count+1 U64 mutlak ofset, ardından yüzey baytları. Lookup dosyası P73TAB1 NUL biçimini kullanır: U64 count, count U64 kayıt ofseti; çerçeveli anahtar, çerçeveli U32 ID.

Her sorgu gereken birkaç baytı dosyadan okur. İndeks RAM'e alınmaz, mmap yoktur, codec sorgu önbelleği yoktur. BPE'nin 2048 sabit kuralı Rust salt okunur sabitleridir; her ham parça tam 256 bayt sınırlarında bağımsız birleşir. Heap önceliği ve geçersizleşmiş kenar kontrolleri özgün Python sürümündeki tuple sırasını korur.

Prototip sınırları: genel metin/ham bayt çerçevesi 16 MiB; codec BPE/lookup/encodable batch'i 4096; decode/surface isteği 1 milyon ID; parts/birim sayısı 100000. Bunlar kararlı public tokenizer için yeni sınırlamalar değildir; deney ikili protokolünün sınırlarıdır.

Ham planı oluşturan P19 ve A1 bu aşamada Python tarafındadır. P20 ortografik sınırın Rust'a taşınması P19 segmentasyonunun da taşındığı anlamına gelmez.
