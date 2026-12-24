# 9/3 erken durdurma önerisi

Bu taslak ileride karşılaştırmak için saklandı. P543’ün onaylanan iki kolunda etkin değil. [P543 planı](plan.json) ve [başlatıcı](BASLAT.cmd) değişmedi.

## P543’te neden bekliyoruz?

P543’te iki kol aynı L-BFGS-B ayarlarıyla en fazla 250 yineleme yapar. Yakınsama koşulları daha önce sağlanırsa işlem biter. Günlüğe her 20 amaç fonksiyonu çağrısında bir yazılan kayıp eğitim verisinden gelir. Bu satırlardan doğrulama başarısı veya art arda kaç kez aşırı öğrenme görüldüğü çıkarılamaz. Her kol bitince ağırlıkları kaydedilir. Yarıda kalan kol yeniden başlar.

## Ayrı bir denemede önerilen düzen

- Her iki kol için yalnızca A3 öğrenme grubunun içinden aynı belgeleri doğrulama için ayır. Belge ve içerik örtüşmesini denetle. Yeni özelliklerin sözlüğünü kalan öğrenme verisinden çıkar. 100 kontrol konumunu, A2 ve eşik gruplarını, 7.053 iç değerlendirme örneğini ve kapalı TEST’i durdurma kararında kullanma.
- Değerlendirme aralığını önceden sabitle. Epoch kullanan bir modelde her epoch sonunda, L-BFGS-B ile yapılacak ayrı denemede belirli sayıda tamamlanmış yinelemeden sonra ölç. Bir yineleme içinde yapılan ara kayıp hesapları sayaçları ilerletmesin.
- A3 için birincil izleme ölçüsü olarak doğrulamadaki doğru adayın ortalama negatif log olasılığını öneriyorum. Düşük değer daha iyi. Tam yol eşleşmesini de raporla. Anlamlı iyileşme ve kötüleşme eşiklerini doğrulama dalgalanmasına göre deneyden önce belirle. Bu taslak sayısal eşik atamıyor.
- İlk geçerli ölçümü başlangıç kaydı olarak sakla. Her kol için en iyi ağırlıkları, özellik sözlüğünü ve model kimliğini ayrı tut. Doğrulama verisi boşsa veya kayıp sonlu değilse ölçüm hatası bildir.

| Değerlendirmede gözlenen durum | Normal sayaç | Joker sayacı | İşlem |
|---|---|---|---|
| Anlamlı yeni en iyi sonuç | Sıfırla | Sıfırla | En iyi ağırlıkları kaydet |
| Yeni en iyi yok, aşırı öğrenme işareti yok | 1 artır | Sıfırla | Normal sınırı denetle |
| Yeni en iyi yok, aşırı öğrenme işareti var | 1 artır | 1 artır | İki sınırı da denetle |

Joker için önerim, önceki değerlendirmeye göre eğitim kaybı anlamlı biçimde azalırken doğrulama kaybının anlamlı biçimde artması. İki kaybı aynı tanımla, sabit örneklerde ve düzenlileştirme cezasını katmadan izle. Tek başına yatay seyir jokeri ilerletmesin. Üç art arda işaret bir durdurma gerekçesi sayılır. Bu kuralın yararını ölçmek gerekir.

Normal sayaç 9’a **veya** joker 3’e ulaşınca dur. Yakınsama veya eğitim bütçesi önce dolarsa da en iyi geçerli ağırlıkları geri yükle. Her değerlendirmede kolu, adımı, iki kaybı, en iyi adımı, sayaçları, kayıt işlemini ve durma gerekçesini günlüğe yaz.

Örneğin normal sayaç 5’teyken yeni en iyi sonuç gelirse iki sayaç da 0’a döner. İki joker işaretinin ardından yatay bir ölçüm gelirse joker sıfırlanır ve normal sayaç artar. Dokuz değerlendirme boyunca yeni en iyi sonuç gelmezse joker hiç ilerlemese de eğitim durur.

İlk denemede sayaçları yalnızca kaydetmek ve eğitimi mevcut sınırına kadar sürdürmek yararlı olur. Böylece 9/3’ün hangi adımda duracağı, o adımdan sonra daha iyi sonuç gelip gelmediği ve ne kadar işlem süresi kazanılabileceği ölçülebilir.
