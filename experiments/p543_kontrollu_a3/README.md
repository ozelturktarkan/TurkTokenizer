# P543 · Kontrollü A3 eğitim paketi

[İnceleme notu](INCELEME.md) · [Plan](plan.json) · [Durum](status.json) · Kontrol kayıtları (yerel kayıt)

Şu aşamada başlatıcıyı çalıştırman gerekmiyor. [BASLAT.cmd](BASLAT.cmd) onay kaydı yokken bilgi verip kapanır. İnceleme sonrasında yalnız P543’teki iki iç A3 koluna açıkça onay verilirse o sıradaki hazırlık özetine bağlı yerel onay kaydı oluşturulur. Elle dosya düzenlemeye gerek yoktur. Hazırlık değişirse önceki kayıt geçersiz olur.

## Çalışma sırası

1. Kullanıcı onayından sonra kullanıcı başlatır. Yerel P145 Python 3.11 ortamı ve projedeki NumPy ile SciPy kullanılır. Ağ bağlantısı yoktur. İşlemci üzerindeki iki kol sırayla çalışır.
2. Başlatıcı P21 kilidini, P542 makbuzunu, girişleri, kontrol adreslerini ve yapay sınamaları doğrular. Öğrenme için P21 iç grup 0 ve P17 yardımcı tablosu kullanılır. Her kol aynı hedefleri aynı sırada görür. Ayarlar P21 iç eğitim tarifinden gelir. Yardımcı çapraz entropi katsayısı 0,02, eşli kayıp katsayısı 0 ve L2 katsayısı 0,000001.
3. `runs` altında zaman damgalı klasörde günlük, durum, her kolun ağırlıkları, özellik sözlüğü ve model kimliği saklanır. Öğrenme günlükleri 20 amaç fonksiyonu çağrısında bir güncellenir. Yarım kalan bir kol sıfırdan başlar. Tamamlanmış, kimliği ve dosyaları doğrulanmış kol aynı hazırlıkla yeniden kullanılır.
4. İki kol tamamlandıktan sonra yalnız ayrılmış üç iç roldeki 20.927 P21 örneği puanlanır. P435 ve P436 geçmişi ile P541’deki kararlar öğrenmeyi yönlendirmez. Birincil sonuç için iç değerlendirme rolü kullanılır. P21’in kayıtlı iç ağırlıkları yalnız ek karşılaştırma sağlar.
5. Başarılı koşu `SONUC.md`, `result.json`, `karsilastirma.tsv`, `belgeler.tsv`, `kararlar.tsv.gz`, `panel_908.tsv`, `kontrol_100.tsv`, `a2_plani.json` ve makbuz üretir. Koşu öncesindeki kontrol listeleri değişmez. A2 için yalnız eşleme planı üretilir.

A3 çağrısı `a23.runtime.Scorer` arayüzüyle uyumludur. Yerel ağırlıklar ve komşu ağırlıkları ayrı toplanır. Ek sütunlar P21’in mevcut model alanından sonra yer alır. Özgün sözcükler, sıra ve kanonik yollar dışında veri alınmaz. Eğitim için başvuru sırası ve etiketler ayrı doğrulanır.
