# P460 · Sıklık, teknik kayıt ve ölçü

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Koşu projenin yerel Python ortamını ve CPU’yu kullanır.

Yedi cümlede 10 “günlük + dosya” ve bir “günlük + veri” öbeği ana grupta. P459’un diğer sekiz konumu ayrı karşılaştırma grubunda. “Günlük olarak” ve çekimlenmiş ad örnekleri kendi adreslerinde izlenir. Rapor her dayanak cümlesi tek başına ve iki benzer cümle birlikte çıkarıldığında hangi anlam önerilerinin değiştiğini gösterir.

- [Durum](status.json) başlangıçta READY olur. Başlatıldığında LATEST_RUN.txt koşuyu, ilgili runs dizinindeki run.log ilerlemeyi gösterir.
- COMPLETE olduğunda SONUC.md burada ve koşu dizininde bulunur. LATEST_COMPLETE.txt tamamlanan koşuyu gösterir. Koşu dizininde inceleme.tsv, izler.jsonl, karsilastirma.json, kontroller.json, result.json ve receipt.json yer alır.
- FAILED durumunda ayrıntılar run.log içindedir. Aynı paket için tamamlanmış makbuz varsa yeniden açıldığında kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [Kayıt denetimi](kosu_denetimi.py) · [P459 incelemesi](../p459_sifat_tamlama/KOSU-INCELEMESI.md)

Aynı TRAIN belgesindeki anlam önerileri ajan taslağıdır. P21, adaylar, üretim ve eğitim etiketleri korunur. Eğitim, kalibrasyon ve kapalı TEST yok.
