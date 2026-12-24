# P435 · TRAIN referansı ve P21 adayları

27.512 cümlede 364.498 konum ve 306.349 harf veya rakam içeren sözcük var. Tam sözcük olarak eşlenen, sınırdan geçen, temsil edilebilen ve araması tamamlanan **300.059** konumun **287.390** tanesinde referans anahtarı adaylar arasında. **12.669** tanesinde yok. Bu ikinci grubu seçici hatası saymadım.

## Kaynak sözcükler

| Birbirini dışlayan durum | Konum |
|---|---:|
| Tek aday ve referansla aynı | 77.380 |
| Birden çok aday içinde referans var | 210.010 |
| Aday yok | 4.619 |
| Başka kökler var | 2.749 |
| Kök var, kök türü farklı | 4.427 |
| Kök ve tür var, yol farklı | 874 |
| Tek birimle örtüşmüyor | 863 |
| Morfolojik birim dışında | 4.275 |
| Sınır veya veri ayrımı engeli | 59 |
| Kaynak hedefi yok | 861 |
| Temsil dışı kaynak etiketi | 232 |
| Önbellekte yok | 0 |
| Arama tamamlanmamış | 0 |

P21’in kayıtlı eğitim örnekleri 210.096 konum içeriyor. Bunların 86 tanesi eski izdüşüm kayıtları. P20’nin fiziksel tanıkla kaydettiği tek çekirdekli 128 konum kaynak sözcük tablosunda bölünmüş grubunda kaldı. İkinci kez eklenmedi.

## Kayıtlı iç öneriler

İç geliştirmede daha önce puanlanan 32.385 kaydın 28.946 tanesinde öneri referansla eşleşti. **746** tanesinde geçerli aday listesinde referans varken başka yol önerildi. 0 tanesinde mevcut referans için öneri yok. 1.539 tanesinde referans yolu bulunmuyor. 1.154 konum karşılaştırma kapsamı dışında. Bunlar kayıtlı iç seçici önerileri. A2 kabulü ölçülmedi.

## Bağlar

| Küme | Bağ | Çift uyumlu | Yalnız sol | Yalnız sağ | İkisi de ayrı | Başka birleşim | Karşılaştırılamıyor |
|---|---:|---:|---:|---:|---:|---:|---:|
| P434 | 3.532 | 2.779 | 276 | 245 | 98 | 6 | 128 |
| 34 uyarı | 34 | 4 | 18 | 2 | 8 | 0 | 2 |
| Sol rakip ve dış hâl | 86 | 4 | 0 | 79 | 3 | 0 | 0 |
| P429 | 29 | 0 | 0 | 13 | 16 | 0 | 0 |

İkinci ve üçüncü satır ilk satırın alt kümeleridir. İki uçtaki anahtarın aynı aday çiftinde bulunması, sözdizimsel bağın doğruluğunu kanıtlamaz. P417 kontrolleri aşağıda ayrı tutuldu.

- Yazım önerileri (3) · 1 no_label, 1 empty, 1 multiple
- Eski aday eksiklikleri (52) · 52 empty

20 sınama geçti. Eski TRAIN kayıtları ile sınırlı bir ajan incelemesidir. Bağımsız değerlendirme yapılmadı. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

[Sayımlar](runs/20261218T022834536004Z/result.json) · Konumlar (yerel kayıt) · Bağ tablosu (yerel kayıt) · Ana bağlar (yerel kayıt) · Kontroller (yerel kayıt) · Denetim verisi (yerel kayıt) · [Makbuz](runs/20261218T022834536004Z/receipt.json)
