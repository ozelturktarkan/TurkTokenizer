# P76 ikili protokol v1

P75'in 1–19 komutları aynı biçimde korunur. Başlangıç başlığı P76A23v1, ardından U64 RSS/özel bellek/tepe RSS gelir. Komut 7 bellek; 0xffffffff son bellek ve çıkış. Tamsayılar little endian; metinler U32 UTF-8 bayt uzunluğu ve baytlardır. Süreç argümanları: P71 ağırlıkları, P73 frekans dizini, P74 codec dizini, P76 sözlük dizini.

## A1 komutları

- 20: U32 tablo türü, U32 sorgu sayısı (en fazla 128), anahtar metinleri. Türler: 0 lex_entries, 1 lex_by_stem, 2 lex_seed_index, 3 replay_lexemes, 4 name_readings, 5 bound_seeds. Her yanıt U32 var/yok; varsa 4 için JSON metni, diğerleri için U32 kayıt sayısı ve Lexeme dizisi.
- 21: U32 sorgu sayısı (en fazla 32), her sorgu için hedef sözcük, ham sözcük, U32 kesme konumu (yoksa 0xffffffff). Her yanıt: bağlı kökler eklenmeden önceki kök sayısı, toplam kayıt sayısı, her kayıt için Lexeme ve U32 kabul bayrağı. Kabul bayrağı grammar_p11._entry_allowed sonucudur. Normalleştirme ve hatalı kesme/alfabetik girdi kontrolü bu komutun dışındadır.
- 22: U32 kayıt sayısı (en fazla 128), Lexeme kayıtları. Her kayıt için sıralanmış seed_variants kümesinin eleman sayısı ve metinleri. Bu yardımcı fonksiyonun eşitliği ayrıca sınanır; çalışma zamanı mevcut sabit seed_index'i okur.

Lexeme biçimi: id, lemma, stem, pos, pronunciation, secondary metinleri; U32 source_line; U32 öznitelik sayısı; sıralı öznitelik metinleri. Python köprüsü attrs alanını frozenset olarak yeniden kurar. Sıralama kararı veya sözlük varsayımı Python'da yeniden hesaplanmaz; referans hesapları yalnız karşılaştırma içindir.

## Sabit veri

lexemes.bin: 8 bayt P76LEX1 ve NUL; U64 kayıt sayısı; her kayıt için U64 mutlak ofset; ofsette U32 uzunluk ve Lexeme baytları. Bütün Lexeme alanları eşit olan değerler tekilleştirilir; yalnız ID'ye bakılarak tekilleştirme yapılmaz.

Diğer dosyalar değişmemiş P73 Table biçimindedir: P73TAB1 ve NUL; U64 kayıt sayısı; U64 mutlak ofset dizisi; sıralanmış UTF-8 anahtar ve payload çerçeveleri. Referans payload'ı U32 adet ve Lexeme ofset dizisindeki U32 indekslerden oluşur. Bound payload'ın başında kaynak sözlükteki U32 sıra numarası vardır. Name payload'ın başında ROOT_NAME=1 / INFLECTED_TITLE=2, ardından bütün özgün alanları ve anahtar sırasını koruyan JSON çerçevesi vardır.

seed_index sorguları hedef sözcüğün Unicode karakter sınırındaki önekleri boyunca yürür. Aynı ID son görülen değerini korur; sonuç azalan kök karakter uzunluğu ve artan ID sırasındadır. Bağlı kökler normal köklerden sonra, kaynak bound_seeds sözlüğü sırasıyla eklenir. Bu sıra arama bütçeleri açısından sözleşmenin parçasıdır.

## Kapsam

Büyük tablolar salt okunur dosyadan küçük aramalarla okunur; native SQLite, pickle, mmap veya tüm sözlük önbelleği yoktur. A3 ağırlıkları tam 4 MiB olarak aynı süreçtedir. Ad okuması JSON alanlarının Python sonuç nesnesine çevrilmesi, A1 geçiş/DFS/projeksiyon/replay ve diğer sonuç/tercih serileştirmeleri hâlâ Python'dadır. Köprüde Map/Sequence iterasyonu referans nesnesine bağlıdır; bağımsız üretim API'si değildir. Tam tokenizer için <10 MiB başarısı iddia edilmez.

protocol-v1.json kaynak/veri/test özetlerini ve model kimliklerini dondurur. Günlük ve sonuçlar ayrı dosyalara yazılır. P21 kaynak/kilit/model/ID/kural/ham sınırlar değişmez; kapalı TEST açılmaz.