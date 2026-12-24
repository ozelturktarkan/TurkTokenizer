# P465 · Eylem adı ve belirtisiz ad tamlaması

[BASLAT.cmd](BASLAT.cmd) dosyasını aç. Yerel Python 3.11 ortamı ve işlemci kullanılır. Ek indirme gerekmez. Bu paket yalnız P465’i çalıştırır.

- [Durum](status.json) başlangıçta READY olur. Koşu sırasında RUNNING, sonunda COMPLETE veya FAILED görünür.
- Koşu dizini LATEST_RUN.txt içinde belirtilir. Günlük run.log, tarama kaydı tarama.json ve çıktı makbuzu receipt.json bu dizindedir. Tamamlanmış taramayı yeniden kullanmak için aynı başlatıcı yeterlidir.
- Tamamlanınca SONUC.md içinde [yöntemde](YONTEM.md) tanımlanan karşılaştırmalar ve tablolara bağlantılar bulunur. Kayıtları tekrar ölçmeden doğrulamak için proje kökünden `python -B -X utf8 experiments/p465_eylem_adi_tamlama/kosu_denetimi.py` kullanılabilir.
- [Dörtlü çalışma planı](DORTLU-PLAN.md) bir sonraki aşamalar içindir. P465’teki 36 karşılaştırma konumuyla 36 bekleyen dal ayrı sayılır.

[Önceki inceleme](../p464_eylem_adi_yerel_bag/KOSU-INCELEMESI.md) · [Hazırlık makbuzu](preparation.json) · Beklentiler (yerel kayıt)

TRAIN geliştirme çalışması ve ajan taslağı. Sabit P21, üretim ve etiketler korunur. Bu paket model eğitmez, kalibrasyon yapmaz ve kapalı TEST’i kullanmaz.
