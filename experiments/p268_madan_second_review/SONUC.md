# P268 · Farklı belgelerde “-madan / -meden”

15 Aralık 2026 · [12 inceleme kartı](INCELEME.md) · 11 öneri (yerel kayıt) · [Özet](summary.json) · [Makbuz](receipt.json)

**İkinci gruptaki 12 TRAIN konumunun 11’inde olumsuz zarf-fiil yolunu öneriyorum.** B06’da “komut”un özne mi nesne mi olduğu açık kaldı. [P267’deki dört öneriyle](../p267_madan_label_draft/SONUC.md) birlikte ilk 50 konumun 15’i için ajan taslağı var. Kalan 35 konuma yeni hedef atanmadı. Kaynak, eğitim etiketleri ve model değişmedi.

## Aynı sözcük farklı belgelerde nasıl kullanılıyor?

Her çiftte iki ayrı belge, iki farklı cümle ve farklı bağlam imzaları var. Her iki konumda da aynı kökten gelen adlaşma ve zarf-fiil yolları mevcut. Sözcüğün yazılışı tek başına karar vermeye yetmiyor.

| Yazılış | İlk kullanım | Diğer belgedeki kullanım | Kararın sınırı |
|---|---|---|---|
| koymadan | R091 · 3.196 · P267 · Hiç yağ eklemeden pişirmek | R092 · 3.350 · Borçlanarak finansman sağlamak | İkinci örnekte o işlem için sermaye konmuyor. İlerisi hakkında bilgi yok. |
| kıpırdamadan | R097 · 1.2 · P267 · Hareketsiz durmak | R098 · 1.15 · Hareketsiz halde dinlemeye başlamak | R098’de yalnız başlangıç anını biliyoruz. |
| ayırmadan | R009 · 1.3 · Gözünü Dick’ten ayırmadan kendini kollamak | R011 · 3.210 · Gözlerini penaltı noktasından ayırmadan fısıldamak | İkisinde de bakış sürüyor. R010’daki “ayırmadan önce” işlem sırasını anlatıyor. |
| kaybetmeden | R087 · 3.24 · Ümidi koruyarak mücadeleye devam etmek | R088 · 3.165 · Özgünlüğü koruyarak günümüze ulaşmak | Birinde niyet, diğerinde geçmişe dönük bir saptama var. “Vakit kaybetmeden” örnekleri ayrı kaldı. |

İlk iki satırdaki R091 ve R097 yalnız karşılaştırmada kullanıldı. Bu dört çiftteki diğer altı konum P268 önerisi aldı. Hepsi daha önce incelenmiş TRAIN örnekleri. Bu karşılaştırma modelin yeni sözcüklerdeki başarısını ölçmüyor.

## Bir cümlede iki ayrı karar

> İletişim kutusunu herhangi bir eylemde **bulunmadan** kapatabilirsiniz, ancak çakışmayı **çözmeden** listeden çıkamaz …

- **R022 · 2.1.706/5** için işlem yapmaksızın kapatmaya izin veriliyor. “Eylemde bulunmak” bağını taşıyan `bulun` kökü korunuyor. Dört adayın ikisinde görülen `bul + VOICE_PASS` yoluna geçilmiyor.
- **R128 · 2.1.706/10** için çakışmanın çözülmesi çıkışın ön koşulu. Koşulla zaman sırası birlikte yorumlanabildiği için bu konum açık kaldı.
- **R129 · 3.245.8/7** başka belgede “üretmeden” ile “çözmeden”i yan yana getiriyor. Eleştirilen tutumda iki iş de atlanıyor. Burada zarf-fiil önerdim.

R022 ve R128 aynı bağlam imzasını taşıyor. Konumu belirlerken cümle kimliğiyle birlikte sözcük sırasını kullandım. R129’un önerisi de aynı yazılıştaki R128’e aktarılmadı.

## Diğer dört konum

| Konum | Karar | Gerekçe |
|---|---|---|
| B30 · söylemeden | Zarf-fiil | Sondaki “söyledi” olayı anlatan kişiye ait. Yan cümledeki kişi o sırada konuşmuyor. |
| R012 · bakmadan | Zarf-fiil | “Ne rakibe, ne hakeme” bakışın iki olası yönünü veriyor. İkisinin de dışlandığı bir istek anlatılıyor. |
| R134 · çıkmadan | Zarf-fiil | “Hiç dışarıya” ve “aylarca” ikamet boyunca çıkılmadığını gösteriyor. Dört aday içinde mevcut `çık` fiili korunuyor. |
| B06 · uygulamadan | Açık | “Komut uygulamak” daha doğal görünüyor. Menüyü kapatan özne belirtilmediği için “komut”un özne olması ve “uygulamadan”ın yazılıma bağlanması olasılığını elemedim. |

B06 ile B07’de P15’in doğrudan “uygulama + dan” ad yolu P21’de bulunmuyor. B07’de yazılımdan denetim üretmesi isteniyor. B06’da böyle bir ilişki açıkça kurulmamış. Aday eksikliği B06’daki iki yorumu tek başına ayıramıyor.

## Kayıt ve sınırlar

Karşı okumalar (yerel kayıt) kararlar yazılmadan önce kaydedildi. P265 ve P266’nın ilk notları ile eski hedefler bu aşamada biliniyordu. İnceleme dosyası (yerel kayıt) 11 belge, 12 cümle ve 10 yazılıştaki 12 konumu içeriyor. Ayrıca yalnız karşılaştırılan 28 konuma P267’deki durumlarıyla yer veriyor.

Her öneride P15’teki iki tam çözümleme ile P21’in aynı eğitim konumundaki iki anahtarı kontrol ettim. Kayıtlı `VN_MA + CASE_ABL` yerine `CONV_MADAN` öneriliyor. Kök, kök türü, kök kimliği, önceki ekler ve yüzey aynı. Fiziksel yollar (yerel kayıt) P267 önbelleğinden alındı. [Kartlarda](INCELEME.md) iki çözümlemenin kimlikleri ve ek kayıtları görülebilir.

Bunlar bağımsız insan doğrulaması bekleyen ajan önerileri. P21, A1 sözleşmesi, A2/A3 ve üretim seçimi korundu. Eğitim, puanlama veya yeni deney yapılmadı. Kapalı TEST açılmadı.

## P269 önerisi

Üç koşul örneğini (B27, R023, R128) üç derece örneğiyle (R068, R069, R110) karşılaştıralım. “Çözmeden çıkamaz” bir eylemi gerekli kılıyor. “Fazla para harcamadan” bir miktar harcamaya izin veriyor. Her konum için olumsuzluğun eylemi mi, miktarı mı kapsadığını ve işlem sırasının rolünü ayrı kaydedelim.
