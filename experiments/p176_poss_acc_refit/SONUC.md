# P176 · İyelik ve belirtme için yeni A3 ve A2

**ÖLÇÜT KARŞILANMADI**

| Aynı DEV birimleri | P21 | P176 |
|---|---:|---:|
| Tüm birimler | 23119 | 23119 |
| Seçicinin kapsamındaki birimler | 566 | 566 |
| Tekil fiziksel referans ek ID’si olan hedefler | 537 | 537 |
| Kapsamda ID referansı çözülemeyen hedefler | 29 | 29 |
| Kapsamda A3 doğru tam yol | 512 | 265 |
| Doğru son ek ID’si yayımlanan hedefler | 408 | 228 |
| Doğru tam yol ve doğru son ek ID’si yayımlanan hedefler | 408 | 228 |
| Bunlardan iyelik | 339 | 185 |
| Bunlardan belirtme | 69 | 43 |
| Çözülebilen hedefte yanlış son ek ID’siyle kabul | 4 | 3 |
| Tüm doğru tam yol kabulleri | 19295 | 19115 |
| Tüm yanlış kabuller | 174 | 175 |
| Tüm referansı belirsiz kabuller | 3 | 3 |

Tam yol ve ek ID’si birlikte doğru olan kabullerde 24 kazanım ve 204 kayıp var. 4 yeni yanlış kabul eklendi, 3 eski yanlış kabul kalktı.

A2 eşiği 0.7140509439894649. CALIB desteği {'fit_units': 323, 'threshold_units': 279, 'threshold_eligible': 279, 'wrong_budget': 3, 'unknown_budget': 0}.

A3 yalnız TRAIN’de eğitildi. Eşik ayrı CALIB belgelerinde seçildi. DEV daha önce kullanılmış geliştirme verisidir. BPE’ye dönen sözcük doğru ek ID’si kazanımı sayılmaz.

Tekil referans ID, donmuş A1’in referans yoluyla uyumlu kodlanabilir fiziksel çözümlemelerinden elde edildi. TRAIN incelemesi ajan incelemesidir. Şüpheli TRAIN örnekleri ve daha önce tasarımda kullanılan kontroller karar ölçütüne girmez.

Yerel CPU süresi 405.6 saniye.
