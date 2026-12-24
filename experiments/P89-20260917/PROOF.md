# P89 gerekli ek koşulunun gerekçesi

Filtre bir adayı kabul etmez. Yalnız mevcut surface::prefix fonksiyonunun true dönemeyeceği satırları atlamayı dener. Aday ağacı, sözlük ve kurallar sabittir; başarılı çocukların sırası, görülen durumlar ve arama bütçeleri korunmalıdır.

Normal dal: surface = değişmiş_kök + ek. target.starts_with(surface) doğruysa target.contains(ek) de zorunlu olarak doğrudur. Değişmiş kökün nasıl hesaplandığını varsaymak gerekmez.

İstisnalar: Boş ek her zaman geçirilir. TAM_IMP ve COP_PRESENT morfemini içeren satırlar, kök varyantı ve ye/yi özel dalları nedeniyle her zaman geçirilir. VERB çıkışlı satırda ek a/e ile bitiyorsa mevcut ileri bakış son ünlüyü ı/i/u/ü + yor biçimine çevirebilir. Filtre bu dört ihtimalin hepsini geçirir; ünlü uyumunu filtreyle seçmez. Kalan prefix dalları yoktur; bu gerekçe frozen surface.rs kaynağına bağlıdır.

Üretim kolu yalnız arama döngüsünde filtreler; replay aynı apply fonksiyonunu çalıştırır. İş/audit sayaçları daha az apply çağrısı nedeniyle değişir. Çıktının visited_nodes ve search_complete değerleri ise aynen kalmalıdır. Zamanlama sayaçları doğal olarak değişir.

Denetim kolu her atlanan eski apply çağrısını yine çalıştırır. Some(step) veya hata alırsa deney durur. Kayıtlı ham analizler (86 normal, 288 bütçe), adaylar ve 2.084 metinde aynı sonuçlar ayrıca kontrol edilir. Bu yeni bağımsız doğruluk ölçümü değildir.

Hata kapsamı: Dış arayüzdeki UTF-8/JSON/ID denetimleri ve model bütünlük doğrulaması korunur. Bu optimizasyon bozuk veya araştırma arayüzünden elle oluşturulmuş iç Lexeme/Node/Row durumlarına genellenmez. Donmuş morfemlerin hata üretebilecek MID biçimleri test edilir. Modelin geçerli olduğu alanda eski apply hatası görülen hiçbir dal sessiz geçilemez; oracle bu koşulu kontrol eder. İnceleme sırasında bulunan herhangi bir karşı örnek filtreden çıkarılmalı veya deney reddedilmelidir.
