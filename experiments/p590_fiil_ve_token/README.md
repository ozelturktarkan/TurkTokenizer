# P590 · 13 fiil konumunda 132 adayın çözümleme ve token dizisi ölçümü

[BASLAT.cmd](BASLAT.cmd) P589 geniş kolunu ve iki yeni koşulu yerel CPU üzerinde tek koşuda karşılaştırır. P589'da 22.224 doğru kabul, 185 yanlış kabul ve 4.634 BPE dönüşü var. Paket yalnız geliştirme amaçlıdır. Eğitim, kalibrasyon, kapalı TEST, P21 ve yayın değişikliği yoktur.

## Konumlar ve kararlar

11 DEV ve iki P225 kaydındaki 13 fiil konumu 132 aday içeriyor. Aynı kimlik dizisini üreten adaylar konum içinde gruplandığında 78 dizi var. 26 dizide birer, 50 dizide ikişer, iki dizide üçer aday var. Yedi konumda kaynak çözümlemesinin dizisini başka bir aday da üretiyor. “Tepesini” ve “alanınızda” altı adayla ayrı karşılaştırma grubundadır. Bu iki konum P589'dan kalan diğer 49 kaydın içindedir.

P589'da “vardıklarını” ve “sandıkları” için bağlam desteği vardı. Dizi paylaşımı seçimi engellemişti. P590 yalnız bu engelin etkisini sınamak üzere P589'un kayıtlı aday desteklerini kullanır. Kaynak etiketleri, hedef adresleri ve koruma listeleri karar işlevine verilmez. Diğer 11 erteleme için de bütün adaylar, kök ve ek farkları, destekler ve fiziksel yollar kaydedilir. Yeni bağlam kuralı eklenmediği için desteği olmayan konumlarda seçim sabit kalır.

- **Dar kol** yalnız güçlü yerel desteği kullanır.
- **Geniş kol** zayıf desteği ve BPE komşularından gelen kayıtlı ipuçlarını da kullanır.

Adayın yalnız bir fiziksel yolu olmalı ve mevcut seçimden farklı bir dizi üretmelidir. Bu diziyi paylaşan tek rakip de aynı kökten, aynı çatı, iyelik, sayı ve dış hâl ile türemelidir. Yalnızca doğrudan adlaşan -DIK ve sıfat-fiil üzerinden sıfır ekle adlaşan -DIK çifti değerlendirilir. Rakip ayrıca destek alırsa iki kol da erteler. Kimlik eşitliği tek başına çözümleme seçtirmez. Adaylar ve kanonik anahtarlar aynen kalır.

## Ölçütler

1. **Morfoloji** kök, kök türü, sıralı ekler, türetim geçişleri ve son türü içeren tam kanonik anahtarı karşılaştırır.
2. **Token dizisi** bütün kimliklerin sırasıyla eşleşmesini ölçer. DEV'de bağımsız dizi etiketi yoktur. Referans anahtarının P578 havuzunda tek bir yolu varsa o dizi kullanılır. Adayı eksik veya çok yollu DEV kayıtlarına tahmini dizi atanmaz. P225'te kaynağın full_ids dizisi kullanılır.

Rapor her iki ölçüte göre doğru, yalnız morfolojisi doğru, yalnız dizisi doğru ve ikisi de yanlış seçimleri ayrı sayar. Aday havuzundaki eşleşmeler ile seçilen 13 çözümlemenin başarısı ayrı gösterilir. Tüm paneldeki ölçümler için her payda ayrıca yazılır. Eski doğru kabul tanımı korunur. Yalnız dizinin eşleşmesi yeni bir morfolojik kazanım sayılmaz.

## Denetim ve dosyalar

Başlangıçta P21 kilidi, P589 ve önceki makbuzlar doğrulanır. İki kolun çıktıları ham metne geri çözülür. Kararlar kaydedildikten sonra 28.450 konum karşılaştırılır. 22.224 doğru kabul, 19 P589 kazanımı, 41 P587 kazanımı, P588 düzeltmesi, 27 engelleme ve 489 tarihsel eşleşme için durum, seçim ve token dizileri karşılaştırılır. İlk 13 konum dışındaki etkiler ve iki hizasız kabul birimi ayrıca izlenir.

- [status.json](status.json) son aşamayı, [SONUC.md](SONUC.md) koşu tamamlandığında sonuçları gösterir.
- runs altında koşuya özel run.log, sonuclar.json, receipt.json, kararlar.tsv.gz ve olcumler.tsv oluşur.
- inceleme_13.tsv, adaylar_132.tsv ve diziler_78.tsv aynı konumları üç düzeyde gösterir. destek_2.tsv, erteleme_11.tsv ve ortak_yol_7.tsv alt grupları gösterir. karsit_2.tsv ve karsit_adaylar_6.tsv ayrı karşılaştırma kayıtlarıdır.

Kesinti sonrası doğrulanmış karar izleri varsa aynı başlatıcı ölçümden devam eder. Tamamlanmış koşu yeniden açıldığında sonuç makbuzu doğrulanır. DEV ve P225 daha önce görüldüğünden sonuçlar bağımsız genelleme ölçümü değildir.
