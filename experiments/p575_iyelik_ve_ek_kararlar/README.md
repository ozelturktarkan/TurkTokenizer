# P575 · İyelik kolu ve 12 ek karar

**BASLAT.cmd** bu klasörün yerel başlatıcısıdır. Kullanıcı çalıştırır. Eğitim, kalibrasyon, ağ erişimi veya yayın işlemi içermez.

## Karşılaştırma

P574 iyelik kolu başlangıçtır. DEV ve P225 üzerinde 22.036 doğru kabul, 373 yanlış kabul vardır. P574 ortak kolunun bundan ayrıldığı 12 konumun yedisinde kaynakla uyum sağlanmış, beşinde önceki doğru kaybedilmiştir. Bu sayılar P574 kayıtlarına aittir.

| Kol | Kapsam |
|---|---|
| Temkinli | Gösterme zamiri, aralıkta paralel iyelik ve hareket yüklemine bağlı yönelme kanıtı |
| Ek bağlam | Temkinli koşullara ek olarak aynı çekime sahip tekrarlanan eylem adları ve etken zaman yan cümleleri |

Tek koşu iki yaklaşımı aynı veride sınar. Aralık bildiren yapıda iki taraftaki aynı kök tek başına yetmez. Edilgen çatı ve sıfat yüklemi olasılığı zarf önerisini durdurur. Bunlar P574'te incelenmiş örneklerden hareketle oluşturulan hipotezlerdir.

## Denetim

1. P21 kilidi ve P574 makbuzları doğrulanır. Kayıtlı 2.497 cümlede iyelik ve ortak kolun yolları yeniden kurulur. Kural yalnız fiziksel adaylar ve komşu yollarla çalışır. Önceki çalışmada alternatif önerilmeyen konumlara yeni aday eklenmez.
2. İki kolda seçilen fiziksel yolların P21 kimlikleri, metin sınırları ve geri çözümü doğrulanır. Aynı kimlikleri paylaşan farklı anahtarlar seçilmedikçe korunur. Kararlar etiketler okunmadan kaydedilir.
3. 28.450 kaynak konumu puanlanır. İyelik kolundaki doğru kabuller, 27 engel ve 489 tarihsel konum, yol ve kimlikleriyle kontrol edilir. 489 içinde 484 doğru kabul ve beş BPE vardır. 15 iyelik kazanımı, önceki 46 kazanım, geri alınmış 42 doğru ve 98 aday eksiği ayrıca izlenir.
4. Yedi fırsattan kazanılanlar ve önlenen beş kayıp ayrı raporlanır. Önlenen kayıp toplam doğruya tekrar eklenmez. Önceki 42 alternatif içindeki toplam doğru sayısı da verilir.

## Çıktılar

`status.json` ve `SONUC.md` güncel durumu gösterir. `runs/<koşu>/` altında `run.log`, `inceleme_12.tsv`, `yedi_kazanim.tsv`, `bes_kayip.tsv`, `degisimler.tsv`, koruma tabloları ve tam karar dökümü bulunur. Tamamlanmış karar kaydı varsa aynı başlatıcı ölçümden devam eder. Tam çıktı makbuzu varsa yeniden deney yapmaz.

COMPLETE çalışmanın tamamlandığını bildirir. Koruma durumu her kol için ayrıca değerlendirilir. Sonuçlar geliştirme ve regresyon ölçümüdür. P571 motoruna, P21 kararlı seçimine ve GitHub ön sürümüne uygulanmaz.
