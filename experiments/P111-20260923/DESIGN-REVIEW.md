# P111 ön inceleme
Muhalif ayrı inceleme ajanı olarak Rust arama, derleme, doğrulama, A/B, bellek ve karar betiklerini salt okunur inceledi. Ciddi algoritmik engel bulmadı; uzlaşma bilimsel genel başarı kanıtı değildir.
- 32-bit fingerprint yalnız filtre;8bayt packed mmap;fullkey/NUL/hash0/collision/probebound kontrolleri.
- Ek indeks SHA doğrulaması üretim açılışında mevcut streaming Rust fonksiyonuyla; açılış maliyetine dahil.
- Yeni indeksresident, eski lookup ve toplamRustWS beraber sayılır.
- Gözlenen residual+drift+sayfa bütçesi, paired bellek azalmasından düşülür.
- İlk+açılış unresolved sonucu korunmuş performans sayılmaz.
- EX2 fallback None alanları kabul edilir; PID tekrar kullanımı hata sayılmaz. Her ölçüm yeni Native süreci başlatır, ilk geçiş aday cache'i boş olmalıdır.
- BPE hız kolu yerel Rust BPE uygulamasıdır; eski Python/HF ölçümüyle birleştirilmez.
Kullanıcının 'devam edelim dostum' talimatıyla tekP111deneyi; sonra sonuç ve Muhalif incelemesi, otomatik devam kapalı.
