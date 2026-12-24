# P108 değerlendirmesi — 23 Eylül 2026

Deney V:\TurkTokenizer\Deneyler\P108-20260923. Makbuzdaki110dosya/14dış kayıt ve olay SHA yeniden doğrulandı; COMPLETE/PASS. Tek seferlik izin tüketildi, otomatik devam disabled.

P107 temelinde surface.rs phonetic dönüşümünde yalnız tümüyle dönüşüm gerektirmeyen108karakterli ASCII/küçük Türkçe alfabesi için doğrudan String kopyası. P107 son ünlü kısa yolu aynen kaldı. Büyük harf/şapka/birleşik işaret/diğer Unicode eski ifadededir. Kalıcı cache eklenmedi; String tahsisi devam eder.

1.361.984 gerçek dönüşüm kimlik kısa yoluyla,394eski dönüşümle;1.759.807 son ünlü çağrısıyla birlikte eski ifadelerle karşılaştırıldı.1.112.064skaler tekli ve bağlamlı;21.316alfabe çifti;11.664kimlik çifti;20.021özel/rastgele dizi;2084metin/484ayrıntılıaudit,raw/bütçe/edge/cache/SendSync geçti. ID/aday/puan/f32/kayıpsızlık korundu.69cacheistatistiği eşit. TEST kapalı; bağımsız kalite iddiası yok.

84metin tekrar ortancası P107 6.86733420sn→P108 6.64466960sn. Süre düşüşü %3.2424. Eşleştirilmiş üç sürede azalma yüzdeleri [7.694791686508717, 2.304065510248876, -2.3042798767104022]; üçüncü çiftte P108 daha yavaş.
14sıcak toplam P107 45.86925ms→P108 45.14980ms; fark küçük, dağılımlar örtüşüyor.
84native RSS 77.87109→76.92578MiB;private 18.80469→17.83203MiB. Bu koşuda bellek daha düşük; genel RAM tavanı veya bağımsız kazanç garantisi değildir.
BPE toplam 8.22075ms;P108/BPE 5.49218. Salt kodlama çağrıları 34.72885/2.34305ms; çağrı/aktarım maliyeti dahil.

Karar: davranış doğrulaması başarılı; hız etkisi karışık. P108 hemen yeni araştırma temeline alınmadı; P107 referansı korunur, P108 aday olarak saklanır. Bir sonraki anlamlı çalışma daha çok dönüşümlü süreç tekrarıyla P107/P108 etkinliğini sınamak; yeni değişiklik ekleyerek bu belirsizliği örtme.
Kullanıcı tek tek ilerliyor; P109 başlatılmadı. Sonraki deney için kullanıcı yönlendirmesini bekle. Genel BPE üstünlüğü kanıtlanmadı, kararlı P21 değiştirilmedi.
