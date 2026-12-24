# TürkTokenizer · P435

P15 TRAIN sözcüklerini, P21’in kayıtlı adaylarını ve iç geliştirme önerilerini karşılaştırır. Mevcut eğitim örneklerini yalnızca tutarlılık denetiminde kullanır. [Yöntem](YONTEM.md) ve [girdi makbuzu](preparation.json) kapsamı belirler.

[BASLAT.cmd](BASLAT.cmd) imzalı önbellekle çalışır. Durum [status.json](status.json), koşu adı LATEST_COMPLETE.txt (yerel kayıt) ve rapor [SONUC.md](SONUC.md) üzerinden izlenir. Günlük ve makbuz aynı koşu dizinindedir. Aynı hazırlık için tamamlanmış kayıt varsa yeniden üretmez. [Denetim](kosu_denetimi.py) yalnız çıktıları ve kaynakları okur.

Eğitim, kalibrasyon, model çağrısı, etiket değişimi ve kapalı TEST yok. P21 adayları veya kararlı sürüm değiştirilmez.
