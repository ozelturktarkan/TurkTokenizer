# P472 · Yüklem ve nitelemeyi ayırma

P465’in yedinci dörtlüsünde 34 ana hedef, dokuz K16.2 kontrolü ve altı karşı örnek var. 49 farklı adres 45 farklı TRAIN metninde bulunuyor. P435’te 43 adres ranker_fit, altı adres assessment olarak işaretli. Kullanılan örnekler geliştirme verisidir. İlişki beklentileri ajan taslaklarıdır.

| Dal | Ana hedef | Beklenti |
|---|---:|---|
| K16.1 | 8 | Çekimli gelecek zaman ve yargı sınırı. Soru, başlık, “gibi görünmektedir” ve cümle sonu ayrı izlenir. |
| K16.3 | 5 | Gelecek içerik, iyelikle uyumlu ilgi öbeği ve içerik isteyen ad. Dört beklenti ve bir görüş vardır. |
| K16.4 | 13 | -An, -DIK, -mIş ve geniş zaman sıfat-fiilleriyle nitelenen açık baş. “Karşılanmadığı ve karşılanamayacağı ortamlar” ortak baş örneğidir. |
| K15.1 | 8 | Dört durumda yoksunluk bildiren nitelik ve durum fiili, dört örnekte nitelenen ad |

## Bağın yorumu

K16.1’de hemen önceki ad ögesi, yargının yerel dayanağı olarak kaydedilir. Her örnekte özne olduğu varsayılmaz. “Artacak gibi görünmektedir” içinde sağdaki üst yüklem aranır. Büyük harfli başlığın ardından yeni metne geçiş ayrıca aranır.

K16.3 için içerik adını görmek tek başına yetmez. İyelikli adlaşmış sıfat-fiil yolu ve soldaki ilgi öbeği de aranır. “Artacağı beklentisi” içerik, “artacağı bir dönem” açık adı niteleme beklentisidir. “Euro’nun … artacağı” adresinde yakın ilgi başı puanlanır. Birden çok öznenin tamamını çıkarma sınanmaz.

K16.4’te açık başın önünde niteleyici, sayı veya eşgüdüm bulunabilir. Hâl ekli adlaşmış yan cümleler ayrı tutulur. K15.1’de ad tabanı, WITHOUT olayı ve sıfat sonu ile birlikte bir ad veya durum fiili aranır. “Halsiz halsiz” ikilemesi ve yoksunluk ekinden sonra ayrıca tarz eki alan yollar için sırf yüzeyden nitelik çıkarılmaz. Bu ilişki ipuçları bütün sözcüklerin anlamını kanıtlamaz.

## Kontroller

K16.2 ana gruba katılmaz. Beş “oluşacak”, “artacağı bir dönem”, “karşılanamayacağı ortamlar”, “bulacağınız bölümü” ve “hesaplanacak bölümünü” kontrol edilir. P445’in dört “oluşacak” konumu bu dokuzun içindedir. “Bulacağınız” için kaynakta ad sonu kayıtlıdır. Asıl niteleme bağlantısına göre önerilen sıfat sonunun P21 adaylarında bulunup bulunmadığı ayrı ölçülür.

Altı karşı örnek “Sessizce”, “hareketsizce”, “olabildiğince”, “düşünmeden”, “uygulamadan” ve ikinci “halsiz” konumudur. Burada “düşünmeden” yalnız dört dalın yanlış öneri kontrolüdür. P469’un uzun eylem bağını çözme iddiası yoktur.

P471’in 525 birimine ayrı bir kontrol uygulanır. İki derece ifadesinin ikincisinde arama tamamlandığı hâlde baş adaysızsa ve ardından ek-fiil geliyorsa, yalnız ham konumlar kaydedilir. Kısmi adres, tam eşleşmeye eklenmez. “Anii” için yeni aday veya yazım üretilmez. 26 eski bağ ve yedi kontrol izlenir. Önceki iki CALIB kaydı yalnız bu eski izler içinde yer alır.

## Ölçüm

Tarama yalnız ham sözcük dizileri, donmuş P21 yolları ve P416 bağlam işaretlerini kullanır. P453 yordamı önbelleği, gerektiğinde sabit motoru kullanır. P416’nın 55 ayrılmış adresi dışarıda kalır. Hedef listesi, kaynak ve tercih anahtarları ile beklenen adresler izler yazıldıktan sonra okunur. Kapsam dışındaki öneriler ana paydaya katılmaz.

Görev, ilk adres, tam bağ, dayanakların kaynak desteği ve hedef yolu ayrı sayılır. Tercih paydası o adayın bulunduğu konumları içerir. Kaynak veya tercih adayı yoksa durum ayrıca kaydedilir. Bütün adaylar korunur. P21, etiketler ve üretim değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanılmaz.
