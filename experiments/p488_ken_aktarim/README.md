# P488 · Sağ öbek ve alıntı aktarımı

[BASLAT.cmd](BASLAT.cmd) yerel işlemcide 48 yapay sınamayı ve donmuş TRAIN örneklerini çalıştırır. [Durum](status.json) hazırlıkta READY, koşu sırasında RUNNING ve sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. run.log, tarama.json ve receipt.json bu dizindedir. Aynı hazırlığın geçerli taraması varsa raporlama oradan sürer.

SONUC.md üç eski erteleme için yerel öneriyi, alıntı eklendiğinde değişen desteği ve bulunan baş adresini gösterir. Ana sorular dışında üretilen kanıtlar da taniklar.tsv dosyasına girer. Öneri anahtarları ile başın adayları ayrı saklanır.

| Dosya | Kapsam |
|---|---|
| ertelenenler.tsv | P487’de ertelenen üç soru |
| taniklar.tsv | Aynı veya sonraki kayıttan gelen kanıt, bulunan baş, önceki baş ile karşılaştırma |
| degisim.tsv ve gerekceler.tsv | Aday kümesi veya yalnızca gerekçesi değişen öneriler |
| gosterimler.tsv | 198 soruda tek öneri, son etiket farkı, diğer çoklu öneri ve erteleme |
| ana.tsv ve adresler.tsv | 198 soru ve 177 ayrı adres |
| kaynak_kontrol.tsv ve diger_farklar.tsv | 122 kaynak kontrolü ve 20 diğer fark |
| inceleme.tsv ve kontroller.tsv | 389 soru ve 351 tek yol |
| coklu.tsv ve acik.tsv | Altı çoklu soru ve altı açık ilişki |
| rakipler.tsv ve yan_etkiler.tsv | Yedi eski öneri ve diğer paket kayıtlarındaki öneriler |

[Yöntem](YONTEM.md) · [P487 incelemesi](../p487_ken_obek_siniri/KOSU-INCELEMESI.md) · Üç erteleme (yerel kayıt) · Dokuz diğer çoklu (yerel kayıt)
