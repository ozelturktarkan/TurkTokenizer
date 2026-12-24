# P588 · “İle” için özel ad ve öbek uyumu

[BASLAT.cmd](BASLAT.cmd) iki kolu tek yerel CPU koşusunda karşılaştırır. Başlangıç P587 ek ipucu koludur. P586 bağlam ve P587 yerel seçimleri karşılaştırma için saklanır. Deney 104 cümledeki 109 “ile” konumunu kapsar. 80 konum DEV, 29 konum P225 kaynağından gelir.

| Başlangıç | Doğru kabul | Yanlış kabul | BPE |
|---|---:|---:|---:|
| 109 “ile” | 104 | 2 | 3 |
| 28.450 kaynak konumu | 22.204 | 205 | 4.634 |

## Yöntem

P587'nin sabit komşuları ve P578'in fiziksel adayları kullanılır. 106 kabulün 424 adayı denetlenir. Üç BPE dönüşünde rota ve token dizisi korunur. Karar işlevine veri kümesi, cümle adresi, kaynak etiketi veya koruma listesi verilmez. Yalnızca P586'da ilgeçken P587'de bağlaca geçen ve kabul edilmemiş bir komşu adayına dayanan “X ile Y arasında / arasındaki” seçimleri geri alınabilir. Geri dönüş için P586 yolunun tekil olması ve aynı token dizisinin başka bir adayla paylaşılmaması gerekir.

- **Özel ad** kolu, iki uç özel ad gibi göründüğünde yalnız bir uçtaki çoğul ad ipucunu kuşkulu sayar. Bu ipucunu BPE'ye dönen bir komşu sağladıysa P586 seçimine döner.
- **Özel ad ve öbek uyumu** kolu aynı denetime ek olarak “ara” köklü başın iyelik ve bulunma eklerini, iki ucun çoğul, iyelik ve hâl eklerini karşılaştırır. Destek yetersizse P586 seçimine döner. Bu, iki adın her zaman aynı sayıda olması gerektiği yönünde bir dilbilgisi kuralı değildir.

“Çiller ile Kutan arasında” eski kayıp, “akşam ile yatsı arasında” karşıt kazanımdır. “Duncan ile Egg'in” de korunacak iki “ile” kazanımının içindedir. “4045 sayılı yasa ile getirilen” edilgen sıfat-fiil bağlamında ayrı izlenir. Bu ikinci uyuşmazlık için zorunlu tür değişikliği yapılmaz. Kaynakla uyuşmazlıklar hata sayımında kalır.

## Ölçüm ve denetimler

Önce P21 kilidi, kayıtlı model kimlikleri, P587 çalışma makbuzu ve yapay karşıt örnekler doğrulanır. Her iki kolun token dizilerinden ham metne dönüşü sınanır. Kararlar kaydedildikten sonra 28.450 konumun tamamı kaynakla karşılaştırılır. 23.708 kabul biriminden tam hizalanmamış ikisi ayrıca izlenir.

Hedef, önceki tek kaybı P586 ile aynı seçim ve token kimlikleriyle geri kazanmak ve hiçbir korumayı bozmamaktır. 41 kazanım, 22.204 doğru kabul, 27 yanlış engelleme ve 489 tarihsel eşleşme tek tek karşılaştırılır. “Ne alaka”, 98 A1 eksiği, 104 doğru “ile”, iki yeni “ile” kazanımı ve üç BPE dönüşü ayrıca raporlanır. Bu gruplar kesişir. Her iki kol da kalıcı olarak uygulanmadan ölçülür.

## Dosyalar

- [status.json](status.json) son aşamayı, [SONUC.md](SONUC.md) tamamlanınca iki kolun karşılaştırmasını gösterir.
- Koşu klasörü runs altında oluşturulur. run.log günlüğü, sonuclar.json sayımları ve receipt.json çıktı özetlerini içerir.
- inceleme_109.tsv, adaylar_424.tsv, eski_kayip.tsv, diger_uyusmazlik.tsv, aralik_2.tsv, degisimler.tsv ve kayiplar.tsv örneklerin denetimine ayrılır. kararlar.tsv.gz tüm karşılaştırmayı içerir.

Kesinti olursa aynı başlatıcı doğrulanmış karar izleri mevcutsa ölçümden devam eder. Tamamlanmış koşuda kayıtları doğrular. DEV ve P225 geliştirme ve regresyon verisidir. Eğitim, kalibrasyon, kapalı TEST, P21 veya yayın değişikliği yoktur.
