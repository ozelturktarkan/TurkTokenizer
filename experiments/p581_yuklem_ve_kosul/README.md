# P581 · Koşul eki ve son yüklem

**BASLAT.cmd** dosyasına çift tıklayın. İki kol aynı koşuda yerel CPU üzerinde çalışır. P21 kilidi, P579 bağlam seçimleri ve P580 kayıtları doğrulanır. Eğitim, kalibrasyon, kapalı TEST veya yayın değişikliği yoktur.

## Deney

P579 bağlam kolu 22.070 doğru, 339 yanlış kabul ve 4.634 BPE dönüşü içerir. P580 dar kolunda sekiz kazanım ve iki kayıp vardı. P581, on öneriyi P579 tabanından başlayarak iki ayrı biçimde sınar.

| Kol | Tartışmalı üç öneride karar | Diğer yedi öneride karar |
|---|---|---|
| Erteleme | P579 seçimini koru | P580 dar önerisini uygula |
| Koşul ve yüklem | Ek bağlam yeterliyse P580 dar önerisini uygula | P580 dar önerisini uygula |

“Verir duruma gelmişler”, “söyler hale gelmiş” ve “oluşturur hale gelmişse” için çekimli geniş zaman ve sıfat-fiil adaylarının kökleri ve önceki ek zincirleri karşılaştırılır. Koşul kolu solda ad, sağda yönelme hâlli ad ve koşullu “gel-” fiilinden sonra ayrı bir son yüklem arar. Fiilimsi tek başına yeterli sayılmaz. Araya başka bir çekimli fiil, bağlaç veya çözümlenmemiş birim girerse öneri ertelenir. P580 ile aynı yedi birimlik sağ pencere kullanılır.

“İnsan kaynakları hikayesi” yalnız P580 geniş kolunda değişmiştir. P581 bu konumu ayrı kontrol olarak izler. Kaynak, adres, panel veya önceki başarım bilgisi karar kuralına girmez. Kararlarda P580 önerileri, ham metin ve kaydedilmiş komşu çözümlemeleri kullanılır.

## Ölçüm

- 2.497 cümlede P580'in 1.051 kayıtlı öneri izi okunur. Her iki kolun token dizilerinden özgün metin geri elde edilmelidir. Karar izi kaydedildikten sonra kaynaklarla eşleştirme başlar.
- 28.450 DEV ve P225 geliştirme konumunda tabanın ve iki eski kolun durum, çözümleme ve token kimlikleri karşılaştırılır. On hedef dışındaki 28.440 konumun sabit kalması tasarım gereğidir. Örnekler kural geliştirilirken görülmüştür.
- Tam hedef, sekiz yeni doğruyla 22.078 doğru ve 331 yanlış kabule ulaşırken korumaların tümünü sağlamaktır. İki önlenen kayıp tabanda zaten doğru sayılır. Bu iki karar kazanımlara eklenmez.
- 22.070 eski doğru, 27 engel, 489 tarihsel konum (484 doğru ve beş BPE), önceki 49 kazanım, son 14 kazanım, önlenen dokuz kayıp, 224 karşılaştırma, 98 aday eksikliği, yedi eski alternatif, on ikileme konumu ve aynı kimlikli iki okuma ayrıca denetlenir. Gruplar örtüşür.

## Çıktılar

Durum için `status.json`, ilerleme için `runs/<koşu>/run.log`, sonuçlar için `SONUC.md` dosyasını açın. `COMPLETE` işlemin bittiğini gösterir. Hedefin tutup tutmadığı raporda ayrıca belirtilir.

- `inceleme_10.tsv`, `kazanim_8.tsv` ve `kayip_2.tsv` P580 dar kolundaki başlangıç gruplarını içerir.
- `durum_degisim_3.tsv` koşul, yüklem ve sağ komşu çözümlemelerini gösterir. `insan_kaynaklari.tsv` ayrı kontrolü içerir.
- `kararlar.tsv.gz` tüm konumları, `degisimler.tsv` ve `kayiplar.tsv` P579'a göre iki koldan en az birinde değişenleri ve kayıpları gösterir. `dar` ve `genis` P580'e, `ertele` ve `kosul` P581'e aittir.
- `sonuclar.json` özetleri, `receipt.json` 23 çıktının dosya özetlerini içerir. Kesintide aynı başlatıcı kapatılmış karar izlerini doğrulayarak ölçüme devam eder. Makbuzlu koşu yeniden hesaplanmaz.
