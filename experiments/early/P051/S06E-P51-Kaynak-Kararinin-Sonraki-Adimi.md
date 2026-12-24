# P51 — Kaynak kararının sonraki adımı

Ek kamuya açık kaynak taraması, seçili 15 Pardus metnine uygulanabilecek tam lisans sürümünü veya PHP alıntısının kullanım dayanağını sağlamadı. Aynı sorguları tekrarlamak yerine mevcut yedek havuzunun yeterliliği hesaplandı ve P50’deki yayıncı sorusu gönderime hazır yerel e-posta taslağına dönüştürüldü.

**Öneri: mevcut 84 metni koruyup yayıncı açıklamasını almak.** Alternatif kaynak seçimi etkinleştirilmedi. P21, ham metinler ve incelemeci kayıtları değişmedi.

## Yedekler neden doğrudan çözmüyor?

P47’deki 633 kayıt ve aynı ön inceleme kayıtları kullanıldı. Önce özgün 84 belge seçimi ve ham hash’leri yeniden üretildi. Sonra yalnız bir senaryo için bütün Pardus adayları dışarıda bırakıldı; mevcut ana alan atamaları, 3601 tohumu, hash sırası, küme genelinde tek kaynak ailesi ve yayıncı başına alan başına en fazla 3 belge kuralı korundu.

| Alan | Bu senaryodaki belge | 12’ye kalan |
|---|---:|---:|
| Sıradan Türkçe | 12 | 0 |
| Sohbet | 12 | 0 |
| Teknik metin | 9 | 3 |
| Özel ad / marka | 12 | 0 |
| Yabancı sözcük | 9 | 3 |
| Kod / URL | 11 | 1 |
| Bileşik sözcük | 10 | 2 |
| **Toplam** | **75** | **9** |

69 mevcut belge korunuyor, 15 Pardus belgesi çıkıyor ve mevcut havuzdan 6 yedek geliyor. Bu, yeni 75 belgelik bağımsız değerlendirme kümesi veya onaylanmış alternatif kaynak teslimi değildir. Yedeklerin bireysel kaynak kabulü de yapılmış sayılmaz.

75 sayısı mevcut sıralama kuralının sonucudur; mümkün olan en büyük seçim olduğunu iddia etmiyoruz. Bununla birlikte mevcut ana alan atamalarında teknik metin için yalnız 3 uygun yayıncı bulunduğundan, yayıncı sınırı o alanda en fazla 9 belgeye izin verir. Dolayısıyla yalnız seçim sırasını iyileştirerek 7 × 12’ye dönmek mümkün değil. Alanları yeniden atamak, yayıncı sınırını değiştirmek, daha küçük bir küme benimsemek veya yeni kaynak toplamak ayrı bir yöntem kararı olur; hiçbiri sessizce uygulanmadı.

Senaryonun belge kimlikleri, 6 yedek ve üst sınır hesabı `results_architecture_p51/reserve-capacity.json` içinde. Yeni model çıktısı veya başarım bilgisi bu hesapta kullanılmadı.

## Ek araştırmanın sınırı

[Pardus forum hizmet şartları](https://forum.pardus.org.tr/tos) SSS ve gizlilik sayfalarına yönlendiriyor; görülen metinde sürümlü CC bildirimi yok. Ek sorgularda çıkan Mert Gör ve Ömer Kurt yazılarının sürümlü lisans bildirimleri kendi yazılarına/yazarlarına ait; seçili 15 makaleye taşınmadı. Erişilemeyen sayfalar içerik veya izin kanıtı sayılmadı. Vargonen için P50’de saptanan başka sitenin ana sayfasına yönlendirme durumu yeni bir izin belgesiyle çözülemedi.

Bu, kanıtın hiçbir yerde bulunamayacağı iddiası değildir. Bu turdaki sınırlı sorgu ve sayfa kontrollerinin sonucu `training_controls/architecture_p51/research-observations.json` içinde kayıtlı. 15 açık durum korunuyor; sürüm veya hak sahibinin izni tahmin edilmedi.

## Doğrulama

Özgün 84 belge/hash eşleşmesi, 75 belgelik varsayımsal seçimin yayıncı/aile sınırları, kaynak adresi kanıtı ve e-posta içeriği kontrolleri geçti. Önceki sürüm makbuzları doğrulandı. Ham metin değişikliği, kaynak seçimi değişikliği, yeni model çıkarımı, eğitim, insan onayı üretimi veya kapalı TEST erişimi yok.
