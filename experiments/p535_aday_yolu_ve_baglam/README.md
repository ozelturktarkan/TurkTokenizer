# P535 · Aday yolu ve bağlam

P534’ün ortak seçimi üzerinden tek yerel TRAIN deneyi. Önceki 134 kararın 62’si kazanım, 72’si hâlâ açık. Bunların 15’inde P21’in ürettiği kaynak yolu önceki öneriler arasında yoktu. [Nedenler ve karar yöntemi](YONTEM.md) kayıtlı P534 izlerine dayanır.

## Çalıştırma

1. Windows’ta [BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Mevcut yerel Python ortamını kullanır.
2. İlerlemeyi [status.json](status.json) ve koşu dizinindeki `runs/<kimlik>/run.log` dosyasından izle. Aynı hazırlıkla tekrar başlatılırsa doğrulanmış tarama kaydını kullanır.
3. Durum `COMPLETE` olduğunda bu dizindeki `SONUC.md` dosyasını aç. Sonuç bağlantıları ilgili koşuya gider. `FAILED` olursa son günlükteki hata ve koşu kimliği inceleme için yeterlidir.

## Sonuç nasıl okunur?

- `aday_denetimi_15.tsv` her konumda P21 yolunu, önceki engeli, yeni kanıtı ve son seçimi gösterir. `yol_ozeti.tsv` bunları dört grupta toplar.
- `hedefler.tsv` yedi koşulun kazanımını, kaybını, başka yanlışa geçişlerini ve odak dışındaki etkilerini ayrı verir. `koruma_6856.tsv` aynı adreslerin önceki ve yeni seçimlerini taşır.
- `kayiplar.tsv`, `kazanimlar.tsv` ve `odak_disi_degisimler.tsv` ortak koşulu gösterir. `tum_degisimler.tsv` herhangi bir koşulun P534 ortak seçiminden ayrıldığı tüm adresleri içerir.
- `kosullar.tsv`, `dallar.tsv`, `result.json` ve `receipt.json` kapsamı ve dosya bütünlüğünü denetlemek içindir.

P21 sabit kalır. A1, A2 ve A3 eğitimi, kalibrasyon, üretime aktarım ve kaynak etiketi değişikliği yoktur. Çalışma tekrarlı TRAIN incelemesidir. CALIB, DEV ve kapalı TEST kullanılmaz.
