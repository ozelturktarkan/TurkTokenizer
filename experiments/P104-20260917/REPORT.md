# P104 — Kural sabitlerini kopyalamadan karşılaştırma

P103 üzerine yeni rule_literal.rs eklendi; rule_context.rs içinde yalnız test çağrısı yönlendirildi. Donmuş rule_data.rs ve rule_values.rs aynıdır. Her koşulda Lit::value ile yeni String/Vec oluşturmak yerine Lit ve Val içerikleri ödünç alınarak karşılaştırılır. Hiçbir kural, aday, arama sırası, sınır, ID, puan veya f32 işlem değişmez. lib.rs yalnız modül ve cfg tanı girişleri ekler.

Önemli eşitlik ayrıntısı: Bool/Int dönüşümü yalnız üst karşılaştırmada uygulanır; iç içe List elemanları eski derived Val equality gibi tür bakımından sıkıdır. Set/List ayrımı, substring, ilk tekrar anahtar, eksik alan, bilinmeyen işlem ve hata türü/metni korunur. Yeni kalıcı önbellek veya normalize kural tablosu yoktur.

Ayrı cfg tanı derlemesinde 2084 metindeki 2438492 gerçek predicate sonucu eski tahsisli uygulamayla birebir doğrulandı. Sentetik çapraz kontrol 242172 karşılaştırma içerir: 51963 hata, 121086 eksik alan, 80724 liste bağlamı. Her donmuş literal ve ek Null/Int/nested/Unicode/Set olguları kapsanır. Tanı derlemesi ölçümlere dahil değildir.

Üç kolda 86 raw, 288 sınır bütçesi, 86 aday, 32 tam edge analizi ve bütün raw arama iş sayaçları eski donmuş referansla aynı. Normal 2084 encode-only/full ID/wire/UTF8/P84 açılım; 484 tam aday/puan/karar; 48 smoke, 56 cache audit; 444 bağlam/bütçe, 6 clear, 1100 tahliye ve Send+Sync geçti. Sınıflandırıcı olasılıkları 1e-5 içinde. Kapalı TEST kullanılmadı; mevcut veri geliştirme/regresyondur.

| Kol (baseline=P103) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 46.380 | 46.384 | 1.708 |
| fast | 46.167 | 46.512 | 1.671 |
| bpe | 8.202 | 7.907 | 0.142 |

3 taze süreç/kol; ilk+20 sıcak, erken 9 ve son 18 ölçüm ortancası. Kollar seri/dönüşümlü; ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi.
P103/P104 sıcak hız oranı 0.997; P104/BPE süre oranı 5.883.
84 metin P103 ilk/tekrar 10.601/10.478s; P104 10.568/10.447s. Tekrar hız oranı 1.003.

14 metin native sıcak RSS/private P103 39.480/11.133MiB; P104 39.539/11.219MiB.
84 metin tekrar native RSS/private P103 77.449/18.184MiB; P104 77.090/17.863MiB.
Host ölçümleri ayrı ham alanlarda; tahsis azaltımı doğrudan RAM veya genel hız üstünlüğü sayılmaz.

69 eşleşmiş ölçümde candidate cache sayaç/payload eşitliği: True. Mevcut 4MiB/1024 sınırı korunur. Panel wire hashleri aynı: 15940 konum/77913 byte; 14 metin TürkTokenizer 755 konum/3850 byte, BPE 798 konum/3192 byte. Daha az konum daha az byte veya yüksek doğruluk demek değildir. BPE'ye genel üstünlük ve bağımsız kalite artışı kanıtlanmadı.

P103'ün üç eşleşmiş panel tekrarındaki küçük fayda ile üretim temelinde tutulma kararı results/previous-assessment.json içinde; sıcak ve bellek etkileri karışıktır. Seçili P21 ve önceki bütün makbuzlar korunur.
Sonraki adım: Assess P104 exact borrowed predicates against P103 on first/steady/panel/memory and preserve the validated fallback. The remaining cold cost is dominated by search expansion; next instrument its transition/surface/context/predicate sub-stages with counted calls and contemporaneous uninstrumented controls before a larger change. Nested times must not be added. Keep fixed candidates/scores/IDs/f32 and closed TEST; independent overall BPE superiority remains unproven. Continue through completion controller.
Gerçek süreç bitişi completion controller ile aynı göreve devam olayı üretir; teslim makbuzu events/P104-20260917.json içindedir. Heartbeat PAUSED; aynı kapsam onayı tekrar gerekmez.
