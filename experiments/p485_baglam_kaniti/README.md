# P485 · Dört grupta bağlam kanıtı

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 46 yapay sınamayı ve kayıtlı TRAIN bağlamlarını çalıştırır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING ve sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Koşu dizininde run.log, tarama.json ve receipt.json bulunur. Aynı hazırlığın geçerli taraması varsa raporlama oradan sürer.

SONUC.md sol, sağ ve iki taraflı bağlamı karşılaştırır. ana.tsv 198 soruyu, adresler.tsv 177 adresi, diger_farklar.tsv diğer 20 farkı, kaynak_kontrol.tsv 122 kaynak kontrolünü içerir. inceleme.tsv 389 soru, kontroller.tsv 351 tek yol, coklu.tsv altı çoklu soru, acik.tsv altı açık ilişki, rakipler.tsv yedi eski öneri, yan_etkiler.tsv diğer paket kayıtlarındaki öneriler içindir.

[Yöntem](YONTEM.md) · [P484 incelemesi](../p484_alti_cift/KOSU-INCELEMESI.md) · Farklar (yerel kayıt) · Kaynak durumu (yerel kayıt)
