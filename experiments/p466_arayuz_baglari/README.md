# P466 · Dört arayüz kuralı

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide bu paketi çalıştırır. P21 kilidini ve önceki makbuzları doğrular. İlk açılışta [durum](status.json) READY olur. Koşu başlayınca RUNNING, bittiğinde COMPLETE veya FAILED görünür.

Günlük runs altındaki koşu dizininde run.log dosyasındadır. LATEST_RUN.txt koşunun adını gösterir. Kayıtlı tarama sağlamsa başlatıcı ölçümden devam eder. Tamamlanan koşu yeniden başlatıldığında makbuz okunur. Sonuç SONUC.md içinde yayımlanır.

[Yöntem](YONTEM.md) · [Önceki inceleme](../p465_eylem_adi_tamlama/KOSU-INCELEMESI.md) · [Dörtlü plan](../p465_eylem_adi_tamlama/DORTLU-PLAN.md) · [Hazırlık](preparation.json)

K07’nin dört dalı için geliştirme çalışmasıdır. Sıradaki paketi veya model eğitimini başlatmaz.
