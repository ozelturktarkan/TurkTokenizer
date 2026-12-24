# P473 · Geçmiş zaman ve çatı

[BASLAT.cmd](BASLAT.cmd) paketi yerel işlemcide başlatır. [Durum](status.json) hazırlıkta READY, çalışırken RUNNING, koşu bitince COMPLETE veya FAILED olur. Son koşu dizinini LATEST_RUN.txt gösterir. Günlük run.log, doğrulanmış tarama tarama.json, sonuç makbuzu receipt.json içine yazılır. Aynı hazırlıkla yeniden başlatılan koşu geçerli tarama kaydını kullanır.

SONUC.md özet rapordur. Koşunun inceleme.tsv dosyasında 30 ana konum, kontroller.tsv içinde on karşı örnek, p472.tsv içinde 49 önceki konum bulunur. Dört dalın ayrı sayaçları dallar.tsv içine yazılır. A1, A2 ve A3 eğitimi başlatılmaz.

[Yöntem](YONTEM.md) · [P472 incelemesi](../p472_yuklem_niteleme/KOSU-INCELEMESI.md) · Girdiler (yerel kayıt) · Beklentiler (yerel kayıt) · [Hazırlık](preparation.json)
