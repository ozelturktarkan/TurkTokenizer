# P490 · Varlık yüklemi ve varmak

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 47 yapay sınamayı, kayıtlı 6.834 izi ve üç yazım için ek TRAIN taramasını çalıştırır. [Durum](status.json) önce READY, ardından RUNNING ve sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Günlük run.log, denetim kaydı tarama.json ve makbuz receipt.json bu dizinde bulunur. Geçerli tarama kaydı varsa raporlama oradan devam eder.

SONUC.md, P489’un üç “vardı” önerisinin nasıl değiştiğini ve hareket bildiren “hole varmıştı” örneğinde hangi yolların kaldığını gösterir.

| Dosya | İçerik |
|---|---|
| varlik.tsv ve adresler.tsv | Dokuz paket kaydı ve tekilleştirilmiş yedi adres |
| diger_bicimler.tsv | Hedef dışındaki 12 var veya yok köklü kayıt |
| ek_train.tsv | Diğer TRAIN belgelerinde cümle, dayanak, önceki çekim önerisi ve yeni yollar |
| koruma.tsv ve yan_etkiler.tsv | Değişmeden taşınan 57 ek öneri ve deney sonrası tüm ek öneriler |
| inceleme.tsv ve kaynak_kontrol.tsv | 389 sabit soru ve 122 kaynak kontrolü |
| acik.tsv, coklu.tsv ve rakipler.tsv | Altı açık ilişki, altı çoklu soru ve yedi eski rakip |

[Yöntem](YONTEM.md) · [P489 incelemesi](../p489_dort_baglam/KOSU-INCELEMESI.md) · [Hazırlık](preparation.json)

Yalnız TRAIN verisi kullanılır. P21 değiştirilmez. Eğitim, kalibrasyon, üretime uygulama ve kapalı TEST kullanımı yoktur.
