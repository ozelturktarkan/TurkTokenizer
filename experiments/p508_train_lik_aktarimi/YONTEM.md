# P508 yöntem kaydı

## Sabit algoritma ve iki kanıt kaynağı

[P507 kuralı](../p507_lik_yumusamasi/bag.py) doğrudan çağrılır. Ad veya sıfat tabanındaki sekiz fiziksel sert/yumuşak ek çifti, olay, kayıt kimliği, ünlü uyumu ve ünlüyle başlayan devam birlikte gerekir. Tabanı izleyen türetme olayları sınıra dek tüketilir. Kalan ek olayları ve son tür korunur. Özgün anahtar hiçbir aşamada değiştirilmez.

1. P507 ile aynı 423 sorgunun P506’da saklı madde ve tür bilgisi kullanılır. Bir sorguda ad türü yoksa veya özel ad engeli varsa ikinci kaynağa geçilmez.
2. Sorgu dışında, donmuş P21 sözlüğünde bağımsız NOUN girdisi olan -lık, -lik, -luk, -lük sonlu adlar için aynı işlev ayrıca değerlendirilir. Bağlı gövdeler ve özel ad türü kanıt sayılmaz. Bu ikincil ölçüm TDK doğrulaması değildir. TDK ve P21 etiketleri her fiziksel izde ayrıdır. Ana özet iki kaynağın konum bazlı birleşimidir.
3. Biçimsel sınır uygunken ad kanıtı yoksa bu durum ayrıca kaydedilir. Sözlüksüz kesmenin hedefle uyuşması yalnız tanısal sayılır. Özel ad engeli ayrı izlenir. Kanıt yokluğu hata sayılmaz.

P424 ile aynı 66.417 ana TRAIN yazımına 6.061 satırlık fark dosyasından yalnız kesişen kayıtlar uygulanır. Fark yalnızca ilgili satırın yerine geçer. Aday üretimi, yeniden sıralama ve ağ erişimi yoktur. Aday önbelleğindeki sözcükler bir kez işlenir. Hedef veya öneriyle karşılaştırmadan önce ham anahtarlar, fiziksel izler ve [P506](../p506_kok_turetme_siniri/bag.py) karşılaştırma görünümleri kapatılıp özetleri sabitlenir. P506 kesmeleri aynı kanıt kümesiyle hesaplanır. Ölçüm için önceden seçilmiş 91 adres kullanılmaz.

## Kapsam

P435 dökümünde 27.512 cümle ve 364.498 konum var. 300.059 konumda doğrudan hizalanan tam arama ile desteklenen bir kaynak etiketi karşılaştırılabilir. Boş aday, kök, tür ve ek yolu eksikleri de bu paydaya girer. Diğer durumlar ilk sayımda kalır. Her karşılaştırılabilir kayıtta özgün aday sayısı, arama tamlığı, P435 durumu ve varsa önerinin anahtarı doğrulanır. P436 iç öneri dosyası P435 ile aynı adres ve hedef sırasına bağlanır. 28.946 doğru öneri dışlama öncesindeki sayıdır. P435’te kayıtlı doğru öneri A2 kabulü anlamına gelmez.

Aşağıdaki sıralama sabittir. Bir adres tek kez ayrılır.

1. P507’nin 91 adresi.
2. Aynı P21 bağlam imzası veya Türkçe küçük harfe ve NFC’ye dönüştürülmüş aynı sözcük dizisini taşıyan cümlelerin tamamı.
3. P507 hedefiyle aynı yazım ve solunda, sağında üçer sözcüğe dek aynı yerel dizi. Cümle kenarında kısa diziler korunur. Aynı yazım başka bağlamdaysa kalabilir.
4. P435 çapraz iç bölüm işareti. Kalanlar arasında aynı imza ve yuva veya katlanmış cümle ve kaynak sırası yinelenirse TRAIN sırasındaki ilk kayıt tutulur.
5. Kalan P507 eski kontrol adresleri (132, 10 ve 78) ile P416’dan üç yazım ve 52 eski aday eksiğinin birleşimi ayrı sayılır. Kontrol listeleri kesişebilir. Ana gruba eklenmez.

`disarida.tsv` karşılaştırılabilir çıkarımları ve karşılaştırılamaz durumdaki P507 adreslerini kaydeder. `kontroller.json` içindeki ham durumlar, dışlama nedenleri, ayrılan doğru öneriler ve özel gruplar toplamı denetlemeye yarar.

## Koruma ve yeni kök ölçümleri

- Tam eşleşme, türetilen görünüm anahtarının kaynak anahtarıyla bire bir eşitliğidir. Birden fazla fiziksel iz aynı konumu çoğaltmaz. Özgün adayda zaten bulunan, P506 sınırıyla açıklanabilen ve ikisinde de bulunmayan yeni eşleşmeler ayrıdır.
- Yeni rakip, kaynak anahtarından farklı olan ve ham adaylarda veya P506 görünümlerinde bulunmayan bir anahtardır. Doğru öneri olan konumda herhangi bir adaydan ve doğrudan eski önerinin kendisinden gelen rakip ayrı sayılır. Bir konum hem uyum hem rakip gösterebilir. Zorunlu yeniden yazma riski, önceki doğru yolun kendi görünümleri arasında hedefi koruyan seçenek bulunmamasıdır. Yalnız en az bir görünüm çıkarsa sayılır. Eklemeli karşılaştırmada özgün adayın korunması tasarım gereğidir. Yeni A3 kararı ölçülmez.
- Yazım paydası, kaynak adı dört sert ekten biriyle biten, yüzeyi aynı adın yumuşak biçimiyle ve ardından ünlüyle başlayan konumlardır. Bu tanım adayların başarısından bağımsızdır. Biçim benzerliği gerçek yapım ekini garanti etmez.
- 91 dışı kök, P507’nin 53 hedef kökünde yer almayan kaynak köküdür. Daha sıkı inceleme geçmişi ayrıca 91 konumun özgün aday tabanlarını, 423 sorguyu, P504’ün 15 fiil gövdesini, P416 kartları ve ayrı kontrollerde kayıtla bağlanabilen kaynak ve öneri köklerini kapsar. Geçmişle bağlanamayan adresler listelenir. Bu ölçüt tüm proje tarihinde hiç karşılaşılmadığı iddiası taşımaz.
- İki ucu yeni eşleşmede hem özgün adayın başlangıç kökü hem sınırdan çıkan ad bu geniş geçmişin dışındadır. Ayrı kök sayısı eşleşen hedef adları sayar. P436 ölçütü yalnız kayıtlı iç önerilerde, katlanmış bağlam çakışması bulunmadığında ve kök iç referans, olumlu örnek ve aday havuzunun üçünde de bulunmadığında kullanılır. Kök ve yazım yeniliği birbirinden bağımsızdır.
- Tam kapsam, erişilebilir hedefler, eksikler, doğru öneriler, yeni kökler ve ilgili alt kümeler birbiriyle örtüşebilir. Boş grupta başarı çıkarsanmaz. Sonuçlar daha önce kullanılmış TRAIN üzerinde betimleyici iç geliştirme bulgularıdır.
