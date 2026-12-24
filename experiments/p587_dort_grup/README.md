# P587 · Dört grupta aday ve bağlam denetimi

`BASLAT.cmd` iki kolu tek koşuda yerel CPU üzerinde karşılaştırır. Başlangıç P586 bağlam koludur. 22.164 doğru kabulün, 27 engellemenin, 489 tarihsel eşleşmenin, P585'in 19 kazanımının ve P586'nın beş düzeltmesinin korunması denetlenir. Bu listeler kesişir.

## Gruplar

P586'nın 245 yanlış kabulünden 147'sinde kaynak adayı var. Bunlar 139 cümleye yayılıyor. 75'i DEV ve 72'si P225 kaydı. A1'de kaynak adayı bulunmayan 98 kayıt ayrı tabloda tutulur ve yanlış kabul toplamında kalır.

| Kayıtlı grup | Konum | Aday |
|---|---:|---:|
| İlk sırayı paylaşanlar | 94 | 638 |
| Kaynak adayı geride kalanlar | 44 | 258 |
| Eski ortak kimlik kayıtları | 2 | 16 |
| Önceki alternatifler | 7 | 37 |
| Toplam | 147 | 949 |

“Ne alaka” ikinci gruptadır. P586 zamir seçti, P225 zarf bekliyor. Tepki kalıbı, önceki yargı, karşıtlık bağlacı ve sağdaki zarf-fiil birlikte değerlendirilir. P586'da düzeltilen “her ne kadar” ve “ne … ne de” örnekleri ayrıca izlenir.

Aday yollarına göre aynı 147 konumun 126'sında tek ve farklı bir dizi, 12'sinde P586 ile ortak dizi, dokuzunda birden fazla kaynak yolu var. Bu gruplar önceki tablodaki sayılara eklenmez. Tekil aday bulunması kazanım garantisi vermez. Tür ile token dizisi ayrı tutulur. Aynı diziyi üreten öneri değişiklik sayılmaz.

## Yöntem

P578'deki 23.708 kabul biriminde 73.014 aday değerlendirilir. Adres, hedef grubu ve etiket karar işlevine girmez. Önceki müdahaleler ve bitişik ikileme kontrolleri sabit tutulur. Adaylar kök, tür, ekler, tamlama, sayı, hâl, yüklem ve kalıp ilişkileri üzerinden incelenir. Eşit destekte ya da tekil ve farklı bir yol bulunamadığında P586 seçimi korunur.

- **Yerel kol** kabul edilmiş komşulardan tek aday için güçlü destek ister.
- **Ek ipucu kolu** daha zayıf desteği de sınar. BPE'ye dönen komşunun kayıtlı adayı ipucu sağlayabilir. Söz konusu komşunun rotası değişmez. P585'in bağlam kuralları da ek adayla yeni destek sağlıyorsa kullanılır. Kol farkı, destek koşulu ve komşu bilgisinin toplam etkisidir.

İki kol aynı sabit bağlamdan başlar. Kararlar kapatıldıktan sonra 28.450 kaynak konumu karşılaştırılır. 23.706 kabul birimi tam hizalıdır. Diğer iki motor biriminde değişiklik olursa ayrıca bildirilir. Hedef dışı değişimler, farklı yanlışlar, kayıplar ve kaynak inceleme işaretleri raporda ayrı görünür. İşaretler kaynak etiketlerini değiştirmez.

## Çıktılar

Başlangıçta P21 kilidi, önceki makbuzlar ve yapay sınamalar denetlenir. `status.json` son aşamayı gösterir. Koşu başladığında `runs/<koşu>/run.log` oluşur. Kesintiden sonra aynı başlatıcı kapatılmış ve doğrulanmış karar izleri varsa ölçümden devam eder. Tamamlanmış koşu yeniden açıldığında makbuzlar doğrulanır.

`SONUC.md` kol karşılaştırmasını gösterir. Koşu klasöründe `inceleme_147.tsv`, `adaylar_949.tsv`, `ne_alaka.tsv`, `a1_eksik_98.tsv`, `kaynak_inceleme.tsv`, `degisimler.tsv`, `kayiplar.tsv` ve koruma listeleri bulunur. `sonuclar.json` sayımları, `receipt.json` çıktı özetlerini içerir.

Bu koşu daha önce görülen DEV ve P225 üzerinde geliştirme ve regresyon denetimidir. Kapalı TEST kullanılmaz. Eğitim, kalibrasyon, P21 veya yayın değişikliği yapılmaz.
