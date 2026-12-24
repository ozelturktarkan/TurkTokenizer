P138 — P10→R2, olay / nesne kanıtı / soru
BASLAT.cmd'ye çift tıklayın. Yönetici yetkisi gerekmez. Mevcut P131 N ile 8 arşiv kontrolü tamamlanır, ardından 24 karma girdi çalışır. Toplam 32 çağrı. Başarı veya hatada pencere açık kalır.
DURUM.cmd durumu gösterir. KONTROL.cmd veri ve CPU kod kontrollerini tekrarlar. BASLAT.cmd --start-check model yüklemeden makine kaynaklarını denetler. DURDUR.cmd durma talebi yazar. Eğitim komutu yoktur.
Arşiv sapması, hata veya durdurma halinde kısmi çıktı korunur. Aynı pakette otomatik tekrar veya sonuçların üzerine yazma yoktur. Hata olursa logs/console.log ve results/partial.json incelenir.
Veri: data/inputs.jsonl (metinler, seçenekler, tokenlar, yerleşim, kaynaklar). data/archive.json yalnızca sekiz P136 kontrolünün beklenen değerleridir. Kodlar olay/kanıt/soru sırasıyla R=resim, T=tahta. B=Belirtilmedi, C=ressam.
Sonuç: results/SONUC.txt ve results/summary.json; tüm ham tahminler results/predictions.jsonl. Karma hücreler bir doğruluk testi değil, model tercihi tanısıdır. SF nesne aralığı nesne sözcüğüyle birlikte değişir.
