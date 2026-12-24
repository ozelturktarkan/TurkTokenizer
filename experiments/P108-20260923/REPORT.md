# P108 — Gereksiz fonetik dönüşümü atlama

P107 temelinde yalnız surface.rs phonetic: tüm karakterler büyük harf içermeyen ASCII veya küçük Türkçe çğıöşü ise eski dönüşümün çıktısı girdinin aynısıdır; gerekli String doğrudan kopyalanır. Büyük harf/şapkalı harf/birleşik işaret/diğer Unicode için eski NFC/lower/phonetic ifadesi çalışır. P107 last_vowel, Unicode14 tabloları, kural, arama, aday/puan/ID/f32 aynı. lib.rs yalnız tanı sayacı dönüş boyutu değişti. Kalıcı cache yok; String tahsisi devam eder. Tanı ölçümleri üretim zamanlamasına dahil değildir.


Sentetik kontroller: {'all_unicode_scalars': 1112064, 'scalar_contexts': 1112064, 'accepted_alphabet_pairs': 21316, 'adversarial_and_random': 20021, 'identity_alphabet_pairs': 11664}.
2084 metinde eski ifadeyle tek tek karşılaştırılmış çağrılar: {'last_vowel_fast_calls': 1759807, 'last_vowel_fallback_calls': 0, 'phonetic_identity_calls': 1361984, 'phonetic_fallback_calls': 394}.
86 raw/288 bütçe/86 aday/32 edge tam arama iş sayacı eşitliği,2084 ID/wire/UTF8/unfuse ve484 tam audit,cache,Send+Sync geçti.
Bu bir davranış koruma deneyi; bağımsız morfolojik doğruluk veya BPE kalite üstünlüğü deneyi değil. Kapalı TEST kullanılmadı.

| Kol (baseline=P107) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 45.677 | 45.869 | 1.602 |
| fast | 46.086 | 45.150 | 1.596 |
| bpe | 8.429 | 8.221 | 0.138 |

3 taze süreç/kol, seri/dönüşümlü; ilk+20sıcak; ortak Python/NumPy başlangıcı hariç; OS dosya önbelleği temizlenmedi.
P107/P108 sıcak hız oranı 1.0159.
84metin ilk/tekrar P107 7.4250/6.8673s;P108 7.2958/6.6447s. Tekrar hız oranı 1.0335.
14metin sıcak kodlama P108 34.729ms/BPE 2.343ms; uçtan uca oran 5.4922. Rust çağrı/aktarım maliyeti dahil.

14 native RSS/private P107 39.484/11.168MiB;P108 39.410/11.039MiB.
84tekrar native RSS/private P107 77.871/18.805MiB;P108 76.926/17.832MiB.
Ölçümlerde69 cache istatistik eşitliği: True. Konum ve bayt sayıları değişmedi.

Kullanıcının23Eylül talimatı: tek tek deney. Otomatik devam disabled; P108 sonucu raporlanır, sonraki deney için kullanıcı beklenir. Genel hedef doğrulanmadı; kararlı P21 korunur.
