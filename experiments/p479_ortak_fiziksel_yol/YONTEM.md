# P479 · Aynı adresteki iki kararın desteklediği yollar

P478 sonunda 389 sorunun 383’ünde ilişki uyumu, 304’ünde uyumla birlikte tek desteklenen hedef yolu var. Çoklu yol kalan 53 soru 50 adrese ait. Aynı adresteki görevlerin birbiriyle tutarlılığını sınamak için önceki kararların tam P21 anahtarları kullanılır.

## Girdi ve kapsam

- P466–P474’ün 6.834 kayıtlı karar izi 5.913 ayrı adreste bir araya getirilir. P466’nın 27 sözcük dışı biriminde karar izi yoktur. Adresin yanında cümlenin bütün birimleri, sıra, yazım ve aday anahtarları denetlenir.
- P466 ve P467 için sonraki karşılaştırma, P468 için P477, P469 için P478, P470–P473 için bir sonraki karşılaştırma, P474 için kendi son kararı kullanılır. P477’deki 14 koruma öncekiyle aynıdır. P478’in 13 ek taraması P469’un kararlarına katılmaz.
- Tarama yalnız kayıtlı birimleri ve kararları okur. Soru adresleri, beklenen sonuç, ajan tercihi ve kaynak yolu puanlamaya kadar taramaya verilmez. Aynı sözcük başka bir adreste veya aynı adreste farklı cümledeyse karar taşınmaz. P416’daki üç yazım önerisi ve 52 eski aday eksikliği dışarıda kalır.

## İki ortak görev

“Ederken” bir yandan “devam etmek” gibi bir birleşik eylemin parçası olabilir, diğer yandan bir zaman bağı kurabilir. K10.2 ve K12.1 farklı sözcüklere bağlanabilir. Bu iki dayanağın aynı olması beklenmez. İkinci çiftte içerik ilişkisi (K16.3) ve edilgen çatı (K17.2) aynı hedefin yolunu sınırlar.

Yalnız bu iki dal çiftinden biri iki farklı pakette etkinse ve aramalar tamamsa ortak anahtarlar alınır. Ek sırası, sözcük türü geçişleri ve sonuç türü dahil tam anahtar eşitliği aranır. Ortak anahtar yoksa çelişki kaydedilip eski destekler korunur. Eksik kanıtla, aynı dalın tekrarıyla veya üçüncü bir görevle daraltma yapılmaz. Birden çok ortak yol varsa hepsi saklanır. Hiçbir ilişki, baş, aday, kök, ek veya ID değiştirilmez.

## Sayım

- 24 çift görevli adres 48 soru içerir. 21 “ederken” ile “karşılanmayacağı”, “düşürüleceği” ve “tamamlanamayacağı” bu gruptadır. Çiftlerin bazılarında bir görev zaten tek yola inmiştir.
- Çiftler dışındaki 29 tek görevli çoklu adres ayrı ölçülür. Kalan 312 soru da dahil olmak üzere aynı 389 soruda önceki ve sonraki destek karşılaştırılır. Diğer çakışmalar ayrıca listelenir.
- İlk sayımda ilişki uyumu ve fiziksel hedef ölçümü olan sorular için tek yol, çoklu yol, kaynak ve ajan tercihi ayrı tutulur. Birden fazla kabul edilebilir tercih varsa herhangi biriyle kesişme yeterlidir. Çiftte iki tercihin desteği her iki soruda da destek olmasıdır. Farklı tercihler aynı çoklu kümede kalabilir.
- Eşleşmeyen altı soruda ve yalnız ilişki ölçülen örneklerde yeni başarı yazılmaz. İki baş ve dört çatı eksiği ayrı kalır. P478’de kaynak yolunun desteklenmediği 17 örnek ayrıca kaynak tablosunda (yerel kayıt) bulunur.

Bu denetim önceki TRAIN kararlarını kullanır. Tek yol kalması tek başına doğruluğu kanıtlamaz. Yeni veri, etiket değişimi, eğitim, kalibrasyon, üretime aktarım ve kapalı TEST yok.
