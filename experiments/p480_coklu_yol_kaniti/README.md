# P480 · Çoklu çözümlemelerde gövde ve bağlam

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide çalışır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING, sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Günlük run.log, doğrulanmış tarama tarama.json ve makbuz receipt.json dosyasındadır. Aynı hazırlıkta tamamlanmış tarama varsa raporlamadan devam edilir.

SONUC.md 32 adresteki 35 çoklu soruyu, 322 tek yol kontrolünü ve aynı 389 soruyu karşılaştırır. coklu.tsv önceki ve yeni yolları, kontroller.tsv eski tek yolları, acik.tsv altı açık ilişkiyi, yan_etkiler.tsv ana sorular dışındaki değişiklikleri gösterir. 33 yapay sınama kullanıcı koşusunda çalışır.

[Yöntem](YONTEM.md) · [P479 incelemesi](../p479_ortak_fiziksel_yol/KOSU-INCELEMESI.md) · 35 çoklu soru (yerel kayıt)
