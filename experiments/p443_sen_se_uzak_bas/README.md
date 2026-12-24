# P443 · Sen / se ve uzak başlar

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Yöntem](YONTEM.md) · [Hazırlık](preparation.json)

`BASLAT.cmd` dosyasını çalıştır. Yerel CPU ve kayıtlı adaylar kullanılır. Yeni eğitim, kalibrasyon ve TEST erişimi yoktur.

Son koşu adı `LATEST_RUN.txt` içinde, günlük `runs/<koşu>/run.log` dosyasındadır. Tamamlanınca `SONUC.md` ve `LATEST_COMPLETE.txt` yazılır. Aynı hazırlığın tamamlanmış koşusu varsa kayıtlar denetlenir.

Koşu klasöründe `izler.jsonl` tüm adayları ve dört koşulu, `inceleme.tsv` örnek başına dört satırı, `karsilastirma.json` ayrı beklentileri, `result.json` toplamları, `receipt.json` dosya özetlerini saklar. Sonuçta önce N1 ve N3’ün baş konumlarına, ardından N2 ve üç uyumsuz tasarımda fazladan baş önerilip önerilmediğine bak. K1–K5 eski kontroller, G33 bitişik örnek, A1–A5 aralıklı karşılaştırmalardır.
