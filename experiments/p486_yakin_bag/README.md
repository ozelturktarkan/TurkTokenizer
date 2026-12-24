# P486 · Yakın bağ ve öbek sınırı

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 61 yapay sınamayı ve kayıtlı TRAIN bağlamlarını çalıştırır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING ve sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Bu dizinde run.log, tarama.json ve receipt.json bulunur. Aynı hazırlığın geçerli taraması varsa raporlama oradan sürer.

SONUC.md önceki 46 ertelemede ne değiştiğini, 152 eski önerinin kaçının korunduğunu ve 122 kaynak kontrolünü gösterir. Koşu dizinindeki ertelenenler.tsv önceki 46 sorunun tamamını içerir. degisim.tsv tüm paketlerde eklenen, değişen ve geri çekilen önerileri listeler. yan_etkiler.tsv ana 389 soru dışındaki son önerileri içerir.

ana.tsv 198 soruyu, adresler.tsv 177 adresi, diger_farklar.tsv diğer 20 farkı ve kaynak_kontrol.tsv 122 kontrolü içerir. inceleme.tsv 389 soru, kontroller.tsv 351 tek yol, coklu.tsv altı çoklu soru, acik.tsv altı açık ilişki ve rakipler.tsv yedi eski öneri içindir.

[Yöntem](YONTEM.md) · [P485 incelemesi](../p485_baglam_kaniti/KOSU-INCELEMESI.md) · 46 erteleme (yerel kayıt) · 36 ek öneri (yerel kayıt)
