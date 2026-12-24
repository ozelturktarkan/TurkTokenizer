# P442 · İyelik kişisi, hâl eki ve öbek sınırı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Yöntem ve örnekler](YONTEM.md) · Bağlam notları (yerel kayıt) · [Hazırlık makbuzu](preparation.json)

`BASLAT.cmd` dosyasını çalıştır. Koşu yerel Python ortamını ve eski aday önbelleklerini kullanır. Yeni eğitim, kalibrasyon veya TEST erişimi yoktur.

İlerleme `status.json` dosyasında görünür. `LATEST_RUN.txt` son koşunun klasörünü, `runs/<koşu>/run.log` günlüğü gösterir. Tamamlandığında `SONUC.md` ile `LATEST_COMPLETE.txt` yazılır. Aynı hazırlıkla bitmiş koşunun çıktıları yeniden denetlenir.

Önce beş korunan çiftten kaçının aynı tamlayan ve başla kaldığına bak. Sonra beş uyuşmazlık için kişi ve hâl sütunlarını karşılaştır. `inceleme.tsv` on cümleyi, `oneriler.json` yalnız beş uyuşmazlığın karşılaştırmasını içerir. `izler.jsonl` otomatik gözlemleri, `result.json` tüm ölçümleri saklar. Etiketler değiştirilmez.
