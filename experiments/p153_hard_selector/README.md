# P153 — Zor TRAIN, belge ayrımı ve modele özel A2

Proje kökündeki **BASLAT.cmd** bu paketi çalıştırır. P145'in yerel CUDA ortamı kullanılır; indirme, API veya kurulum yapılmaz. Eğitim ve deney ajan tarafından çalıştırılmadı. `run.py --check` yalnız sözdizimi, saf politika ve raporlama hesaplarını kontrol eder.

## Sabit deney tarifi

- P152'deki 205745 parametreli cümle bağlamı + tam kanonik zincir mimarisi yeniden kullanılır. Ağırlıklar seed=153 ile yeniden başlatılır; P152'nin eğitim gördüğü checkpoint kullanılmaz. Son katman sıfır başlar.
- P21'in kayıtlı özellik matrisi ve ağırlıkları yalnız **TRAIN / inner_group=0** içinde zor örnek önceliği üretir. Ölçüt doğru referansın skoru eksi en güçlü rakibin skorudur: negatif/çok küçük farklar öne gelir. Sıralama için matris toplamı kullanılır; seçilen her örneğin gerçek P21 skorları yeniden hesaplanır. Sayısal yuvarlama farkı model davranışına taşınmaz.
- 2048 zor örnek havuzundan bağlam sınırlarına uyan 384 örnek; tohumlu 512 normal örnek havuzundan 128 farklı normal örnek seçilir. Normal havuzdan zor örneklerle çakışanlar çıkarılır. Örnek desteği yetersizse deney durur, tarif sessizce değiştirilmez.
- Tek model, **128 adım**, batch=8: her adım 6 zor + 2 normal örnek. FP32, AdamW, öğrenme oranı 0.001, çapraz entropi, gradyan normu üst sınırı 1. Parametre taraması, DEV'e bakarak erken durdurma veya model seçimi yoktur.
- Hedefler, tam kök/türetim/çekim zinciri ve aday listesi P21 önbelleğinden aynen gelir. Zor örnek, mevcut referansla uyuşmayan/düşük marjlı örnektir; yeni insan doğrulaması yapılmış gerçek hata demek değildir. Hata odaklı örnekleme gürültülü etiketleri öne çıkarabilir; etiket değiştirilmez.

## Belge ve içerik ayrımı

A3 eğitimi TRAIN'deki `inner_group=0` belgelerinden gelir. A2, eski CALIB ayrımındaki **24 fit / 17 eşik belgesinde**, yeni A3'ün gerçekten ürettiği kararlarla yeniden eğitilir. Sonuçlar eski DEV çalışma birimlerinde ölçülür. Bu dört rolün belgeleri ayrıdır.

Roller arasında aynı P21 gözlenen bağlam imzası bulunursa bağlam bütün rollerden çıkarılır. Çıkarılan imzalar ve önce/sonra paydalar `split-audit.json` içinde saklanır. Bu tam bağlam eşliği denetimidir; anlamsal yakın kopya/bağımsız veri sertifikası değildir. DEV zaten geliştirmede kullanılmıştır; sonuç **geliştirme/regresyon ölçümüdür**, bağımsız test iddiası değildir. Donmuş P21 daha önce TRAIN'i görmüştür; belge ayrımı yeni bileşenlerin fit/eşik/değerlendirme akışını ayırır. Kapalı TEST, 84 metin ve P148–P150 ajan etiket taslakları kullanılmaz.

## A3 kapsamı ve A2

96 bağlam sözcüğü, sözcük başına 96 UTF-8 bayt, 48 aday ve tam aday başına 384 bayt sınırları korunur. Eğitimde sınır dışı **örneğin tamamı** atlanır; bir aday veya ek zinciri kırpılmaz. Çalışma zamanında sınır dışı birimlere **P21'in değişmemiş skorları** döner. Bu birimler değerlendirme paydasından çıkarılmaz. Tek adaylı veya adaysız birimlerde de skor değişmez.

A3 `a23/runtime.py` sözleşmesinde yalnız skor verir. `local=P21.local`, `total=P21.total+delta`, `context=P21.context+delta`. Tam ham bağlam korunur; iç bayt özellikleri fiziksel ID sözlüğü değildir. Sözcük/bağlam/tam aday LSTM'leri dışında yeni parser veya CRF yoktur.

A2'nin mevcut sabit lojistik tarifi yeniden kullanılır: baseline L2=.001, anchored_evidence L2=.01. Eşik yalnız ayrılmış CALIB eşik belgelerinde seçilir. Mevcut en az 300 kabul/5 belge ve `.99` alt skor koşulu gevşetilmez. Bu istatistiksel nüfus doğruluğu garantisi değildir. Uygun eşik yoksa `threshold=null` olur ve model kabul vermez; bu durum raporda gizlenmez. Yeni A2, A3 checkpoint kimliğine ve A1 sözleşme kimliğine bağlıdır. Eski P21 A2'nin yeni A3'e bağlanması reddedilir.

## Rapor ve kontroller

`comparison.json` aynı DEV birimlerinde P21 ile P153'ü karşılaştırır: doğru tam yol seçimi, kazanç/kayıp, doğru/yanlış/belirsiz kabul, eski doğru kabul kayıpları, belge kırılımları ve değişen örneklerin metin/anahtarları. A3 skoru değişmeyen birimlerde yeni A2 yüzünden kaybolan doğru kabuller ayrıca sayılır. Doğru aday bulunamayan referanslar ve bilinmeyen etiketler ayrı sayılır; A1 açığı seçici hatası olarak raporlanmaz. Aday araması tamamlanmayan/sınırı engellenen birimler de rapordadır.

Sabit eşik ızgarasındaki risk/kapsam tablosu yalnız açıklayıcıdır; DEV eşiği seçmek için kullanılmaz. `train-diagnostic.json` içindeki önce/sonra başarı **TRAIN tanısıdır**, değerlendirme kazancı değildir. `mining.json` seçilen zor/normal örneklerin gerçek marjlarını ve referans uyuşmazlık desteğini gösterir.

Kullanıcı koşusunda sıfır başlangıç, üç kodlayıcıya gradyan, sonlu kayıp/gradyan, checkpoint skor eşliği, bütün CALIB/DEV P21 kararlarının önbellekle eşliği, aday sırası/batch skor eşliği, yanlış A2'nin reddi ve ham metnin kayıpsız geri üretimi kontrol edilir. Bunlar bütün dilsel davranışlar için doğruluk garantisi değildir.

## Çalıştırma ve sınır

**Toplam üst sınır 15 dakikadır; beklenen süre garantisi değildir.** P152'nin yaklaşık 11 saniyelik 128 adım tahmini yalnız küçük eğitim adımlarını kapsıyordu. Bu pakette matris taraması, aday önbelleği, tüm CALIB/DEV skorlaması ve A2 fit de vardır. Süre/OOM/hata durumunda kayıtlar korunur; otomatik tekrar, daha uzun eğitim veya CPU eğitimine geçiş yapılmaz. Eşik bulunamaması teknik hata sayılmaz; güvenli ret olarak raporlanır.

- `status.json`: son aşama/ilerleme; `result.json` ve `SONUC.md`: son koşunun özeti.
- `LATEST_RUN.txt`: son koşu; `LATEST_COMPLETE.txt`: son tamamlanan koşu. İlk çalıştırmadan sonra oluşur.
- `runs/<zaman>/run.log`: ayrıntılı günlük ve hata yığını.
- Koşu klasörü: `steps.jsonl`, `environment.json`, `preregister.json`, `split-audit.json`, `train-sample.json`, `mining.json`, `train-diagnostic.json`, `model.pt`, `baseline-fit.json`, `admission-model.json`, `calibration-support.json`, `calib-proposals.jsonl.gz`, `dev-proposals.jsonl.gz`, `comparison.json`, `checks.json`, `receipt.json`. Hata/süre aşımında yalnız o ana kadar üretilenler vardır.
- Başarılı aynı paket tekrar çift tıklanırsa eğitim tekrarlanmaz. Bilinçli tekrar `BASLAT.cmd --force` ile yeni klasöre yapılabilir.
- `RUNNING.lock` eşzamanlı ikinci koşuyu engeller. Pencere zorla kapatılırsa çalışan işlemin durumu kontrol edilmeden kilit silinmemelidir.

Eski kök başlatıcının bayt kopyası `previous-root-BASLAT-P152.cmd` arşivindedir; bu arşiv yeni konumundan çalıştırılacak bir giriş değildir. P21'in kilidi, seçili sürümü, 345127 ID'si, sözlüğü, ham sınırları, BPE ve önceki deneyleri korunur. Yeni model otomatik kararlı sürüme alınmaz.
