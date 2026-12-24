# P584 · İlk sırayı paylaşan iki aday

`BASLAT.cmd` dosyasını çalıştırın. Yerel Python ortamı ve arşivler kullanılır. Ağ erişimi, yeni eğitim, A2 kalibrasyonu veya yayın işlemi yoktur. Başlatıcı önce makbuzları, P21 kilidini ve yapay karşıt örnekleri denetler.

## Karşılaştırma

P583 bağlam kolundaki 297 yanlış kabulün 144'ünde kaynak çözümlemesi ilk sırayı başka adaylarla paylaşıyor. 50 cümleye yayılan 52 ikili eşitlik hedef, kalan 92 konum kontroldür. İlk fark 23 konumda kök, 16 konumda kök türü, 12 konumda ek zinciri ve bir konumda son türdür.

- İki “şimdi” konumunda bitişik ikileme kilidi korunur. “Düzenli”de kaynak ve mevcut seçim aynı fiziksel yolu verir. Diğer 49 konumda farklı bir kaynak yolu var. Bu sayı bir kazanım tahmini değildir.
- Kurallar 52 adresi veya kaynak etiketini görmeden P582 izlerinde tam iki lideri olan 6.299 konumda çalışır. Bunların 5.895'i doğru, 94'ü yanlış, 310'u belirsizdir. “Baskın”, “indirdiğin” ve “düzenli”de mevcut yol iki liderin dışındadır. Her aday ve mevcut seçim aynı P583 komşularıyla değerlendirilir. Öneriler birbirini beslemez.
- Dar kol, güçlü tek desteğin karşısında diğer lider ve taban destek almıyorsa değişiklik önerir. Geniş kol diğer lideri ve tabanı geçen zayıf desteği de kabul eder. Önceki teklifler, kilitler, değişen temel puanlar, yeni eşitlikler ve belirsiz fiziksel yollar korunur. Aynı kimlik dizisine geçiş kazanım sayılmaz.
- P578 adayları, P582 eşitlikleri ve P583 bağlam sonuçları yerel makbuzlarla doğrulanır. İki kolun metni eksiksiz geri çözdüğü denetlenir. Karar izi kapandıktan sonra 28.450 konumun kaynak karşılaştırması yapılır. 22.112 doğru, 27 engel ve 489 tarihsel eşleşme konum, durum, seçim ve kimlik dizisiyle izlenir. 92 kontrol, son 12 kazanım ve önlenen 15 kayıp ayrıca raporlanır.
- Bu bir DEV ve P225 geliştirme karşılaştırmasıdır. Daha önce incelenen örneklerden türetilen kuralların bağımsız genelleme başarısı bu koşudan çıkarılamaz. Kapalı TEST kullanılmaz. Üretim motoru değişmez.

## Dosyalar

`status.json` son durumu, `SONUC.md` tamamlanan karşılaştırmayı gösterir. Koşu başlatılınca `runs/<koşu>/run.log` oluşur. Kesintiden sonra aynı başlatıcı geçerli iz makbuzu varsa ölçümden devam eder. Tamamlanmış koşu yeniden başlatılınca sonuç dosyaları doğrulanır.

Koşu klasöründe `inceleme_52.tsv`, `adaylar_104.tsv`, `tek_farkli_49.tsv`, `kontrol_92.tsv`, `ikili_6299.tsv.gz`, `degisimler.tsv`, `kayiplar.tsv` ve koruma tabloları bulunur. `sonuclar.json` iki kolun sayılarını verir. `receipt.json` kayıtlı çıktıların özetlerini içerir. Kayıp veya beklenmeyen değişim olursa P583 tabanı korunur. Hiçbir kol otomatik olarak uygulanmaz.
