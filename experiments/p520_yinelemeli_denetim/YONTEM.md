# P520 · Önceden belirlenen karşılaştırma

## Tek geçiş

P501 işaretlerini ve P508’in eksiksiz P21 aday anahtarlarını aynı TRAIN sırasına bağla. P502’nin 18 dalının bağlam önerilerini yeniden çıkar. İyelik kişi çiftlerini aynı anahtarlardan oluştur ve P514 listesini doğrula. P514–P517 kişi ipuçlarını sırayla üret. P518’in yerel koşulunu, ardından P519’un öbek ve yüklem yordamını uygula. P518’in belgeler arası tanık varyantı bu deneyde yer almıyor.

P501’deki 364.498 konumdan 295.907’si ortak karara uygun. 55 yazım ve aday kontrolü bu kapsamın dışında. P514’ün 807 eski konumu kişi zincirinden ayrı tutulur. P502’nin özgün kapsamı korunur. İki kapsamın kesişimi, ortak kapsam dışındaki kişi kayıtları ve hem kişi incelemesi hem dal oyu bulunan konumlar ayrı sayılır. Karar yoksa boş liste, çelişki varsa tek ünlemli liste, aksi durumda sıralı tam P21 anahtarları saklanır.

## Koşullar

| Kod | Yerel veya geniş yöntem | Dal kanıtı | P517 kişi kısıtı |
|---|---|---|---|
| A | P518 yerel | Yok | Ek kısıt yok |
| B | P519 öbek ve yüklem | Yok | Ek kısıt yok |
| C | B | Yok | Var |
| D | B | P502 ortak | Var |
| E | B | P502 yol | Var |
| F | A | P502 ortak | Var |

Kişi kısıtı yalnız P517’nin karar verdiği konumlarda kullanılır. Önceki kişinin desteklediği özgün aday çiftlerinin aynı taraftaki yolları saklanır. Kişi tek başına tam yol önerisi üretmez. İki yöntem öneri verirse tam anahtarda kesişim aranır. Dal içi çelişki, iki yöntem arasında ayrışma veya kişi kısıtına uyan yol kalmaması seçim üretmez. Çoklu öneriler ayrıca tutulur. Eski model seçimi hiçbir koşulda değişmez.

## Yineleme ve hız

A → B → C → D → E → F → A sırası sabittir. Her adımda iki ayrı hesap yapılır.

1. Karar birleştirmesini 295.907 konumun tümünde yeniden yap.
2. Önceki karar dizisini kopyala. Değişen koşullarla ilişkili adresleri indeksten seç ve yalnız bunları yeniden değerlendir. Öbek ve yerel önerinin farklı olduğu, dal oyu olan veya kişi kısıtıyla önerinin buluşabildiği konumlar ayrı dizinlerdedir. Bu seçim kaynak etiketini kullanmaz.

Her geçiş üç kez ölçülür. İşlem sırası dönüşümlüdür. Tam ve artımlı diziler her tekrarda bütün konumlarda karşılaştırılır. Tek fark bile sonuç çıkarmayı durdurur. Son A ilk A ile aynı olmalıdır. Geri dönüş maliyete dahildir. İzlere tam karar dizilerindeki boş olmayan girdi satırları yazılır. Boş girdilerin sonucu daima boştur.

Hız raporunda geçişlerin ortanca süreleri toplanır. Artımlı sürede adres seçimi ve dizi kopyası vardır, indeks kurma ayrıca bir kez eklenir. Ortak tarama ve ilk A maliyeti iki toplama da birer kez eklenir. Bu hesaplar gerçek koşunun üç tekrarlı duvar süresinden ve iz sonrası denetimden ayrılır. İşlemci ve süre örnekleri `girdiler.json` içinde saklanır. Eski koşuların süreleri birbirine eklenmez.

İndeks yalnız bu altı sabit karar birleşimi için geçerlidir. Bir kök, aday, öbek sınırı veya kanıt çıkarma algoritması değiştiğinde aynı kısa yolun güvenli olduğu varsayılmaz. P520 kendi kendine kural yazmaz, model eğitmez ve süresiz döngü kurmaz.

## İzler kapandıktan sonra

P502 ile dal oylarını ve her iki koşulun adaylarını anahtar düzeyinde karşılaştır. P514–P517 kişi kararlarının tamamını, P518 yerel ve P519 birleşik önerilerini kayıtlı izlerle doğrula. Geçmiş kararların yeniden üretilememesi koşuyu durdurur. Aynı izleri P435 kaynaklarıyla eşleştir. Yalnız kaynak yolunun adaylar arasında bulunduğu tek öneriler doğruluk paydasına girer.

- `turlar.tsv` tek, çoklu, sessiz ve çelişkili adresleri verir. A’ya göre yeni doğru, doğru kaybı, yeni yanlış ve yanlışın ortadan kalkması ayrı sayılır. Yanlışın ortadan kalkması ertelemeden de kaynaklanabilir. Eski seçiciyle ortak paydada düzeltilebilecek ve bozulabilecek kararları ayrıca oku.
- `koruma.tsv` eski 1.834 uyumlu kişiden kaçının tek öneriyle ters düştüğünü, 41 doğru zarfın kaçının kaybolduğunu ve 257 doğru seçici kaydının kaçının riske girdiğini gösterir. Her payda ortak kapsama giren kayıtlardır. Gruplar örtüşebilir.
- `kisi.tsv` dört aşamada kişi sonuçlarını ve ikinci tekilin üçüncü tekile yönelmesini ayırır. `dallar_18.tsv` dal bazında tek ve çoklu önerileri içeren toplamı, kaynak yoluna erişimi, kaynak desteğini ve yanlış tekleri gösterir. Dal sayıları toplanarak tekil konum elde edilemez.
- `degisimler.tsv` A’dan en az bir kez ayrılan adreslerin altı seçenek dizisini içerir. `sureler.tsv` her geçişte yeniden hesaplanan ve gerçekten değişen konumları karşılaştırır.

Bir koşul A’ya göre yeni yanlış ya da doğru kaybı üretirse veya eski seçici ve koruma grupları açısından risk oluşturursa gerileme olarak işaretlenir. Kayıpsız bir iyileşme yalnız sonraki incelemeye adaydır. Bu karar üretim kabulü veya bağımsız insan doğrulaması sağlamaz.
