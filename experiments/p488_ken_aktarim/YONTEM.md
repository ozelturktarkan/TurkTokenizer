# P488 · Sağdaki yüklemi bulma ve kanıtı sınama

P487’de bağlam önerisi gelmeyen “İhtiyar çıkarken”, “Kartepeye çıkarken” ve ‘“Fever Pitch”ini okurken’ için P477’deki bağlar incelendi. Bu örnekler kural tasarımında kullanıldı. Sonuçlar görülmüş TRAIN örneklerinde geliştirme ve gerileme denetimidir. Önceki baş adresine uyum bağımsız doğruluk ölçmez.

## Üç aşama

1. P487’nin son önerisi aynı ham birimler üzerinden yeniden üretilir. 6.834 başlangıç izi P487 kaydıyla tek tek karşılaştırılır.
2. Hareket fiilinden sonraki en fazla yedi sözcükte ilk çekimli yüklem aranır. Önünde bulunma hâlindeki ad ve yalın nesne, yüklemde olumlu yeterlik ile geniş zaman birlikte aranır. Sözcük grubu, arama eksikliği, noktalama veya ilk yüklem geçilmez. “Kartepeye” için aday eklenmez.
3. Sadece alıntı giriş işareti ve açılış tırnağı hedefin hemen sağındaysa sonraki kayıt incelenir. İlk kayıtta alıntının kapanmaması, ikinci kayıtta tek eşleşen kapanış ve iki tarafta da alıntı içeriği gerekir. Alıntı içindeki sözcüklerin çözümlemesi yeni kanıt üretmez. Kapanıştan sonra en fazla üç sözcükte “diye” ile aktarma fiili, aktarma zarf-fiiliyle süreklilik ya da “demekten kendimi alamadım” türünde ayrılma ekli mastar, dönüşlü nesne ve olumsuz yeterlik aranır.

Bağlam havuzu P477’nin kayıtlı 182 satırından oluşur. İlk 153 satır P468 ile aynıdır. Yalnız aynı belgedeki bir sonraki numaralı kayıt kullanılabilir. Başka belgeye, atlanmış kayda veya tasarım adresine geçilmez. Havuz bütün TRAIN metinlerini kapsamaz. Kapanış kaydı yoksa bu kanıt üretilemez. Alıntının iki yanındaki geçerli gruplar kendi kayıtları içinde denetlenir. Korunan ‘Pitch"ini’ biriminin yazımı, sınırı ve adayları değişmez.

## Sayım

Karar işlevi iki ham birim dizisini ve yerel sırayı alır. Birim başına yazım, grup, sözcük durumu, arama tamlığı ve P21 anahtarları görünür. Hedef adresleri, P477 başı, P484 destek kümeleri, ajan tercihleri ve kaynak çözümlemeleri karar işlevine verilmez. Yeni kanıt tüm izlerde aranır. Eski öneri bulunan konumlarda olası çatışma ayrıca sayılır ve mevcut yollar korunur. Yalnız eski ertelemede yeni öneri açılabilir.

İzler kapandıktan sonra K12.1 baş adresi ve P484 yol kesişimi ayrı denetlenir. Yerel ve kayıtlar arası kanıtlar ayrı sayılır. 195 eski öneri, 122 kaynak kontrolü, 42 ek kayıt, 20 diğer fark, 17 kaynak sınırlaması ve 32 ayrı soru izlenir. 198 sorudaki 21 “ederken” iki görevlidir. 177 ayrı adres de raporlanır. Önceki 153 çiftte yalnız CONV_KEN ve COP_WHILE ayrımı vardır. Diğer dokuz çoklu öneride kök, tür, iyelik veya çatı farkı da bulunur. Hiçbir anahtar silinmez veya birleştirilmez.

389 soru içindeki 351 tek yol, altı çoklu soru, 383 bağ uyumu, altı açık ilişki, 24 çift ve yedi eski öneri korunur. 63 kontrol, 95 etkin ek öneri, üç yazım ve 52 eski aday eksiği ayrı tutulur. Bu çalışma ajan taslağıdır. Eğitim, kalibrasyon, P21, etiket, üretim değişikliği ve kapalı TEST kullanımı yoktur.
