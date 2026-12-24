# P508 · Yumuşama kuralı yeni köklerde ne gösterdi?

**Kuralı ikinci bir çözümlemeyi açıklamak için koruyalım. Eski seçimi zorunlu olarak değiştirmeyelim.** İnceleme geçmişinin dışındaki 23 hedef kökte 46 uygun yazım konumu vardı. Sekiz kökün 19 konumunda kaynak yoluyla tam eşleşme gördük. Bu yolların tamamı P21 adaylarında zaten vardı. Eski adaylarda bulunmayan 18 yeni yapısal eşleşmenin tamamı P507’den bildiğimiz altı kökten geldi.

[Koşu sonucu](SONUC.md) · [Yöntem](YONTEM.md) · 46 konum (yerel kayıt) · 18 yeni eşleşme (yerel kayıt) · 11 risk (yerel kayıt) · Kanıtı eksik adlar (yerel kayıt) · [Denetim sayıları](kosu_incelemesi.json)

## 1. Doğru öneriler korundu mu?

Kayıtlı **27.550 doğru önerinin tamamı** özgün aday listesinde kaldı. Kural tanı amacıyla ek okumalar üretiyor. A3 tekrar puanlamadığı için bu koruma yöntemin doğal sonucu. Seçim güvenliği için kuralın devreye girebildiği örnekleri ayrı inceledik.

| Kayıtlı doğru öneri | Konum |
|---|---:|
| Uygun fiziksel sınır | 153 |
| Sınır var, bağımsız ad kanıtı eksik | 69 |
| Sınır ve ad kanıtı var | 84 |
| Bu 84 konumda yalnız zaten bulunan okumalar | 82 |
| Bu 84 konumda yeni rakip | 2 |

İki yeni rakip de eski doğru önerinin kendi yolundan üretilebiliyor. “İstanbul Emniyet **Müdürlüğü** kayıtlarına” ve “pazarlama **müdürlüğünün** üstüne” için kaynakta taban *müdür*, ardından yapım ve üçüncü tekil iyelik var. İkinci örnekte ilgi eki de korunuyor. TDK kesiti *müdürlük* adını destekliyor. İki konumun her birinde bir başka adaydan da alternatif geliyor. Dört rakip satırı (yerel kayıt) iki farklı konumu temsil ediyor.

Doğru seçimin yerine kendi türetilmiş okumaları zorunlu yazılsaydı **11 konumda** kaynak anahtarından uzaklaşılırdı. Bu 11’in ikisi yukarıdaki yeni rakipler, dokuzu zaten var olan seçenekler. Ters yönde, “bakanlığındaki” için farklı seçilmiş yoldan hedefe ulaşılabiliyor. Bu olası geçişler model başarımı olarak sayılmadı.

## 2. Yeni kök ayrımı

Yazım ölçütü, kaynak adı dört sert biçimden biriyle biten ve sözcükte aynı adın yumuşak biçimini bir ünlünün izlediği konumları seçer. Bu ölçüt tek başına yapım eki kanıtı vermez. Aşağıdaki satırlar örtüşür. Son üç konum sütunu satırın tamamını paylaştırır.

| Yazım ölçütüne uyan grup | Konum | Kök | Destekli tam eşleşme | Yalnız biçim uyuşuyor | Uygun sınır yok |
|---|---:|---:|---:|---:|---:|
| Tüm ana grup | 898 | 98 | 738 | 90 | 70 |
| P507’nin 53 hedef kökü dışında | 880 | 92 | 720 | 90 | 70 |
| Geniş inceleme geçmişi dışında | 46 | 23 | 19 | 17 | 10 |
| P436 iç eğitim geçmişi dışında | 1 | 1 | 0 | 0 | 1 |

- **19 eşleşme** uzunluk (7), incelik (4), ustalık (2), sözlük (2), gözlük, iplik, çığlık ve çöplük (birer) köklerinden geldi. Tamamında kanıt P21 sözlüğü. Diğer sekiz kökün 17 konumunda biçim uyuştu, ancak ad kanıtı bulunmadı. Son yedi kökün on konumunda kural uygun fiziksel sınır bulamadı. Bu on konumda hedef zaten adaylarda vardı. Örneğin “hidroliği” yazımı tek başına *-lik* yapım ekini göstermiyor.
- **Hem başlangıç kökü hem türetilen ad** geniş geçmişin dışındayken “ipliğiyle”, “çığlığı”, “çöplüğü” için eşleşme var. Bunlar sırasıyla *ip → iplik*, *çığ → çığlık*, *çöp → çöplük* adayları üzerinden elde edildi. Teknik anahtar eşleşmesi sözcüğün kökenini kanıtlamaz. Özellikle “çığlığı” için dört kaydın birinde *çığlık*, üçünde *çığ + lık* başlangıcı kullanılmış. Aynı yüzey için tek bir kök sınırını zorlamak riskli.
- **P436 ölçütünde** iç referansta, olumlu örneklerde ve eski aday havuzunda geçmeyen 754 kökün 1.220 konumu var. Yalnız “Mevleviliğin” hedef yazımına uyuyor ve o konumda uygun fiziksel sınır yok. “ezikliği” ise *ezik* kaynak köküyle fiziksel sınır veriyor, *eziklik* için kanıt bulunamıyor. Bu grupta destekli örnek yok. Eğitimde görülmeyen kökler için başarı oranı çıkaramıyoruz.

Geniş geçmiş 6.086 kökü içeriyor. P416’daki 67.574 kart adresinin 63.875’i TRAIN dökümüyle birleşti. 3.699 adresin arasında farklı veri kümeleri ve adres biçimleri var. “Yeni” tanımı eşlenebilen geçmişle sınırlı.

## 3. Ön sözlük ne ekledi?

Ana gruptaki 1.848 uygun sınırın 1.041’inde bağımsız ad kanıtı var. Bunların 738’inde en az bir görünüm kaynakla uyuştu. P21 sözlüğünün desteklediği 720 eşleşme eski adayları açıkladı. Yerel TDK kesitiyle elde edilen **18 yeni eşleşme**, 13 belgede 14 farklı yazımdan geliyor. Bu 14 yazımın hiçbiri P507’nin 91 konumundaki yazımlarla bire bir aynı değil.

| Bilinen kök | Yeni eşleşme | Yanında yeni rakip de var |
|---|---:|---:|
| mezarlık | 7 | 7 |
| gençlik | 4 | 3 |
| askerlik | 4 | 3 |
| bozukluk | 1 | 1 |
| adaylık | 1 | 1 |
| öncülük | 1 | 0 |

18 konumun yalnız üçünde tek yeni okuma var. Kalan **15 konumun** sekizinde belirtme ile üçüncü tekil iyelik, altısında ikinci ve üçüncü tekil iyelik, birinde ilgi ile ikinci tekil iyelik ayrımı sürüyor. Ana gruptaki diğer 23 yeni rakip, hedefin zaten adaylarda olduğu konumlarda çıktı. Bunların 17’si *müdür* kökünde. Toplam 38 yeni rakipli konum var. Bu sayı, kayıtlı doğru öneriye rakip gelen iki konumu içeriyor.

## 4. P509 için öneri

**807 kanıtsız konumdaki 318 farklı ad önerisini tek toplu sözlük denetimine alalım.** Ad dökümü (yerel kayıt) mevcut fiziksel izlerden çıkarıldı. 318 adın hiçbiri P507’nin 423 sorguluk yerel kesitinde yok. Kapsamda bulunmamak TDK’de madde bulunmadığı anlamına gelmez.

Önceden bildiğimiz 90 olumlu biçimi seçerek başlamak sonucu yanıltabilir. Sorgu listesini yalnız kaydedilmiş ad önerilerinden oluşturalım. Madde ve tür kanıtını sabitledikten sonra 17 adın 90 biçim eşleşmesini, kalan 717 konumu ve bunların içindeki 69 eski doğru öneriyi ayrı ölçelim. “Başkanlık” ve “aracılık” tek başına 53 konuma karşılık geliyor. Konum ve farklı kök sayılarını birlikte raporlayalım. P21’in özgün adaylarını ve seçimlerini koruyalım.

## Denetim

[Makbuz](runs/20261221T195124814305Z/receipt.json) ile dokuz çıktı, 3.311 kaynak, 16 paket dosyası ve 38 kayıtlı sınama doğrulandı. Karşılaştırılabilir 300.059 konumdan 91 P507 adresi, aynı cümlelerdeki diğer 1.518 konum, 16 çapraz bölüm konumu ve 4.156 tekrar ayrıldı. Yerel pencere ek dışlama getirmedi. Kalan 211 eski kontrol ayrı tutuldu. Ana grup 294.067 konum. Dışlama öncesi 28.946 doğru önerinin 1.361’i aynı cümlede, 35’i tekrarlardaydı.

İnceleme, kayıtlı TRAIN sonuçlarından üretilen ajan taslağıdır. Bağımsız değerlendirme yapılmadı. Koşu tekrarlanmadı. [P21](../early/P021/README-STABLE.md), 345.127 kimlik, sözlük, etiketler ve üretim değişmedi. P503 kararı (yerel kayıt) geçerli. Eğitim, kalibrasyon, yeni sözlük sorgusu veya kapalı TEST kullanımı yok.
