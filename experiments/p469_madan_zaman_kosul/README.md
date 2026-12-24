# P469 · Ayrılma, zaman ve koşul

[BASLAT.cmd](BASLAT.cmd) paketi yerel CPU’da çalıştırır. [Durum](status.json) başlangıçta READY, koşarken RUNNING, sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt ile gösterilen dizinde run.log ve tarama.json tutulur. Yeniden açıldığında doğrulanmış tarama varsa oradan devam eder. Tamamlanan koşu yeniden başlatılmaz.

22 ana konum ve iki kalıp ayrı ölçülür. P468’in 152 konumu ve bir kontrolü yalnız kayıtlı adaylarla karşılaştırılır. A1–A2–A3 eğitimi, kalibrasyon, kapalı TEST ve üretim değişikliği yoktur.

SONUC.md kısa rapordur. Koşu dizininde inceleme.tsv, kontroller.tsv, p468.tsv, dallar.tsv ve receipt.json bulunur. Bittiğinde “P469 bitti” demek yeterli.

[Yöntem](YONTEM.md) · [P468 incelemesi](../p468_zaman_eylem_zinciri/KOSU-INCELEMESI.md) · Önceden kaydedilen beklentiler (yerel kayıt) · [Hazırlık](preparation.json)
