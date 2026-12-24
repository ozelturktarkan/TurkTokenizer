# P487 · Öbek sınırı ve -ken gösterimleri

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 54 yapay sınamayı ve kayıtlı TRAIN örneklerini çalıştırır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING ve sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. run.log, tarama.json ve receipt.json bu dizindedir. Aynı hazırlığın doğrulanmış taraması varsa raporlama oradan sürer.

SONUC.md önceki 13 ertelemenin gerekçelerini, 185 önerinin korunma sayısını ve 122 kaynak kontrolünü gösterir. Koşu dizinindeki ertelenenler.tsv önceki 13 soruyu, degisim.tsv öneri kümesi değişenleri, gerekceler.tsv yalnız gerekçesi değişenleri, gosterimler.tsv ise 198 sorunun tekli ve çoklu öneri ayrımını içerir.

ana.tsv 198 soruyu, adresler.tsv 177 adresi, diger_farklar.tsv diğer 20 farkı, kaynak_kontrol.tsv 122 kontrolü içerir. inceleme.tsv 389 soru, kontroller.tsv 351 tek yol, coklu.tsv altı çoklu soru, acik.tsv altı açık ilişki, rakipler.tsv yedi eski öneri ve yan_etkiler.tsv ana sorular dışındaki öneriler içindir.

[Yöntem](YONTEM.md) · [P486 incelemesi](../p486_yakin_bag/KOSU-INCELEMESI.md) · 13 erteleme (yerel kayıt) · 144 gösterim çifti (yerel kayıt)
