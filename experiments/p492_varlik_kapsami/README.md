# P492 · Yönelmenin kapsamı ve uzak bağlar

[P491 incelemesinde](../p491_varlik_baglari/KOSU-INCELEMESI.md) açık kalan 13 konum ile 47 eski öneri birlikte değerlendirilir. [BASLAT.cmd](BASLAT.cmd) yerel işlemcide 54 yapay sınamayı ve P491’de kaydedilmiş 60 bağlamı çalıştırır. Tüm TRAIN ve aday önbelleği yeniden taranmaz.

[Durum](status.json) başlangıçta READY, çalışma sırasında RUNNING, sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Günlük run.log, iz kontrolü tarama.json, sonuç makbuzu receipt.json dosyasındadır. Geçerli bir tarama kaydı bulunursa raporlama oradan devam eder. Özet SONUC.md dosyasına yazılır.

| Dosya | Kapsam |
|---|---|
| gruplar.tsv ve adresler.tsv | Dört inceleme grubu ve 60 konumda eski, yeni, birleşik kararlar |
| oneriler.tsv ve ertelemeler.tsv | Yeni öneri alan ve ertelenen adresler |
| dayanaklar.tsv | P491 işaretleri, yeni gerekçeler, yönelme engelleri ve uyarılar |
| korunan_47.tsv ve cakismalar.tsv | Korunan 47 öneri, farklı yol önerileri ve yönelme engelleri |
| eski_cekim.tsv | P489 çekim kuralının 13 ek önerisi |
| inceleme.tsv ve kaynak_kontrol.tsv | Kayıtlı 389 soru ve 122 kaynak kontrolü |
| acik.tsv, coklu.tsv, rakipler.tsv ve yan_etkiler.tsv | Altı açık ilişki, altı çoklu soru, yedi rakip ve 66 ek iz |

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json)

P21, etiketler ve üretim değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanımı yoktur.
