# P471 · Derecenin hangi ögeye bağlandığını bulma

P465 planının altıncı dörtlüsü P416’nın K01.2, K01.3, K15.4 ve K18.3 dallarını kapsar. Ana grup 27 TRAIN konumudur. Beş TRAIN karşı örneği ve P256’nın iki eski CALIB kaydı ayrı sayılır. Bu 34 kayıt farklı metinler içerir. Önceden görülen veriler ve ajan taslakları kullanılır. Sonuçlar bağımsız doğruluk ölçümü oluşturmaz.

| Dal | Ana konum | Tam eşleşme için beklenen |
|---|---:|---|
| K01.2 | 12 | Dört özellik ve sekiz eylem bağlamında “çok”un başı ve başın işlevi |
| K01.3 | 3 | “Bencillikten çok bir rahibe fedakarlığı”, “yanmaktan çok sönmek” ve “Kayıtlıdan çok kayıtdışı” içinde iki alternatifin adresleri |
| K15.4 | 7 | “Olabildiğince” veya “mümkün olduğunca” ölçüsü, sağdaki derecelenebilir baş ve CASE_EQU adayları |
| K18.3 | 5 | İlk baş, ikinci derece işareti ve ikinci baş. “Hiç hareketsiz ve öyle korkutucu biçimde” bunlardan biri. |

K01.3 ve K18.3 yalnız ilişki bildirir. Fiziksel destek paydası 19 hedeftir. K01.2 için ADV, K15.4 için sıfat-fiil, iyelik ve eşitlik hâli dizisi incelenir. Bu örnekler eşitlik hâlinin ölçü bildiren alt grubunu kapsar. “Bence”, “mahkemece” gibi diğer işlevlere genelleme yapılmaz.

## Karşıt bağlamlar

- Ayrılma tek başına iki alternatif kurmaz. “Yatmaktan çok hoşlanıyordu” ve “elçiliğimizden çok memnun” ana grupta derece olarak değerlendirilir. İki etkinlik, iyelikli ad öbeği veya aynı tabandaki karşıt türetimler ayrıca aranır.
- İki yerel derece için bağlacın iki yanında ayrı işaretler ve başlar aranır. Tek derecenin iki sıfata yayılması bu dala yetmez. Kaynak yolun bulunup bulunmadığı adres uyumundan ayrıca ölçülür.
- “Çok şey”, “çok şeyler”, “çok sayıda”, “sessizce” ve “babaca” beş olumsuz kontroldür. P256’daki “çekmekten çok dürbünle kuşları izlerken” ve “çok taciz ediyorlar” P284’ün yorumlarıyla ayrı CALIB kontrolleridir. İlkinde iki eylem, ikincisinde ad ve yardımcı fiil birlikte aranır. Bu iki kayıt eşik seçimine veya ana puana girmez.

Tarama sırasında yalnız ham diziler, P21 adayları, P416 kuralları ve ayrı kontrol dışlamaları kullanılır. P453 okuma yordamı önbelleği, gerekirse sabit P21’i kullanır. Adresler çıktı ve kontrol ayrımı içindir. Beklenen roller, adresler ve kaynak yolları tarama kapandıktan sonra değerlendirilir. Tüm yollar saklanır.

## P470 karşılaştırması

P470’in 717 biriminde eski puanları kullanmadan ek işaretler aranır. “Kalırlar” için doğrudan çekim, “tesis ederken” için ara niteleme, “teşekkür ederken” için yönelme ve zarf-fiil, “Seyahat ederken” için yönelme ve çoğul emir sınanır. Eski 40 eşleşme, dört erteleme, altı kontrol ve hedef dışı değişimler ayrı raporlanır.

Kapsam dışındaki dört eski öneri karsilastirma.json içinde ayrıca izlenir. “Varsa” için varlık bildiren ek-fiil rakibi güçlü olduğunda fiil önerisi ertelenir. “Olsa dahi” ödünleme olarak işaretlenir. “Devam ettirebilmek” ve “ateş etmişti” için aday desteği karşılaştırılır. Bu dört ek kayıt ana puanı değiştirmez.

P469’da uzak “düşünmeden … dans ediyordu” bağı ve P468’deki diğer açık bağlar bu pakette yeniden hesaplanmaz. P21, kaynak etiketleri ve üretim korunur. Eğitim, eşik ayarı ve kapalı TEST yoktur.
