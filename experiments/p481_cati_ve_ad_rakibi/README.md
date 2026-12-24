# P481 · Çatı ve ad rakipleri

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 40 yapay sınamayı ve kayıtlı TRAIN örneklerini çalıştırır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING, sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Bu dizinde run.log, tarama.json ve receipt.json bulunur. Aynı hazırlık için geçerli tarama varsa raporlama oradan sürer.

SONUC.md, 16 adresteki 17 çoklu soru ile 340 tek yolun durumunu özetler. coklu.tsv değişen yolları ve nedenlerini, kontroller.tsv önceki tek yolları, inceleme.tsv 389 soruyu, acik.tsv altı açık ilişkiyi gösterir. rakipler.tsv önceki dokuz değişiklikle yeni uyarıları, yan_etkiler.tsv bu koşuda ana sorular dışında daralan yolları listeler. Uyarılar seçimleri değiştirmez.

[Yöntem](YONTEM.md) · [P480 incelemesi](../p480_coklu_yol_kaniti/KOSU-INCELEMESI.md) · 17 çoklu soru (yerel kayıt) · Dokuz değişiklik (yerel kayıt)
