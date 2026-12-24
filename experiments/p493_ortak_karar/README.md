# P493 · Ortak karar denetimi

[P492 incelemesinden](../p492_varlik_kapsami/KOSU-INCELEMESI.md) sonra amaç, P485–P492 bağlam kurallarını tek girişte birleştirip eski yol kümelerinin ne kadarını yeniden ürettiklerini ölçmektir.

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 56 yapay sınama ile 6.834 paket izini ve 53 ek TRAIN adresini çalıştırır. Tam TRAIN taraması tekrarlanmaz. [Durum](status.json) önce READY, sonra RUNNING ve sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Bu dizinde run.log, tarama.json, receipt.json ve SONUC.md bulunur. Aynı hazırlık için eksiksiz tarama kaydı varsa raporlamaya oradan devam edilir.

| Dosya | İçerik |
|---|---|
| inceleme.tsv ve kaynak_kontrol.tsv | 389 soru ve içindeki 122 kaynak kontrolünde önceki ve güncel yollar |
| degisimler.tsv | Önceki önerinin kaybı, yol değişimi veya yeni öneri |
| cakismalar.tsv | Çözülemeyen yönelme, çelişki ve farklı genel öneriler |
| varlik.tsv ve eski_cekim.tsv | 60 adres ile bunların içindeki 13 eski çekim önerisi |
| yan_etkiler.tsv | Paketlerde soru dışında önce veya şimdi öneri alan konumlar |
| coklu.tsv | 218 soruda birden fazla yol alanlar |
| ciftler.tsv, acik.tsv ve rakipler.tsv | 24 çift, altı açık ilişki ve yedi eski rakip |

[Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json)

Bu deney yalnız TRAIN üzerinde çalışır. P21, sözlük ve üretim ayarları değişmez. Eğitim başlatılmaz.
