# P150 — Tam yol denetimi ve dar başlık deneyi

**Hazır; deney henüz çalıştırılmadı.** Bu klasördeki **BASLAT.cmd** dosyasına çift tıkla. Bitince “P150 bitti” yazman yeterli. Proje kökündeki eski başlatıcı P147'ye aittir; değiştirilmedi.

Paket iki ayrı sonucu üretir:

1. P149'un 28 eski kaydını **tam kanonik yollarla** yeniden ölçer. Yalnız CASE_ACC veya son tür eşleşmesi yeterli değildir: kök, kök türü, bütün sıralı olaylar ve son tür eşleşir. `MAKE/PART_AOR/.../CASE_ACC`, `NUMBER_PL/CASE_ACC` yerine doğru sayılmaz. Adaylar silinmez; yalnız ölçüm sıkılaşır. Eski beklentiler korunur; yeni tam yol beklentileri ayrı ajan taslaklarıdır.
2. P21'e karşı ayrı bir A3 başlık deneyi yapar. Başlangıçta en az üç alfabetik sözcükten oluşan, tamamı büyük harfli bölümün içindeki **aynı köklü, eksiz ADJ/PROPN** çiftiyle sınırlıdır. Bu ikili kök türü değişiminin açık istisnasıdır; türetimli bir yol onun yerine geçemez. İlk iki nokta veya cümle sonu başlığı sınırlar. Karışık harf, tırnak, sayı, tire ve tek sözcüklü başlık kapsam dışıdır.

Başlık sözcüklerinin harf özellikleri yalnız ikinci bir **puan hesabında** nötrleştirilir. Orijinal ve bu ikinci skor sabit 0,5 oranında karıştırılır. Ham metin, A1'e verilen sözcükler, adaylar, fiziksel ekler ve ID'ler küçük harfe çevrilmez. Başka bir kök/türetim yolu kazanacaksa puan değişikliği iptal edilir. Bu bir “büyük harf varsa sıfat yap” kuralı değildir; ÖZGÜR kişi adı ve karşı örnekler de ölçülür. Başarısı henüz bilinmiyor.

A3 değiştiği için başlatıcı **bu modele özgü A2'yi yeniden fit eder**: aynı P21 CALIB, aynı 24 fit/17 eşik belgesi ve sabit reçete. Eski CALIB/DEV etiketleri değişmez. Tanı taslakları eğitimde/eşik seçiminde kullanılmaz. P147 veya P148 düzeltmeleri birleştirilmez. `turktokenizer.load_selected` kararlı P21 olarak kalır; üretime otomatik geçiş yoktur.

36 tam yol taslağı vardır: P149'daki 28 örnek ve 8 yeni başlık/kişi adı kontrolü. P149 beklentileri kısmi etiketlerden tam yola ayrıca daraltıldı; bu yeni bir etiket sürümüdür, eski referansların sessiz düzeltmesi değildir. Belirsiz/şema/ihtiyatlı kayıtlar tek doğru etiket gibi sayılmaz. Beklenen tam yol eksikse seçici hatası sayılmaz. Küçük sentetik/tekrar kullanılmış DEV sonuçlarından bağımsız doğruluk iddiası çıkarılmaz.

Çıktılar `runs/<zaman>/` altında:

- `SONUC.md`: ölçüm değişikliği, DEV karşılaştırması, tanı sonuçları ve kalibrasyon desteği.
- `strict-replay.json`: kısmi eşleştirmenin fazladan uygun saydığı yollar; bu **model iyileşmesi değildir**.
- `comparison.json`: doğru/uyuşmayan/belirsiz kabul, seçim ve kabul değişiklikleri; BPE maliyeti görünür.
- `diagnostics.json`: 36 örnekte tam yol kazancı, kaybı, belirsizlik ve aday eksikliği.
- `calibration-support.json`: fit ve eşik belgelerinde kaç örneğin puanı gerçekten değişti. Sıfır/az destek gizlenmez.
- `admission-model.json`, `receipt.json`, `status.json`, `run.log`: model, kaynak kimlikleri, bitiş ve günlük.

`LATEST_RUN.txt` son başlatılan koşuyu, `LATEST_COMPLETE.txt` son başarılı koşuyu gösterir. Başlatıcı ilk hataları da `BASLAT.log` içinde saklar; çalışma sırasında ilerleme son koşunun `status.json`/`run.log` dosyalarından görülebilir. Aynı kaynaklarla tamamlanmış koşu varsa tekrar hesaplamak yerine sonucu gösterir. Eski koşu dizinleri korunur. GPU/API/internet/model indirme yok; CPU üzerinde önbellek okuma ve küçük A2 kalibrasyonu vardır. Süre henüz ölçülmedi.

Hazırlıkta çalıştırılan tek denetim:

```powershell
& 'C:\Program Files\Python311\python.exe' -B -X utf8 experiments\p150_heading\run.py --check
```

Bu seçenek yalnız Python sözdizimi, kayıt hedefleri ve saf işlevlerle kök/türetim/puan sınırı kontrollerini yapar; P21 veya eğitim modeli yüklemez. Başlatıcı ve gerçek deney henüz yürütülmedi. Kullanıcı koşusu P21 kilidini başlangıç/bitişte doğrular, aday dışına çıkmayı ve eski A2'nin yeni A3'e bağlanmasını reddeder, ham metnin kayıpsızlığını kontrol eder. Kapalı TEST ve 84 metin kullanılmaz.

Başarılı koşudan sonra deney modeli açıkça `from a23.model_p150 import tokenizer` ile yüklenebilir; `tokenizer()` son tamamlanmış modelin kaynak/A1/A3/A2 kimliklerini doğrular. Dosyalar değişirse yükleme durur.
