# P489 · Dört grupta 20 kaynak farkı

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 56 yapay sınamayı ve kayıtlı TRAIN bağlamlarını çalıştırır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING ve sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. run.log, tarama.json ve receipt.json bu dizine yazılır. Geçerli tarama kaydı varsa raporlama oradan sürer.

SONUC.md ilk 198 soruyu ve diğer 20 soruyu karşılaştırır. P488’in önerileri korunur. Yeni kuralların tek başına ürettiği ters öneriler ayrıca gösterilir.

| Dosya | İçerik |
|---|---|
| diger_farklar.tsv | 20 soruda aynı cümle ile önceki kayıtlar arasındaki fark |
| ek_kanit.tsv | Yeni kuralların bütün önerileri ve P488 ile çatışmalar |
| yeni_oneriler.tsv | P488’in ertelediği izlerde yeni destek |
| ana.tsv ve adresler.tsv | Önceki 198 soru ve toplam 218 sorunun tekilleştirilmiş adresleri |
| kaynak_kontrol.tsv ve yan_etkiler.tsv | 122 kaynak kontrolü ve 389 soru dışındaki ek öneriler |
| inceleme.tsv ve kontroller.tsv | 389 soru ve 351 tek yol |
| coklu.tsv, acik.tsv ve rakipler.tsv | Altı çoklu soru, altı açık ilişki ve yedi eski öneri |

[Yöntem](YONTEM.md) · [P488 incelemesi](../p488_ken_aktarim/KOSU-INCELEMESI.md) · 20 kaynak farkı (yerel kayıt) · P488’deki başlar (yerel kayıt)
