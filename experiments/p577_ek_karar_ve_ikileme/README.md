# P577 · Ek kararlar ve ikileme kontrolü

Bu klasördeki **BASLAT.cmd** dosyasına çift tıklayın. İki ayrı kopya tek koşuda karşılaştırılır. Yerel Python 3.11 ortamı ve CPU kullanılır. Yeni eğitim, kalibrasyon, eşik araması veya yayın yapılmaz.

## Deney planı

P576 yapısal kolu 22.049 doğru, 360 yanlış kabul ve 4.634 BPE dönüşü verdi. Geniş kolun farklı karar verdiği 11 konumu iki grupta inceleyeceğiz.

| Grup | Kaydedilmiş kapsam | Deneydeki görev |
|---|---|---|
| Ana kol | Bu, şekeri, hızı, Yeni, Böyle, ister, kötü | İkileme dışındaki ek bağlam kurallarını uygula |
| İkileme kontrolü | İki “sık sık” öbeğinde dört sözcük | Sadece ikileme önerilerini ayrı kopyada ölç |
| Ek kontrol | P569'daki üç başka “sık sık” öbeğinde altı sözcük | İkileme kontrolünün 11 konumun dışına taşmasını denetle |

Her iki kopyanın başlangıcı P576 yapısal koludur. Kararlar için P576 ile aynı ham bağlam kullanılır. Bir değişiklik başka bir konuma ipucu olamaz. İki kopyanın değişimleri birleştirildiğinde P576 geniş kolunun kararlarıyla eşleşmesi gerekir. İkileme kontrolü ana kolun doğru, yanlış veya kayıp sayılarına eklenmez.

## Yöntem

1. P21 kilidi, P576 hazırlık ve çıktı makbuzları ile P569 kaynak dosyasının özeti doğrulanır. P576'da kalan 411 aday çifti aynı aday motoru ve bağlamla yeniden doğrulanır. Yapısal kolun altı seçimi korunur. Bekleyen 405 çift içinde aynı token kimliklerini paylaşan 89 çift ayrıca korunur.
2. Kural, bitişik iki sözcüğün Türkçeye göre küçük harfle yazılmış biçimleri aynı olduğunda eksiz sıfat ve zarf arasındaki ek öneriyi ayırır. P576'nın iki parçanın birlikte değişmesi koşulu geçerlidir. Karar sırasında sorgulanan sözcükler, hedef adresleri veya doğru etiketler için liste kullanılmaz.
3. 2.497 cümledeki her kopyanın kimlikleri özgün metne geri çözülür. Kararlar kapatıldıktan sonra DEV ve P225 için 28.450 kaynak konumu okunur. Günlükteki 28.065 sayısı motorun işlediği konumları gösterir.
4. 22.049 doğru, 27 engel ve 489 tarihsel eşleşme aynı adreste durum, seçilen çözümleme ve token kimlikleriyle denetlenir. Tarihsel grubun 484'ü doğru kabul, beşi BPE'dir. Önceki 28 kazanım, önlenen beş kayıp, 248 diğer uyuşmazlık ve 98 aday eksikliği de izlenir. Gruplar örtüşür.
5. P569'daki on “sık” konumunun kaynak türü, beş öbeğin görevi ve bağlandığı sözcük ayrı verilir. İki öbekteki dört odak konumu 11 hedefin içindedir. Diğer altı konum ek kontroldür. Kaynak etiketleri değiştirilmez.

## Sonuçları okuma

**SONUC.md** ana sonuçları, **status.json** koşu durumunu gösterir. Günlük ve ayrıntılar `runs/<koşu>/` klasöründedir.

- `inceleme_11.tsv`, `yedi_ek.tsv` ve `ikileme_4.tsv` hedef kararları gösterir.
- `sik_sik_10.tsv` ve `obekler_5.tsv` sözcükleri ve öbekleri ayrı sayar.
- `kararlar.tsv.gz`, `degisimler.tsv`, `kayiplar.tsv` ve koruma tabloları her iki kopyayı içerir. Ana sonuç için `ek_effect`, ayrı kontrol için `ikileme_effect` sütununu okuyun.
- `COMPLETE` koşunun tamamlandığını gösterir. Ana kolun korumaları ve yedi hedefteki kazanımı raporda ayrıca değerlendirilir.

Kesinti olursa aynı başlatıcı kayıtlı izleri denetleyerek devam eder. Tam sonuç makbuzu varsa deney tekrarlanmaz. Bunlar önceden incelenmiş geliştirme ve regresyon örnekleridir. Kapalı TEST açılmaz. P21, P571, ana README ve yayın paketi korunur.
