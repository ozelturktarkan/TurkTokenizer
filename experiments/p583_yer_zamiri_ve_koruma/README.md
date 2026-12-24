# P583 · Yer zamiri ve önceki doğrular

Bu klasördeki **BASLAT.cmd** dosyasına çift tıklayın. İki kol aynı yerel CPU koşusunda P582 dar seçimlerinden başlar. P21 kilidi, P581 ve P582 kayıtları doğrulanır. Eğitim, kalibrasyon, kapalı TEST ve yayına aktarım yoktur.

## Deney

P582 dar kolunda 22.100 doğru kabul, 309 yanlış kabul ve 4.634 BPE dönüşü bulunuyor. Geniş kolun farklı karar verdiği 27 konum 21 cümleye ait. Önceki 15 kayıp dokuz cümlede görüldü.

| Önceki dayanaklar | Konum | Cümle | Ek kazanım | Kayıp |
|---|---:|---:|---:|---:|
| Yalnız kazanım görülenler | 10 | 10 | 10 | 0 |
| Yer bildiren sözcükler | 13 | 7 | 2 | 11 |
| Diğer riskler | 4 | 4 | 0 | 4 |

Bu gruplar sonuçların dökümünde kullanılır. Kuralın girdisi P582 dar kolunun sabit komşuları, sözcüğün çözümlemesi ve kayıtlı geniş alternatifidir. Adres, panel, grup ve kaynak etiketi karar girdisine girmez. Bir öneri komşu önerileri etkilemez.

- **Erteleme** kolu yer bildiren 13 konumda P582 dar seçimini korur.
- **Bağlam** kolu yönelme hâlinde soldaki belirleyicili ad öbeğiyle sağdaki hareket fiilini birlikte arar. Bulunma hâlinde sıralama zarf-fiili, tamlayan ve ayrı bir son yüklem arar. Ayrılma hâli veya tek başına fiil komşuluğu yeterli sayılmaz.
- Diğer 14 konuma iki kol aynı denetimi uygular. Kişi uyumu, tamlama, öbek sınırı, niteleme ve yardımcı fiil bağlantıları değerlendirilir. “Taşacak büyüklükde olmasın” gibi örneklerde çözümlenmemiş adın yüzey sonu yardımcı ipucudur. Komşunun yazımı ve token dizisi korunur.

## Ölçüm

Kaydedilmiş P582 kararlarından 13.374 eşitlik, her iki kolda değişen 22 seçim ve yalnız geniş kolda değişen 27 alternatif denetlenir. Öneriler 27 konumla sınırlıdır. İki kolun token kimliklerinden de ham metin geri elde edilmelidir. Karar izi kapandıktan sonra 28.450 DEV ve P225 geliştirme konumu kaynakla karşılaştırılır. Örnekler kural tasarımında görüldü. Bu ölçüm bağımsız genelleme başarısı göstermez.

Tam hedef 12 yeni kazanım ve 15 eski kaybın önlenmesiyle 22.112 doğruya ve 297 yanlış kabule ulaşmaktır. Önlenen kayıplar 22.100 eski doğrunun içindedir. İki kolun sayıları birbirine eklenmez. 27 engel, 489 tarihsel konum (484 doğru ve beş BPE), önceki 79 kazanım, son 22 kazanım ve hedef dışındaki 28.423 konum ayrı denetlenir. Koruma grupları örtüşür.

## Çıktılar

- `status.json` durumu, `SONUC.md` özeti, `runs/<koşu>/run.log` günlüğü gösterir. `COMPLETE` işlemin bittiğini bildirir. Koruma sonucu ve tam hedef raporda ayrıca gösterilir.
- Koşu klasöründe `inceleme_27.tsv`, `ek_kazanim_12.tsv`, `eski_kayip_15.tsv` ve `yer_13.tsv` eski önerileri ve P583 kararlarını içerir. `gruplar.tsv` ve `cumleler.tsv` iki kolu grup ve cümle bazında karşılaştırır.
- `kararlar.tsv.gz` tüm kaynak kayıtlarını gösterir. `degisimler.tsv` ve `kayiplar.tsv` P582 dar koluna göre değişen veya kaybedilen konumları listeler. `dar` ve `genis` P582'ye, `ertele` ve `baglam` P583'e aittir.
- `sonuclar.json` sayımları, `receipt.json` 25 çıktının dosya özetlerini içerir. Kesintide aynı başlatıcı kapatılmış karar izlerini doğrulayarak ölçüme devam eder. Makbuzlu koşu tekrarlanmaz.
