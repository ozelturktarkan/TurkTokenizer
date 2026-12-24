# P491 · Dört grupta varlık ve hareket

[P490 incelemesindeki](../p490_varlik_hareket/KOSU-INCELEMESI.md) 36 erteleme ve 24 koruma aynı koşuda sınanır. [BASLAT.cmd](BASLAT.cmd) yerel işlemcide 52 yapay sınama ve 60 TRAIN adresi için karşılaştırma yapar. P490’ın tam TRAIN taraması tekrarlanmaz.

[Durum](status.json) hazırlıkta READY, koşuda RUNNING, sonunda COMPLETE veya FAILED olur. LATEST_RUN.txt koşu dizinini gösterir. Günlük run.log dosyasıdır. tarama.json içindeki hazırlık ve iz özetleri eşleşiyorsa aynı koşu raporlama adımından devam eder. Tamamlanan koşunun makbuzu receipt.json, özeti SONUC.md dosyasındadır.

| Dosya | İçerik |
|---|---|
| adresler.tsv | 60 cümle, P490 kararı, yeni kuralın tek başına önerisi ve birleşik yollar |
| gruplar.tsv | 36 ertelemenin dört inceleme grubuna dağılımı |
| oneriler.tsv ve ertelemeler.tsv | Yeni öneri gelen ve açık kalan konumlar |
| korunan_24.tsv | 7 ana ve 17 ek konumda eski önerinin bağımsız kural çıktısıyla karşılaştırılması |
| eski_cekim.tsv | Ek grupta P489 çekim kuralının öneri verdiği 13 adres |
| cakismalar.tsv | Eski yollarla uyuşmayan öneriler ve olası varış yeri nedeniyle ertelenenler |
| inceleme.tsv ve kaynak_kontrol.tsv | Önceki 389 soru ve içindeki 122 kaynak kontrolü |
| acik.tsv, coklu.tsv, rakipler.tsv ve yan_etkiler.tsv | Ayrı tutulan altı açık ilişki, altı çoklu soru, yedi eski rakip ve 66 ek iz |

[Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json)

P21 sabit kalır. Eğitim, kalibrasyon, üretime uygulama ve kapalı TEST kullanımı yoktur.
