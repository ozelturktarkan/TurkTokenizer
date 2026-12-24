# P456 · Nesne görevi ve dış hâl

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Yerel CPU ve projedeki Python ortamı kullanılır. Kurulum gerekmez.

P455’te ana sayım dışında kalan 13 öneri ile dört erteleme tek deneyde incelenir. K04.1, K04.2 ve K04.3 aynı fiziksel aday kümesini kullanır. Önceki kararlar ve eğitim etiketleri korunur.

- [Durum](status.json) başlangıçta READY olur. Koşu kimliği LATEST_RUN.txt içinde, günlük runs altındaki ilgili dizinde run.log adıyla tutulur.
- COMPLETE olunca SONUC.md, inceleme.tsv, izler.jsonl, karsilastirma.json, kontroller.json, result.json ve receipt.json üretilmiş olur. SONUC.md kopyası bu dizine de yazılır.
- Aynı paketin tamamlanmış koşusu yeniden başlatılırsa kayıtlı makbuz denetlenir. FAILED durumunda günlükteki son hata kullanılır.
- [Koşu denetimi](kosu_denetimi.py) yalnız tamamlanmış kayıtları okur. [Hazırlık](hazirla.py) sözdizimi ve girdi denetimi içindir.

[Yöntem](YONTEM.md) · [P455 incelemesi](../p455_iyelik_belirtme/KOSU-INCELEMESI.md) · Önceki dallar (yerel kayıt)

Aynı TRAIN belgesindeki geliştirme örnekleridir. Model eğitimi, kalibrasyon, üretim değişikliği ve kapalı TEST yok.
