# P271 · İki konumun okuması ve adayları

[Sonuç](SONUC.md) · Karşı okumalar (yerel kayıt) · İnceleme verisi (yerel kayıt) · İki öneri (yerel kayıt)

Kaynak cümlede her kartın hedefi kalın yazıldı. Anlam denemeleri bu inceleme için yazılmış yorumlar. Önceki etiketler biliniyordu.

## R126 · Bir gruba üyelik

> Ve bir erkek çocuğu olarak “**çiğnemeden** yutanlar” arasındaydım ama senin lokman kadar büyüğünü çiğnemeden yutanı görmedim.

**Karşı okuma**

Tırnaklar “çiğnemeden yutanlar”ı bir grup adı olarak öne çıkarıyor. “Arasındaydım” bu adı bir bütün olarak alıyorsa “çiğnemeden” de adlaşmış bir eylemden ayrılmayı gösterebilir mi? “Çiğnemeden önce” gibi bir sıra okuması da mümkün mü?

**Anlam denemesi**

“Çocukken lokmasını çiğnemeksizin yutan kişiler arasındaydım.”

“Kimlerin arasındaydım?” sorusunu “çiğnemeden yutanlar” öbeği yanıtlıyor. İnsanları adlandıran öğe “yutanlar”. Öbeğin içinde “çiğnemeden”, bu kişilerin lokmayı nasıl yuttuğunu bildiriyor.

Tırnaklar tüm grubu öne çıkarıyor. Tırnaklar kalksa da “yutanlar” ile “arasındaydım” arasındaki bağ korunuyor. “Yutanlar” bir çiğneme olayından ayrılma veya kaynak bildiren bir tümleç istemiyor. Aynı lokmanın yutulduktan sonra çiğneneceğine dair bir sıra da yok.

Anlatıcı kendisini bu gruba katıyor. Her öğünde böyle davrandığı veya ikinci bölümdeki büyüklükte bir lokma yuttuğu sonucu çıkmıyor.

R125’te anlatıcı “yutardım” ile alışkanlığından söz ediyor. Burada “yutanlar” o davranışla tanımlanan kişileri gösteriyor.

## R127 · Görülmediği söylenen kişi

> Ve bir erkek çocuğu olarak “çiğnemeden yutanlar” arasındaydım ama senin lokman kadar büyüğünü **çiğnemeden** yutanı görmedim.

**Karşı okuma**

“Çiğnemeden” sözü “görmedim”e bağlanırsa çiğnemeyen kişi anlatıcı olabilir. “Görmedim”den kimsenin böyle yutmadığı ya da mutlaka çiğnediği sonucu çıkarılabilir mi? “Senin lokman kadar” çiğnemenin derecesini mi belirliyor?

**Anlam denemesi**

“Senin lokman kadar büyük bir lokmayı çiğnemeksizin yutan birini görmedim.”

“Senin lokman kadar büyüğünü” yutulan şeyi, “yutanı” ise anlatıcının görmediğini söylediği kişiyi gösteriyor. “Çiğnemeden” o kişinin yutma biçimini anlatıyor. “Görmedim” anlatıcının gözlemine ilişkin.

“Çiğnemeden”i “görmedim”e bağlarsak çiğnemeyen kişi anlatıcı olur. Bu yorum, lokmanın büyüklüğüyle yutma biçimi arasındaki bağı açıklamıyor. “Senin lokman kadar” büyüklüğü belirliyor. Çiğnemeyle ilgili bir miktar sınırı vermiyor.

Anlatıcı böyle birini görmediğini söylüyor. Buradan birinin o lokmayı yuttuğu, hiç kimsenin böyle yutmadığı veya herkesin önce çiğnediği sonucu çıkmıyor.

R125’te alışkanlık, R126’da grup üyeliği bildiriliyor. R127’de bu davranış bir kişiyi tarif eden öbeğin içinde kalıyor.

## Kaynak ile P21 eşlemesi

Sözcük ve bağlam dizinleri sıfırdan başlıyor. Eğitim aralığının sağ ucu dışarıda. A ve Z sütunları ilgili adayın eğitim dizisindeki yerini gösteriyor. Her iki kayıtta da mevcut işaret yalnız A üzerinde.

| Konum | Kaynak adresi | Kaynak satırı | Bağlam dizini | Metin birimi | Eğitim örneği | Aday aralığı | A · kayıtlı | Z · öneri |
|---|---|---:|---:|---:|---:|---|---:|---:|
| R126 | `1.9.252/6` | 58539 | 6 | 12 | 27395 | `[113124, 113126)` | 113125 | 113124 |
| R127 | `1.9.252/15` | 58548 | 15 | 30 | 27402 | `[113160, 113162)` | 113161 | 113160 |

İki konumun bağlam imzası aynı. Her ikisinde de TRAIN belge grubu 0 ve sözcük hizası `EXACT_WORD`. Örnekler ve aday aralıkları ayrı. Bir önceki cümledeki R125 yalnız karşılaştırma için kullanıldı.

## İki konumda da doğrulanan yollar

### A · kayıtlı · çiğne + me + den

- P15 · `çiğne+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- P21 · `["çiğne","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`
- Çözümleme · `8cc2a31233e8cc5d51d0e48b`
- Kök ve ek kayıtları · `ZL:4794` + `flE0004` + `hlE0026`

### Z · öneri · çiğne + meden

- P15 · `çiğne+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- P21 · `["çiğne","VERB",[["CONV_MADAN","ADV"]],"ADV"]`
- Çözümleme · `482f0a8ac0af4f92aecede06`
- Kök ve ek kayıtları · `ZL:4794` + `flE0087`

Her konumda iki tam yol da kaynak adaylarında ve P21’in ilgili aralığında mevcut. İki yolun fiziksel parçaları aynı “çiğnemeden” yazılışını veriyor. Kök kimliği ve türü aynı. Kök ile bu son ekler arasında başka bir ek yok.
