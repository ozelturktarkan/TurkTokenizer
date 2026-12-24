# P483 · Ad ve sıfat tanıklarının denetimi

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 41 yapay sınama ile kayıtlı TRAIN karşılaştırmasını çalıştırır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING, sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Bu dizinde run.log, tarama.json ve receipt.json bulunur. Aynı hazırlığın geçerli taraması varsa raporlama oradan sürer.

SONUC.md beş kök sorusunu ve diğer beş karşılaştırmayı özetler. taniklar.tsv önceki 121 bağlantı ile taramada seçilen diğer tanıklara, kanit.tsv gerekçelere, rakipler.tsv önceki altı öneriye ayrılmıştır. coklu.tsv on sorudaki yolları, inceleme.tsv 389 soruyu, kontroller.tsv önceki 347 tek yolu, acik.tsv altı açık ilişkiyi, yan_etkiler.tsv diğer daralmaları gösterir.

[Yöntem](YONTEM.md) · [P482 incelemesi](../p482_kok_ve_gorev/KOSU-INCELEMESI.md) · P482 tanıkları (yerel kayıt) · 10 soru (yerel kayıt)
