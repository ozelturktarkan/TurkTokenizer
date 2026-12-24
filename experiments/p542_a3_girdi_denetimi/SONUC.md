# P542 · A3 girdi ve eğitim verisi denetimi

98 işaretten 2 tanesi kontrollü karşılaştırma adayı. madan_bicimi · ca_bicimi
Yüzey farkı 0, tam arama koşuluna bağlı altı işarette fark 0.
İç A3 öğrenme rolünde ortak ölçüm alanıyla hizalanan 189.091 örnek ve 853.431 aday satırı var.
Yapısal engel kaydedilmedi.

Eğitim veya kalibrasyon başlatılmadı. Bu koşu yeni model başarımını ölçmedi.

## Hedef konumda hesaplanabilen işaretler

| İşaret | Durum | P501 | Gözlenen | Fark | A3 öğrenme örneği | Aday türü veya ek dizisi farklı |
|---|---|---:|---:|---:|---:|---:|
| Ad çekimi var | koşullu | 34.035 | 34.035 | 0 | 15.416 | 15.344 |
| Dış hâl olayı yok | koşullu | 35.307 | 35.307 | 0 | 6.336 | 6.333 |
| Ad biçimsel olarak çoğul | koşullu | 85 | 85 | 0 | 67 | 67 |
| Hedef fiilin olumsuzluğu | koşullu | 2.306 | 2.306 | 0 | 994 | 994 |
| Geniş zaman gövdesi | koşullu | 0 | 0 | 0 | 0 | 0 |
| -madan veya -meden görünümü | doğrudan | 485 | 485 | 0 | 432 | 432 |
| -maksızın veya -meksizin görünümü | doğrudan | 24 | 24 | 0 | 0 | 0 |
| -CA görünümü | doğrudan | 3.135 | 3.135 | 0 | 2.450 | 2.448 |
| Gelecek sıfat-fiil biçimi | koşullu | 578 | 578 | 0 | 508 | 508 |

Üç yüzey işareti doğrudan okunur. Altı aday işareti yalnız görülen anahtarlardan hesaplandı. Tam arama bayrağı çağrıya gelmediğinden bu altı işaret ilk öneriye girmez. Son sütun adaylarla etkileşim fırsatını sayar. Aynı örnekte birden çok işaret bulunabilir. Öğrenme kazancı için karşılaştırma gerekir.

Üç karşıt çift işareti komşu adaylarına ve aralığa bağlı. 44 bağ ve 42 anlam işaretinin mevcut tanımları için doğrudan doğrulanmış bir A3 hesabı yok. Bu satırlarda ölçülmeyen alanlar boş bırakıldı.

## P21 eğitim dosyaları ve roller

| Rol | Belge | Cümle | Uygun | Kaynak adayda | Aday eksiği | Puan dışı | Eski örnek | Hizalı | Aday satırı (hizalı) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ranker_fit | 220 | 24.847 | 265.130 | 257.681 | 7.046 | 403 | 189.155 | 189.091 | 853.431 |
| fit | 17 | 834 | 9.854 | 9.511 | 332 | 11 | 6.754 | 6.743 | 29.577 |
| threshold | 17 | 966 | 10.583 | 10.224 | 318 | 41 | 7.120 | 7.113 | 29.390 |
| assessment | 17 | 854 | 10.324 | 9.957 | 354 | 13 | 7.053 | 7.048 | 31.491 |
| excluded | 11 | 11 | 16 | 16 | 0 | 0 | 14 | 14 | 62 |

Hizalı sütunu P21 örneğini ve P501 uygunluğunu birlikte arar. Yalnız ranker_fit rolü A3 iç öğrenme havuzudur. fit A2 için, threshold eşik için, assessment daha önce görülmüş iç değerlendirme için ayrılmıştır. excluded öğrenmeye girmez.

P21 matrisinde 210.096 örnek, 944.360 aday satırı var. Yeniden hesaplanan özelliklerde 0 satır farkı, kanonik sırada 0 örnek farkı bulundu. 86 tek çekirdekli örnek ayrı kayıtlı.
Kaynak konum sırasıyla matris sırası 68 cümlede farklı. Örnekler cümle ve konumla eşlendi. P21 satır sırası korundu. İlk koşunun doğrulanmış A3 izleri kullanıldı.
P17 yardımcı grubunda 576 örnek, 0 hedef sırası farkı ve 0 iç değerlendirme içerik kesişimi var. Ana ve yardımcı eğitim tabloları birleştirilmedi.

## P541 kararlarıyla ortak adresler

| Kontrol | Adres | A3 öğrenme rolünde | Yüzey işareti | Koşullu işaret |
|---|---:|---:|---:|---:|
| koruma | 6.982 | 6.255 | 810 | 2.733 |
| eski kayıp | 36 | 32 | 0 | 13 |
| uyuşmazlık | 650 | 585 | 7 | 116 |
| çelişki | 100 | 87 | 39 | 2 |
| niteleme | 100 | 91 | 0 | 17 |
| kaynak şüphesi | 152 | 140 | 0 | 53 |
| gain | 17 | 0 | 3 | 2 |
| lost | 83 | 0 | 11 | 11 |
| both_hit | 797 | 0 | 103 | 275 |
| both_miss | 11 | 0 | 1 | 2 |

Paneller örtüşür. lost grubunda eski seçicinin eşleştirdiği 83 yolu kural kaçırdı. gain grubunda kural 17 uyuşmazlığı düzeltti. Bu işaretlerin bulunması yeni bir seçicinin sonucu değiştireceğini göstermez. Kontrol adresleri ve önceki kararlar özellik olarak verilmedi.

## Sonraki karar

Engel varsa önce ilgili girdi farkını incele. Engel yoksa doğrudan işaretleri adayın türü ve olay dizisiyle birlikte, aynı örnekler ve ayarlarla temel seçiciye karşı sınamak için bir deney tasarlanabilir. Her A3 için kendine bağlı bir A2 gerekir. Görülmüş iç veriler bağımsız ölçüm sayılmaz. P21 ve BPE değişmedi.

## Kayıtlar

- aktarim_98.tsv (yerel kayıt)
- isaret_rol.tsv (yerel kayıt)
- roller.tsv (yerel kayıt)
- ortusme.tsv (yerel kayıt)
- kontrol_gruplari.tsv (yerel kayıt)
- risk_908.tsv (yerel kayıt)
- ayrik_ornekler.tsv (yerel kayıt)
- matris.json (yerel kayıt)
- sozlesme.json (yerel kayıt)
- [result.json](runs/20261223T013539949913Z/result.json)
- [receipt.json](runs/20261223T013539949913Z/receipt.json)
