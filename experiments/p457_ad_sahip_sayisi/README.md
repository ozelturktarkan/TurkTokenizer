# P457 · Adın ve sahibin sayısı

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Paket yerel CPU ve projenin mevcut Python ortamını kullanır.

Beş “verilerini” ve bir “dosyalarını” ana grupta. “Tarihin verilerini” ayrı kontrolde. K05.1, K05.2 ve K05.3 aynı aday kümesinde karşılaştırılır. 18 yapay bağlam doğal sonuçlardan ayrı gösterilir.

- [Durum](status.json) başlangıçta READY olur. Koşu adı LATEST_RUN.txt içinde, günlük runs altındaki ilgili dizinde run.log adıyla yer alır.
- COMPLETE olduğunda SONUC.md bu dizine de kopyalanır. Koşu dizininde inceleme.tsv, izler.jsonl, karsilastirma.json, kontroller.json, result.json ve receipt.json bulunur.
- FAILED durumunda son hata için günlüğe bak. Tamamlanmış aynı paket yeniden açılırsa mevcut makbuz kontrol edilir.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [Kayıt denetimi](kosu_denetimi.py) · [P456 incelemesi](../p456_nesne_hali/KOSU-INCELEMESI.md)

Tek TRAIN belgesinden geliştirme örnekleri kullanılır. P21 ve kaynak etiketleri korunur. Eğitim, kalibrasyon ve kapalı TEST yok.
