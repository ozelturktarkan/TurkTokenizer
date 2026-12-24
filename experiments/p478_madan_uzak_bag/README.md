# P478 · “-madan / -meden” ve uzak eylem bağı

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide çalışır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING, sonda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Günlük run.log, tarama tarama.json ve makbuz receipt.json içinde bulunur. Aynı pakette tamamlanan tarama varsa başlatıcı rapordan sürdürür.

SONUC.md P470 tabanını ve iki yeni koşulu karşılaştırır. Koşu dizininde inceleme.tsv 22 ana konumu, acik.tsv açıkları, kontroller.tsv iki kalıp kontrolünü, ek_oneriler.tsv hedef dışı biçimleri ve aday_eksikleri.tsv altı ayrı aday denetimini içerir. 37 yapay sınama kullanıcı koşusunda çalışır.

[Yöntem](YONTEM.md) · [P477 incelemesi](../p477_ken_yargi_siniri/KOSU-INCELEMESI.md) · Yedi açık soru (yerel kayıt)
