# P458 · K03.3 · Belirtisiz ad tamlaması

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Paket mevcut yerel Python ortamını ve CPU’yu kullanır.

15 ana konum ve iki ayrı kontrol önceden sabitlendi. Kural, ilk sözcüğün yalın ad okumasını ve sağdaki iyelikli başı aynı öbekte arar. Sıfat rakipleri ve daha geniş öbekteki dış baş ayrıca izlenir.

- [Durum](status.json) başlangıçta READY olur. Başlatınca LATEST_RUN.txt koşu adını, runs altındaki ilgili dizinde run.log ilerlemeyi gösterir.
- COMPLETE olduğunda SONUC.md kopyası burada da görünür. Koşu dizininde inceleme.tsv, izler.jsonl, karsilastirma.json, kontroller.json, result.json ve receipt.json bulunur.
- FAILED durumunda son hata günlükte yer alır. Aynı paket yeniden açılırsa bitmiş koşunun makbuzu doğrulanır.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [Kayıt denetimi](kosu_denetimi.py) · [P457 incelemesi](../p457_ad_sahip_sayisi/KOSU-INCELEMESI.md)

P21 ve kaynak etiketleri korunur. Eğitim, kalibrasyon ve kapalı TEST yok.
