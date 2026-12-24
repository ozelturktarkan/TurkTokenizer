# P589 · Dört grupta 81 konum

[BASLAT.cmd](BASLAT.cmd) iki karşılaştırma kolunu aynı yerel CPU koşusunda değerlendirir. P588 özel ad kolunda 22.205 doğru kabul, 204 yanlış kabul ve 4.634 BPE dönüşü var. Bu koşu kural geliştirme denetimidir. DEV ve P225 daha önce incelendi.

## Kapsam

79 cümlede 49 DEV ve 32 P225 konumu incelenir. Gruplar, P588 seçimiyle kaynak adayının **kök türleri** karşılaştırılarak ölçüm aşamasında oluşturulur.

| Grup | Konum | Aday |
|---|---:|---:|
| Ad ve ad | 31 | 293 |
| Fiil ve fiil | 13 | 132 |
| Ad ve başka tür | 26 | 111 |
| Diğer | 11 | 38 |
| Toplam | 81 | 574 |

Kalan 123 yanlış kabul, 98 A1 eksiği, 12 ortak kimlik dizisi, dokuz çoklu yol ve dört ikileme olarak ayrı izlenir. Önceden kaynak incelemesine ayrılmış 13 kayıt 81 hedefe dahildir. “4045 sayılı yasa ile getirilen” için seçim ve kaynak karşılaştırması ayrıca yazılır. İnceleme işaretleri etiketi ve puanı değiştirmez.

## Kararlar

P588 özel ad kolu kapalı P587 ve P588 izlerinden kurulur. P578 havuzundaki 23.708 kabul biriminin 73.014 adayı kontrol edilir. 81 adres, kaynak etiketleri ve koruma listeleri kural girdisi değildir. Bir sözcüğün hangi ölçüm grubunda olduğunu bilmeden, mevcut seçim ve rakibinin kök türlerine göre destek aranır.

- İyelikli adlarda tamlayan, sayı, dış hâl, öbek sınırı ve yüklem incelenir.
- Fiil yollarında yan cümle ile adlaşmış çoğul okuma karşılaştırılır.
- Ad ve başka bir tür yarıştığında adlaşma, tamlama ve eylem adı destekleri aranır.
- Diğer adaylarda derece öbekleri, belirleyici ve fiil nitelemesi sınanır.

**Dar kol** yalnız güçlü yerel kanıta dayanır. **Geniş kol** daha zayıf kanıtları ve BPE'ye dönen komşuların kayıtlı adaylarını da kullanır. İki değişikliğin tek başına etkisi bu karşılaştırmayla belirlenemez. BPE rotaları sabittir. Birden fazla rakip destek alırsa, adayın tek yolu yoksa veya aynı kimlik dizisi başka adayda da varsa seçim korunur. P587 ve P588 müdahaleleri ile önceki koruma kararları sabit kalır.

## Denetim

Başlatıcı önce P21 kilidini, hazırlık dosyalarını ve önceki makbuzları kontrol eder. Önceki sınamalarla yeni yapay karşıt örnekleri çalıştırır. Her kolda ham metne geri dönüş doğrulanır. Kararlar kaydedilip özetleri alındıktan sonra 28.450 kaynak konumu ölçülür. İki hizasız kabul birimi ayrı izlenir.

22.205 doğru, 41 P587 kazanımı, P588'deki “Çiller ile Kutan arasında” düzeltmesi, 27 engelleme ve 489 tarihsel eşleşme için durum, seçim ve token kimlikleri karşılaştırılır. Koruma grupları kesişir. Hedef dışı kazanım ve kayıplar, farklı yanlışa geçiş ve diğer değişimler rapora girer. Koruma bozulursa sonuç incelemeye ayrılır. Hiçbir kol üretime aktarılmaz.

## Dosyalar

- [status.json](status.json) son aşamayı, [SONUC.md](SONUC.md) tamamlanmış karşılaştırmayı gösterir.
- Koşu başlayınca runs klasöründe ayrı bir dizin açılır. run.log günlüğü, sonuclar.json sayımları ve receipt.json çıktı özetlerini içerir.
- inceleme_81.tsv, adaylar_574.tsv, gruplar.tsv, kaynak_inceleme_13.tsv, yasa_ile.tsv, degisimler.tsv ve kayiplar.tsv ayrıntıları gösterir. kararlar.tsv.gz tam karşılaştırmayı içerir.

Kesintide aynı başlatıcı doğrulanmış karar izleri varsa ölçümden devam eder. Koşu tamamlanmışsa kayıtlı çıktıların bütünlüğünü doğrular. Eğitim, kalibrasyon, kapalı TEST, sözlük veya yayın değişikliği yapılmaz.
