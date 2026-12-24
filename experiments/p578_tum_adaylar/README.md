# P578 · Tüm adayların bağlamla karşılaştırılması

**BASLAT.cmd** dosyasına çift tıklayın. İki karşılaştırma kolu tek koşuda, yerel CPU üzerinde çalışır. P577 ana kolu başlangıçta 22.056 doğru, 353 yanlış kabul ve 4.634 BPE dönüşü içerir.

## Hangi örnekler inceleniyor?

P577'de 248 yanlış kabulün kaynak çözümlemesi P21 adayları arasında bulunuyordu. 246 konumda önceki kurallar karşı aday önermedi. “Notları” ve “yok” örneklerinde önerilen karşı aday da kaynakla uyuşmadı. Dört grup, seçimin kaynakla ilk farklılaştığı alana göre birbirini dışlar.

| Öncelik | İlk fark | Konum |
|---|---|---:|
| 1 | Kök | 70 |
| 2 | Kök türü | 98 |
| 3 | Son sözcük türü | 21 |
| 4 | Ek zinciri | 59 |

İlk fark sınıflaması hata nedenini kesinleştirmez. Önceki 42 alternatiften kalan yedi konum ve A1'de doğru adayı olmayan 98 konum ayrı izlenir.

## Nasıl çalışır?

1. P21 kilidi ve P571–P577 kayıtları denetlenir. İki kol aynı P577 ana seçimlerini ve aynı komşu bağlamını kullanır. Bir öneri başka bir kararın girdisine dönüşmez.
2. Kayıtlı 2.497 cümlede morfolojik kabul alan birimlerin tüm adayları yeniden doğrulanır. Tekrarlanan yüzeyler önbellekten alınır. P21 fiziksel sıra özeti, anahtar kümesi ve özgün metne geri çözüm denetlenir. Aynı anahtarın birden fazla fiziksel yolu varsa tüm farklı kimlik dizileri kaydedilir. BPE dönüşleri yeniden açılmaz.
3. Her aday için kişi uyumu, tamlayan, hâl, niteleyici, soru, fiilimsi ve yüklem bağları gibi yerel ipuçları aranır. Kaynak etiketleri, 248 hedefin adresleri ve koruma üyelikleri karar kuralına verilmez. P21 doğal TRAIN sıklığı inceleme tablosundadır. Eşitliği bozmak için kullanılmaz.
4. Kanıt düzeyleri 0 (destek yok), 1 (zayıf), 2 (yerel destek) ve 3 (birlikte görülen güçlü ipuçları) olarak ayrılır. Bunlar olasılık değildir. Dar kolda tek liderin 3, ikinci sıranın en fazla 1 alması gerekir. Geniş kolda tek liderin en az 2 alması yeterlidir. İki kol bağımsız kopyalarda çalışır. Kazanımlar toplanmaz.
5. Yalnızca tek bir kodlanabilir diziye sahip ve tabanın fiziksel yollarından farklı olan rakip seçilebilir. Eşitlikte seçim korunur. Önceki gölge seçimler ile yan yana tekrarlanan sözcükler sabit tutulur. Bu yüzden önceki 35 kazanımın korunması tasarım gereğidir.
6. Karar izleri kapandıktan sonra 28.450 DEV ve P225 kaynak konumunda taban ve iki kol karşılaştırılır. 22.056 doğru, 27 engel, 489 tarihsel konum (484 doğru kabul, beş BPE) aynı adreste çözümleme ve kimlikleriyle denetlenir. Bu gruplar örtüşür. Hedef dışı değişim, farklı yanlış, belirsiz veya bölünmüş sonuç değişimi ve bire bir eşleşmeyen motor birimleri de izlenir.

## Kayıtlar

- `status.json` ilerlemeyi, `SONUC.md` özeti gösterir. Günlük `runs/<koşu>/run.log` içindedir.
- `inceleme_248.tsv` konum başına bir satır, `adaylar_248.tsv.gz` her kanonik okuma için bir satır verir. Eşitlikler aynı sırayı alır. `ref_same_ids` kaynak adayının tabanla ortak bir kimlik dizisine sahip olduğunu gösterir.
- `gruplar.tsv` dört grubun sıralama ve kazanım sayılarını verir. `kararlar.tsv.gz` bütün kaynak kararlarını, `degisimler.tsv` ve `kayiplar.tsv` kollardan herhangi birinde değişen veya kaybedilen kararları içerir. `dar_effect` ile `genis_effect` ayrı okunur.
- `koruma_22056.tsv.gz`, `engel_27.tsv`, `tarihsel_489.tsv`, `onceki_35.tsv`, `sik_sik_10.tsv`, `kalan_7.tsv` ve `aday_eksik_98.tsv` ilgili kontrol tablolarıdır.
- Kesinti halinde aynı başlatıcı tamamlanan 100 cümlelik bölümlerin makbuzlarını doğrular. Kapanmış izler ve tamamlanmış koşu yeniden üretilmez. `COMPLETE` işlemin tamamlandığını gösterir. Her kolun koruma sonucu ayrıca okunmalıdır.

Kural tasarımında bu geliştirme örnekleri incelendi. Deney aday karşılaştırması ve regresyon denetimidir. Yeni model eğitimi, A2 kalibrasyonu, etiket düzeltmesi, kapalı TEST kullanımı veya üretim seçimi yapılmaz. Yeni sıralama üretime alınmadan önce ona özgü A2 değerlendirmesi gerekir.
