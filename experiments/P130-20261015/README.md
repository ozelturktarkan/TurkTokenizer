# P130 — P129 referansından tek seferlik adaptör deneyi

Kullanıcı 15 Ekim 2026'da hazırlanmasını ve başlatılmasını açıkça istedi. Deney yalnız yerel RTX 4070 üzerinde çalışır; API/ajan/zamanlayıcı kullanmaz ve bitince yeni deney başlatmaz.

## Tasarım

- P129'un üç son plain checkpoint'i yüklenir. Qwen, gömmeler ve q/v LoRA dahil mevcut dil modelinin tamamı dondurulur.
- `graph`: BPE + özgün aday üyelikleri/skorlarıyla morfoloji + mevcut YÖNT bağlantıları. Yalnız yeni rank32 FP32 adaptör eğitilir.
- `scrambled`: aynı adaptör; her bağlamda aday paketleri ve bağlantı uçları birlikte yanlış sözcüklere taşınır. Aday/skor/özellik ve ilişki sayıları korunur. Bu kol ek kapasite/eğitim için kontrol sağlar; her olası alternatif açıklamayı elemez.
- Üç tohum × iki kol = **6 eğitim**, her biri 3 epoch, 7.200 eğitim sorusu, efektif batch16/microbatch2, 1.350 optimizer adımı. Sabit öğrenme oranı başlangıcı 2e-4; P129 warmup/cosine düzeni.
- Altı eğitim bittikten sonra aynı üç plain checkpoint ve yeni altı adaptör 4.800 soruda ölçülür. En iyi değerlendirme checkpoint'i veya tohum seçilmez.
- Plain kolu yeniden eğitilmez. P129 plain tahminleri yeniden üretilip karşılaştırılır. P129'un eski graph sonucu yalnız tarihsel bağlamdır; eğitim düzeni değiştiği için doğrudan eşit bütçeli yarış sayılmaz.

## Neyi değiştiriyoruz?

P129 aday özelliklerini birleştiriyordu. P130 aynı native önbellekten özgün aday üyeliklerini ve f32 skorlarını geri alır. Aday üretimi, ID, skor, sözlük, BPE ve ham metin hizalaması değişmez. Aday içi ROOTPOS/MORPH/FINALPOS özellikleri sıra duyarsız ortalama + doğrusal olmayan katmanla kodlanır, skor softmax ağırlıklarıyla karıştırılır. Bu ağırlıklar kalibre edilmiş güven olasılığı diye sunulmaz. Eğitim sözlüğünde bulunmayan özellik adları P129 ile aynı şekilde 0/bilinmeyen koduna gider ve özellik ortalamasına katılmaz; değerlendirme verisinden sözlük genişletilmez.

Gemini v5'in özgün kodu `scripts/reference_adapter.py` içinde korunur. `adapter.py`, aynı denklemleri GPU'da toplu hesaplar. CPU/GPU ileri ve geri hesap toleransları protocol.json'da sabittir. Sıfır başlangıç eşitliği, gerçek Qwen gradyanı, optimizer, tüm donmuş ağırlık hash'leri ve checkpoint geri yükleme eğitim öncesi sınanır. Norm sınırı cast öncesi pratik düzenleyicidir; BF16 sonrasında kesin norm/doğruluk garantisi değildir.

## Sonuç sınırı

Veri tekrar kullanılan sentetik P129 geliştirme/regresyon verisidir. Plain OOD sonucu yaklaşık %99,59 olduğundan kazanım alanı çok dardır. Sonuç genel Türkçe anlama/BPE üstünlüğü kanıtı değildir. İki eşleştirilmiş karşılaştırma için %97,5 bağlam-bootstrap aralığı, üç tohumdaki yön, düzeltilen/bozulan hata sayıları ve IID kaybı raporlanır. NLL dört seçenek kaybıdır; tam sözlük perplexity değildir. Üç tohum, aynı soruların üç kez ölçülmesidir.

## Kullanım

Başlat veya kayıtlı yerden devam et:

    V:\TurkTokenizer\Deneyler\P130-20261015\BASLAT.cmd

Yalnız durum:

    V:\TurkTokenizer\Deneyler\P130-20261015\BASLAT.cmd --status

Yalnız teknik kontroller:

    V:\TurkTokenizer\Deneyler\P130-20261015\BASLAT.cmd --check

Güvenli durdurma: `DURDUR.cmd` dosyasını çalıştır. Mevcut optimizer adımı bitince checkpoint kaydedilir. Yeniden sürdürmek istediğinde bu klasördeki `STOP` dosyasını silip BASLAT.cmd çalıştır. Elektrik kesilmesinde en son 50 adımlık checkpoint'ten sürer. Kaynak/protokol değişmişse devam reddedilir.

İkinci çağrı aynı OS kilidiyle engellenir. Tamamlanmış deney yeniden eğitilmez. Hata/OOM durumunda parametreler otomatik değiştirilmez; failure.json ve logs korunur. Bilgisayarın uykuya geçmesi çalışmayı duraklatır; paket güç ayarlarını değiştirmez.

## Dosyalar

- STATUS.json: canlı aşama ve ilerleme.
- logs/supervisor.log: arka planda başlatıldıysa ana günlük.
- logs/train-*.log: her eğitimin adımları ve tahmini kalan süresi.
- models/: yalnız yeni adaptör + optimizer checkpoint'leri; Qwen veya P129 kopyalanmaz.
- results/: ham tahminler, eğitim kayıtları, eşitlik kontrolleri.
- SONUC_OZETI.md, summary.json: bütün akış bittiğinde nihai karşılaştırma.
- release-receipt.json, INCELEME-PAKETI.zip: sonuç bütünlüğü ve inceleme paketi.

Ana veriler, çıktılar ve geçici dosyalar V diskindedir. P21, P129, eski makbuzlar ve kapalı TEST korunur.
