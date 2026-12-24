# P107 — Türkçe/ASCII son ünlü taraması

P106 temelinde yalnız surface.rs last_vowel: kabul edilen ASCII ve önceden birleşmiş Türkçe karakterlerin tamamı taranır; son ünlü doğrudan bulunur. Herhangi bir başka karakterde eski Unicode14 NFC/lower/phonetic yolu aynen kullanılır. Birleşik işaret, yabancı alfabe veya özel Unicode için varsayım yapılmaz. Unicode tabloları, public phonetic, kurallar, arama, aday/puan/ID/f32 aynı. Kalıcı önbellek eklenmedi; tanı kodu üretim ölçümlerinde yok.

Sentetik kontroller: {'all_unicode_scalars': 1112064, 'scalar_contexts': 1112064, 'accepted_alphabet_pairs': 21316, 'adversarial_and_random': 20021}.
2084 metinde eski ifadeyle tek tek karşılaştırılmış çağrılar: {'fast_calls': 1759807, 'fallback_calls': 0}.
86 raw/288 bütçe/86 aday/32 edge tam arama iş sayacı eşitliği,2084 ID/wire/UTF8/unfuse ve484 tam audit,cache,Send+Sync geçti.
Bu bir davranış koruma deneyi; bağımsız morfolojik doğruluk veya BPE kalite üstünlüğü deneyi değil. Kapalı TEST kullanılmadı.

| Kol (baseline=P106) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 45.036 | 44.060 | 1.662 |
| fast | 45.441 | 44.262 | 1.609 |
| bpe | 8.136 | 7.599 | 0.158 |

3 taze süreç/kol, seri/dönüşümlü; ilk+20sıcak; ortak Python/NumPy başlangıcı hariç; OS dosya önbelleği temizlenmedi.
P106/P107 sıcak hız oranı 0.9954.
84metin ilk/tekrar P106 7.7146/7.1786s;P107 7.3578/6.7710s. Tekrar hız oranı 1.0602.
14metin sıcak kodlama P107 34.088ms/BPE 2.081ms; uçtan uca oran 5.8247. Rust çağrı/aktarım maliyeti dahil.

14 native RSS/private P106 39.449/11.055MiB;P107 39.434/11.098MiB.
84tekrar native RSS/private P106 77.219/18.070MiB;P107 77.508/18.336MiB.
Ölçümlerde69 cache istatistik eşitliği: True. Konum ve bayt sayıları değişmedi.

Kullanıcının23Eylül talimatı: tek tek deney. Otomatik devam disabled; P107 sonucu raporlanır, sonraki deney için kullanıcı beklenir. Genel hedef doğrulanmadı; kararlı P21 korunur.
