# P515 · Tekil kişi önerisinin doğrulanması

## Hangi bilgiler karara giriyor?

P514’ün kapalı izleri, özgün aday çiftleri ve 807 adreslik dışlama listesi kullanılır. 19.252 iz için TRAIN cümlelerinin sözcük sırası ve P508 önbelleğindeki adayların eşitliği denetlenir. Karar işlevi yalnız ham sözcükleri, cümle içindeki hedef sırasını, aday çiftlerini ve komşu adaylarını alır. Önceki kişi önerisi birleştirme sırasında kullanılır. P514’ün tam cümle ve pencere örtüşme işaretleri yalnız rapora girer.

İzler kapandıktan sonra kaynak anahtarları, önceki seçimler ve etiket geçmişi okunur. 143 adresin neden seçildiği yeni karar işlevine iletilmez. Araştırma sorusu mevcut örneklerden geldiği için sonuç iç geliştirme ölçümüdür.

## Uzak bağ nasıl sınanıyor?

1. Önceki öneri doluysa iki karşılaştırmada da aynen kalır. Ek işaret çatışırsa çatışma ayrıca kaydedilir. Bitişik “senin” eski yöntemde kalır.
2. Basit karşılaştırma en yakın “senin” yazımıyla hedef arasında bir ile dört sözcük varsa boş karara ikinci tekil önerir. Bu karşılaştırma ek ve öbek sınırlarını görmez.
3. P515 ayrıca “sen” zamirinin ilgi hâli adayını arar. Hedefin özgün ikinci ve üçüncü tekil çiftleri ad veya iyelikli fiilimsi olarak aynı sınıfta buluşmalıdır. Çoğul ad tekil bir sahibin iyeliğini taşıyabilir. Fiilimsilerde sıfır ekle adlaşan yol ile doğrudan adlaşan yol birlikte değerlendirilebilir.
4. Arada yalın niteleyici adayları veya iyelikli fiilimsiden önce bir mastar aranır. “Ne” sözcüğünün soru zamiri ve zarf ya da sıfat adayları birlikte varsa mastardan hemen önce bulunmasına izin verilir. “Senin ne demek istediğini” bu sınamanın geliştirme örneğidir. Hedefin kökü ve adresi kuralda yer almaz.
5. Noktalama, rakip tamlayan, başka bir iyelikli baş, kişi zamiri, yüklem, ilgeç, bağlaç ve eksik ara adaylar bağlantıyı durdurabilir. Hedefte eksiz zarf, ilgeç veya çekimli fiil rakibi de denetlenir. Sağdaki ilk üç sözcükte aranabilen yüklem kişisi yalnız tanısal kayıttır. Örneğin “ilacını içiyorsun” cümlesinde eylemi yapan kişi ile ilacın sahibi farklı olabilir.

## Sekiz uyuşmazlık ve korumalar

[Kaynak incelemesinde](../p514_iyelik_train_aktarimi/KOSU-INCELEMESI.md) yedi uyuşmazlıkta önceki sözcüğün kayıtlı çözümü ilgi hâli taşıyordu. Birinde özel ad dizisi öne çıkıyordu. P515’te `local` ve `owner` adaylardan türetilir. `left_source` ise sonradan eklenen kaynak çözümüdür. Örneğin “blogunuzun adresini” içinde içteki kişi ve dıştaki ilgi ayrı kaydedilir. Sekiz eski üçüncü tekil önerisi ile dokuz eski ikinci tekil önerisi tasarım gereği korunur. Bunlar yeni kazanım olarak sayılmaz. Otomatik etiket düzeltmesi yapılmaz.

126 ertelemede eklenen ikinci tekil önerileri ve 16.726 üçüncü tekilde yeni ters yönler ayrı sayılır. Kapsam kişi önerilen konumların gruptaki oranıdır. Uyuşmazlık oranının paydası o grupta öneri verilen konumlardır. Sıfır payda — ile gösterilir. Süzülmüş satırlar P514’te ortak cümle, pencere, çapraz grup ve tekrar denetiminden geçen 134 ikinci ve 15.872 üçüncü tekildir.

Kayıtlı 19.252 izin 16.869’unda kaynak karşılaştırılan çiftin üyesidir. Kalan 2.383 konumun 140’ında P514 daha önce bir işaret vermişti. Bu 140 kontrol ile daha önce ertelenen dış konumlara yeni gelen öneriler ayrı gösterilir. İzlerde eski seçimin kaynakla eşleştiği 1.805 konumun 1.627’si ana çiftlerde, dokuzu 140 kontrol içindedir. Hiçbir kişi ipucu üretim seçimine uygulanmaz.

Çalışma ajan taslağıdır. P21 kilidi, sözlük, önceki kayıtlar ve eğitim etiketleri korunur. A1–A2–A3 eğitimi, kalibrasyon, model puanlaması, yeni sözlük sorgusu, DEV ve kapalı TEST kullanımı yoktur.
