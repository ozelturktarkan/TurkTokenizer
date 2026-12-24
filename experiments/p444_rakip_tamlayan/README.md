# P444 · Rakip tamlayan ve sekiz eski çift

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Yöntem](YONTEM.md) · [Kalan iş ve sayım](KALAN.md) · [Hazırlık](preparation.json)

Yerel CPU koşusu için `BASLAT.cmd` dosyasını çalıştır. İlerleme `status.json` dosyasına, günlük `runs/<koşu>/run.log` dosyasına yazılır. Son koşu `LATEST_RUN.txt` içinde, bitmiş koşu `LATEST_COMPLETE.txt` içinde gösterilir. Tamamlanınca `SONUC.md` açılabilir. Aynı hazırlıkla bitmiş bir koşu varsa sonuçlar yeniden doğrulanır.

Önce D1–D6’da ilk ve ikinci tamlayanı ayrı incele. K2, G33, G34, G39 ile D7’yi karşılaştır. Eski sekiz çiftin dökümünü ve eksik yol sayılarını kontrol et. Koşu klasöründe `inceleme.tsv`, `izler.jsonl`, `karsilastirma.json`, `result.json` ve `receipt.json` bulunur.

Kalan 62 dalın dökümü şimdiden hazırdır. Sayım P443 sonuna kadarki kayıtlarla yapıldı.
