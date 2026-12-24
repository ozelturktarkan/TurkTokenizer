# P576 · Kalan 20 alternatif

Bu klasördeki **BASLAT.cmd** dosyasını kullanıcı çalıştırır. İki karşılaştırma kolu aynı koşuda değerlendirilir. Paket P575'in ek bağlam kopyasını temel alır.

## Deney sorusu

İlk 42 doğrulanmış alternatifin 22'si P575 sonunda kaynakla eşleşti. Kalan 20 konumda 12 kök türü, yedi ek zinciri veya son tür ve bir kök ayrımı var. Başlangıçta 22.043 doğru ve 366 yanlış kabul bulunuyor.

- **Yapısal kol** kişi ve hâl uyumunu, açık ad başını, kipleri ve paralel yüklemleri birlikte değerlendirir.
- **Geniş kol** bu kurallara ikileme, nicelik bildiren aralık, sıralı nesne, yan cümle ve kesmeli ayrılma eki gibi ek ipuçlarını katar. İkilemenin iki parçasını birlikte denetler.

Bu kurallar daha önce görülen bağlamlardan geliştirildi. Hedef sözcüklerin adresleri ve kaynak etiketleri seçim kuralına verilmez. Öneriler P567'den kalan, P574'te doğrulanıp P575'te kaydedilmiş fiziksel yollarla sınırlıdır. Her cümlede öneriler sabit tabandan hesaplanır. Bir değişiklik aynı cümlede başka bir kararın girdisi yapılmaz.

## Ölçüm

1. P21 kilidi, P575 makbuzu ve 2.497 kayıtlı cümlenin ek bağlam çıktıları doğrulanır. 433 aday çiftinin daha önce seçilen 22 yolu korunur. Kalan 411 çiftin tamamı incelenir.
2. 89 çiftte farklı çözümleme anahtarları aynı token kimliklerini paylaşır. Bunların ikisi 20 hedef içindedir. “Gerektirdiği” ve “kaydettiği” okumalarında sağdaki ad başı kaydedilir. Bu iki konumda fiziksel dizi değiştirilmez. 20 hedefin en fazla 18'inde farklı bir token dizisi önerilebilir. Kaynak etiketleri ve kararlı temsil korunur.
3. Karar izleri kapandıktan sonra 28.450 DEV ve P225 kaynak konumu değerlendirilir. Kazanım ve kayıplar aynı adres, seçilen çözümleme, fiziksel kimlikler ve kaynak durumu üzerinden karşılaştırılır. Hedef dışı değişimler ayrıca sayılır.
4. 22.043 doğru, 27 engel, 489 tarihsel konum, 22 önceki kazanım ve P575'te önlenen beş kayıp denetlenir. 489 içinde 484 doğru kabul ve beş BPE vardır. 248 diğer adaylı hata ve 98 aday eksiği ayrı izlenir.

## Kayıtlar

`status.json` ve `SONUC.md` koşu durumunu gösterir. `runs/<koşu>/` içinde `run.log`, `inceleme_20.tsv`, `ayni_kimlik.tsv`, `alternatif_42.tsv`, `degisimler.tsv`, `kayiplar.tsv`, koruma tabloları ve tam karar dökümü yer alır. Kesintide tamamlanmış izler aynı başlatıcıyla doğrulanarak kullanılır. Tam sonuç makbuzu varsa deney tekrarlanmaz.

COMPLETE işlemin bittiğini gösterir. Her kolun koruma sonucu raporda ayrıca belirtilir. Bu bir regresyon denetimidir. Model eğitimi, kalibrasyon, etiket değişikliği veya yayın yapılmaz.
