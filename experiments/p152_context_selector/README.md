# P152 — Küçük seçici, önce maliyet pilotu

Proje kökündeki `BASLAT.cmd` veya bu klasördeki `BASLAT.cmd` çift tıklanır. Var olan P145 CUDA Python ortamı kullanılır. Kurulum, model indirme, API çağrısı yoktur. Bu paket ajan tarafından çalıştırılmadı.

## Bu koşu ne yapar?

1. P21 kilidini, hazırlık makbuzunu ve eski eğitim önbelleğinin özetlerini doğrular.
2. P21'in doğal TRAIN önbelleğinden `inner_group=0` olan, doğru tam yolu adaylarında bulunan 128 çok adaylı örnek seçer. Tohum 152. Ham bağlam eski TRAIN dışa aktarımından alınır; hedef yalnız P21'in mevcut önbelleğidir. Hiçbir etiket yeniden yorumlanmaz.
3. P21 puanını sabit tutar. Küçük ağın sıfır başlangıçlı katkısını öğrenir: **2 ısınma eğitim adımı + 16 ölçülen eğitim adımı**, her adım 8 hedef sözcük. Isınma da ağırlıkları günceller; toplam 18 adım. FP32, AdamW, tek yapılandırma.
4. Süreyi, GPU belleğini, parametre sayısını ve hata durumlarını kaydeder. Bağlam, sözcük ve aday kodlayıcılarının gradyan aldığını; aday sırasının skor anlamını değiştirmediğini; kaydedilen modelin A3 arayüzünde aynı skorları verdiğini kontrol eder.
5. Durur. Otomatik tam eğitim, A2 eğitimi, DEV/TEST değerlendirmesi veya kararlı sürüme geçiş yoktur.

**Toplam koşu sınırı 300 saniyedir.** Hazırlık veya eğitim bu süreye sığmazsa alt işlem durdurulur; `TIME_LIMIT` sonucu yazılır. Bellek hatasında daha büyük/uzun bir deneme veya CPU eğitimi başlatılmaz. Gerçek süre henüz ölçülmedi.

## Dosyalar

- `status.json`: hazır/çalışıyor/tamamlandı/hata, aşama ve son ilerleme. Aşama değişimi ve her eğitim adımında güncellenir; uzun bir aşamada sürekli saniye sayacı değildir.
- `result.json`, `SONUC.md`: son koşunun sonucu; hazırlıkta ölçüm alanları boş bırakılmıştır.
- `LATEST_RUN.txt`: en son başlatılan koşunun tam yolu; `LATEST_COMPLETE.txt`: son tamamlanan koşu. İlk başlatmadan önce oluşmazlar.
- `runs/<zaman>/run.log`: hata yığını dahil ayrıntılı günlük.
- Aynı koşu klasöründe `status.json`, `result.json`, `SONUC.md`, `steps.jsonl`, `environment.json`, `sample.json`, `sample-summary.json`, `preregister.json`, `receipt.json` ve `profile-only.pt` bulunur. Hata/süre sınırında yalnız o ana kadar üretilen dosyalar vardır.
- `preparation-receipt.json`: kaynaklar ve girdilerin SHA-256 kaydı; önceki sonuçlara yazılmaz.

Tamamlanan aynı paket yeniden çift tıklanırsa eğitim tekrar edilmez. Bilerek tekrar etmek gerekirse `BASLAT.cmd --force` yeni klasör açar. İki koşu aynı anda başlatılmaz. Pencere zorla kapatıldıktan sonra `RUNNING.lock` kalırsa önceki işlemin durumunu kontrol et; çalışan işlem varken kilidi silme.

Proje kökündeki eski P147 başlatıcısı `previous-root-BASLAT-P147.cmd` olarak **arşiv kopyasıdır**; yeni konumundan çalıştırılmak için taşınmış bir giriş değildir. Eski deney dosyaları ve koşuları korunur.

## Modelin gördüğü bilgi

Ham sözcüklerin UTF-8 baytları → küçük çift yönlü LSTM → P21'in sağladığı ham bağlam grubunun çift yönlü LSTM temsili. Korunmuş aralıkların ötesine bağlam birleştirilmez. Yeni metin bölümleme yapılmaz.

Her adayda kök, kök türü, sıralı `(ek işlevi, tür geçişi)` zinciri ve son tür birlikte kodlanır. Kanonik anahtarın tamamının UTF-8 baytları ikinci bir çift yönlü LSTM'de okunur. Bu ilk pilot, işlev adlarını bayt dizilerinden öğrenir; ayrı bir öğrenilmiş işlev sözlüğü/ayrıştırıcı henüz yoktur. Bilinmeyen sembol, hash çakışması veya dizi kırpması yoktur. İç 257 girişli bayt embedding'i fiziksel P21 ID sözlüğüne ek değildir.

Bağlam ile aday temsillerinin etkileşimi tek skor katkısı üretir:

```
total   = P21.total + delta
local   = P21.local
context = P21.context + delta
```

Alt ağlar 24 boyutlu bayt embedding'leri; 32 gizli birimli sözcük, 64 gizli birimli bağlam ve aday LSTM'leri; 128 birimli ortak katmandır. Her LSTM iki yönlüdür. Son katman sıfırla başlatılır. Fiziksel analizler üretilmez/değiştirilmez. Tam adaylar üzerinde çapraz entropi kullanılır. Cümle öğeleri için altın özne/nesne bilgisi, komşunun doğru analizi veya gelecekte erişilemeyecek etiket verilmez. Bu mimari tam cümlenin erişilebilir olduğu kullanım içindir; nedensel akış modeli değildir.

## Sonucu nasıl okuyacağız?

Bu **maliyet ve öğrenme hattı kontrolüdür**. İlk örnek grubunun önce/sonra TRAIN kaybı yalnız mühendislik tanısıdır; seçici başarısı veya genelleme kanıtı değildir. Donmuş P21 zaten TRAIN'i görmüştür. Örneklem P17'nin ek yazılmış müfredatını da içeren tüm P21 eğitim tarifinin tekrarı değildir; etiketler korunarak küçük doğal TRAIN altkümesi profillenir.

Profil sınırları: 96 bağlam sözcüğü, sözcük başına 96 UTF-8 bayt, 48 aday ve aday başına 384 bayt. Sınırı aşan **örnek bütünüyle atlanır**; kabul edilen örnekte tek aday/ek/bağlam sözcüğü kesilmez. Atlananlar sayılır. 512 örneklik tohumlu havuzdan bağlam sınırlarına uyan ilk 128 örnek alınır. Bu nedenle hız ve bellek tüm veri dağılımını, en uzun cümleleri veya yüksek aday sayılarını temsil etmez. Erişilemeyen doğru adaylar bu eski eğitim önbelleğinde zaten yoktur; pilot A1 kapsamını ölçmez.

128 adımlık süre tahmini yalnız aynı boyutlardaki eğitim adımlarına aittir; tam veri hazırlığını, canlı aday üretimini, A2 kalibrasyonunu veya değerlendirmeyi kapsamaz. GPU ölçümü bu süreçteki PyTorch ayrılmış/rezerve bellek tepesidir; karttaki başka süreçlerin toplam kullanımı değildir. Sabit tohum farklı donanımlarda bit düzeyinde eşitlik sözü vermez.

`a23/model_p152.py` skor sözleşmesini uygular, fakat **eşlenmiş A2 yoktur**. Bu profil ağırlıkları üretim/tokenizer kabul modeli olarak kullanılamaz; mevcut arayüz P21 kapısının yeni modele bağlanmasını reddeder. Sonraki ayrı pilotta bu A3 için yeniden A2 eğitimi/kalibrasyonu ve tam yol/regresyon ölçümü gerekir. Bu koşu kapalı TEST'i, 84 metni ve P148–P150 ajan taslaklarını kullanmaz.

Hazırlıkta yalnız `run.py --check`, küçük veri şeması ve P21 hash denetimleri yapılır. GPU adımları ve model sözleşmesi kontrolleri kullanıcı koşusunun parçasıdır.
