# P293 · Zorunlu, zorunluluk ve zorunluluğunu

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

Kartların sayıları bağlam sözcüklerini de kapsar. Ana aile 38 TRAIN, üç CALIB ve iki DEV konumu içeriyor. Dış TRAIN ve karşılaştırma adresleri ayrıca gösterildi. Çekim yorumları ajan taslağıdır.

## D93 · İki nesne, iki ayrı inceleme

[İnceleme](SONUC.md) · 4 konum

**“Becerme zorunluluğunu, sorumluluğunu duymaktan” kaydında hangi alanlar kuşkulu?**

BOUN’da “zorunluluğunu” üçüncü tekil iyelikli, belirtmeli ve duymaktan sözcüğüne obj ile bağlı. Lemma “zorunlulık” yazılmış. “Sorumluluğunu” ilk ada conj ile bağlı, iyelikli ve Case=Nom işaretli.

İlk sözcükte lemma için “zorunluluk”, ikincide durum için Case=Acc inceleme önerisi. İkinci sözcüğün conj bağı korunabilir. Özgün satırlar ve D92 adresleri korundu.

Yüzey, lemma, iyelik, durum ve bağımlılık bağını ayrı alanlarda denetle. Tek bir tutarsızlık için bütün çözümlemeyi değiştirme.

> Anlatmayı, uyandırmayı sürdürebilmek için, ayakta-diri kalmayı becerme zorunluluğunu, sorumluluğunu duymaktan...

[İnceleme](SONUC.md) · Özgün satırlar ve öneriler (yerel kayıt)

| Adres | Yerel satır | Yüzey | Lemma | Özellikler | Bağ |
|---|---|---|---|---|---|
| ess_316@71 | 99443 | zorunluluğunu | zorunlulık | Case=Acc&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3 | obj → duymaktan |
| ess_316@86 | 99445 | sorumluluğunu | sorumluluk | Case=Nom&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3 | conj → zorunluluğunu |
| ess_316@100 | 99446 | duymaktan | duy | Case=Abl&#124;Number=Sing&#124;Person=3&#124;Polarity=Pos&#124;VerbForm=Vnoun | root → ROOT |

“Becerme” ilk ada nmod:poss ile bağlı. İlk ad duymak eyleminin nesnesi, ikinci ad onunla eş görevli. İlk sözcüğün olası çözümlemesi **zorunluluğ + u + nu**. Sözlükte zorunluluk adının sonundaki k, ünlü önünde ğ olan gövdeyle de kayıtlı. Kök gövdesi 82389, sözlük başı 82388. Bu dış tanık için bir model çıktısı üretilmedi.

Yazılı “zorunluluğunu” biçiminde -luğ- var. BOUN lemma alanı “zorunlulık” biçiminde ı içeriyor. Diğer ad satırları, DerivedFrom alanı ve sözlük gövdesi u ile yazılan “zorunluluk” önerisini destekliyor.

## D94 · Zorunlu ve zorunluluk lemmaları

[İnceleme](SONUC.md) · 15 konum

**“Zorunlulık” yazımının kendi kaynağında karşılaştırması var mı?**

BOUN’da dört adın tümü DerivedFrom=zorunlu taşıyor. Üçünde lemma zorunluluk, birinde zorunlulık. IMST’de “zorunluluktandı” yüzeyinin ilk parçası da zorunluluk adına bağlanıyor.

BOUN’daki dokuz sıfatın yedisinde DerivedFrom=zorun var. P21’in temel sözlüğünde “zorunlu” bir sıfat girdisi, “zorun” ayrı madde olarak bulunmadı. Dış türetim alanından kendiliğinden yeni kök çıkarılmadı.

Aynı lemma ailesini karşılaştırırken ham yazımı koru. Çok parçalı kaynak satırında ana yüzeyi bir kez say. Türetim notunu kanonik yol yerine kullanma.

| Dış TRAIN | Adet | Kaynak etiketi |
|---|---|---|
| BOUN | 9 | zorunlu/ADJ |
| BOUN | 3 | zorunluluk/NOUN |
| BOUN | 1 | zorunlulık/NOUN |
| IMST | 1 | zorunluluk/NOUN |
| IMST | 1 | zorunlu/ADJ |

| Adres | Yüzey | Lemma | Ek bilgi | Bağ |
|---|---|---|---|---|
| ins_991@17 | zorunludur | zorunlu | SpaceAfter=No&#124;nullcop=3s | root |
| bio_384@14 | zorunluluk | zorunluluk | DerivedFrom=zorunlu | nsubj |
| bio_880@15 | zorunlu | zorunlu | DerivedFrom=zorun | advcl |
| news_1529@21 | zorunlu | zorunlu | DerivedFrom=zorun | amod |
| ess_1383@112 | zorunluluğu | zorunluluk | DerivedFrom=zorunlu | nsubj |
| pop_158@122 | zorunlu | zorunlu | DerivedFrom=zorun | amod |
| news_968@15 | zorunlu | zorunlu | SpaceAfter=No | amod |
| news_299@47 | zorunlu | zorunlu | DerivedFrom=zorun | obl |
| ess_579@9 | zorunlu | zorunlu | DerivedFrom=zorun | amod |
| news_158@104 | zorunlu | zorunlu | DerivedFrom=zorun | advcl |
| ins_1186@21 | zorunluluk | zorunluluk | DerivedFrom=zorunlu | nmod:poss |
| ess_316@71 | zorunluluğunu | zorunlulık | DerivedFrom=zorunlu&#124;SpaceAfter=No | obj |
| ins_1079@13 | zorunlu | zorunlu | DerivedFrom=zorun | advcl |
| 00032161_174@34 | zorunluluktandı | zorunluluk | _ | conj |
| 20200000_27@40 | zorunlu | zorunlu | _ | amod |

IMST 00032161_174@34 içinde “zorunluluktan” ve “dı” iki parça olarak verilmiş. Ana yüzey “zorunluluktandı” bir kez sayıldı.

## D95 · Hazır ad ve türetilmiş ad

[İnceleme](SONUC.md) · 8 konum

**“Zorunluluk” için hazır kök ile sıfattan türetme birlikte bulunuyor mu?**

Yedi TRAIN adının tamamında zorunlu/ADJ + A_NESS ve zorunluluk/NOUN başlangıçları aynı son çekimle P21 üstverisinde yer alıyor. Kaynak yedisinde de türetimi seçmiş. CALIB’de “bir zorunluluk haline” için A3 iki adaydan türetilmiş yolu seçmiş.

Yedi TRAIN kaydı kaynak ve aday karşılaştırması. Bunlara A3 seçimi atanmadı. Asıl BOUN örneği “zorunluluğunu” ana TRAIN, CALIB ve DEV’de yok.

Sözlük gövdesi ile yapım yolunun aynı yüzeye ulaşmasını ve etiketin hangi yolu tercih ettiğini ayrı kaydet.

| Sözlük satırı | Girdi |
|---|---|
| 26636 | zor [P:Adj] |
| 26643 | zorunlu [P:Adj] |
| 26644 | zorunluk |
| 27547 | zor |
| 28673 | zor [P:Adv] |
| 28869 | zorunluluk |

| Kayıtlı kök ID | Sözlük başı | Yüzey |
|---|---|---|
| 73975 | zorunlu | zorunlu |
| 73980 | zorunluk | zorunluk |
| 73981 | zorunluk | zorunluğ |
| 82388 | zorunluluk | zorunluluk |
| 82389 | zorunluluk | zorunluluğ |

TRAIN adlarında seçili kaynak yolu ve aynı çekimle öteki başlangıç

| Adres | Kaynak | Aynı çekimde hazır ad | P15 aday | P21 aday |
|---|---|---|---|---|
| zorunluluğuna · 1.15.597/4 | zorunlu/ADJ + A_NESS + POSS_3_SING + CASE_DAT | zorunluluk/NOUN + POSS_3_SING + CASE_DAT | 2 | 4 |
| zorunluluğu · 2.1.3383/24 | zorunlu/ADJ + A_NESS + POSS_3_SING | zorunluluk/NOUN + POSS_3_SING | 2 | 4 |
| zorunluluğunun · 2.1.6459/21 | zorunlu/ADJ + A_NESS + POSS_3_SING + CASE_GEN | zorunluluk/NOUN + POSS_3_SING + CASE_GEN | 2 | 4 |
| zorunluluğu · 3.22.17/3 | zorunlu/ADJ + A_NESS + POSS_3_SING | zorunluluk/NOUN + POSS_3_SING | 2 | 4 |
| zorunluluk · 3.75.13/20 | zorunlu/ADJ + A_NESS | zorunluluk/NOUN | 1 | 2 |
| zorunluluğunun · 3.234.4/14 | zorunlu/ADJ + A_NESS + POSS_3_SING + CASE_GEN | zorunluluk/NOUN + POSS_3_SING + CASE_GEN | 2 | 4 |
| zorunluluğu · 3.300.34/15 | zorunlu/ADJ + A_NESS + POSS_3_SING | zorunluluk/NOUN + POSS_3_SING | 2 | 4 |

CALIB · zorunluluk · 3.185.31/9

> Birçok Avrupa Birliği üyesi ülke açık farla seyahati bir zorunluluk haline getirmeye hazırlanıyor .

Kayıtlı A3 seçimi **zorunlu/ADJ + A_NESS**. Görünen parçalar “zorunlu + luk”, ID dizisi 73975, 223957. Hazır adın sözlük ID’si 82388. A2 kabulü hakkında bu kayıttan sonuç çıkarılmadı.

## D96 · Eylem adı + zorunluluk

[İnceleme](SONUC.md) · 17 konum

**“Girme zorunluluğunun” ve “aşmama zorunluluğu” örnekleri ne paylaşıyor?**

İyelikli altı TRAIN adının hemen solunda Inf2 etiketli bir eylem adı var. “Zorunluluğu” üç kez, “zorunluluğunun” iki kez ve “zorunluluğuna” bir kez geçiyor. Tamlayan ve yönelme ekleri iyeliğin üstüne geliyor.

BOUN’da “becerme” ve “hesaplaşma” baş ada nmod:poss ile bağlı. P292’deki “bulma sorumluluğu” da benzer bir tamlama, fakat onda kaynak kökü P21’de eksik. Bu tanıkların sayısı evrensel kural kurmak için yeterli değil.

Önce zorunluluğun hangi eyleme ait olduğunu ve tamlama bağını ara. Sonra baş adın cümle içindeki durumunu belirle. “Aşmama”da olumsuzluk ve adlaştırma iki ayrı işlem.

| Tamlamanın iki parçası | Soldaki kaynak etiketi | Baş adda türetim sonrası | Adres |
|---|---|---|---|
| kazanma zorunluluğuna | kazan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | POSS_3_SING + CASE_DAT | 1.15.597/4 |
| geçme zorunluluğu | geç+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | POSS_3_SING | 2.1.3383/24 |
| tutma zorunluluğunun | tut+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | POSS_3_SING + CASE_GEN | 2.1.6459/21 |
| aşmama zorunluluğu | aş+Verb+Neg^DB+Noun+Inf2+A3sg+Pnon+Nom | POSS_3_SING | 3.22.17/3 |
| girme zorunluluğunun | gir+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | POSS_3_SING + CASE_GEN | 3.234.4/14 |
| çıkartılma zorunluluğu | çık+Verb^DB+Verb+Caus^DB+Verb+Caus^DB+Verb+Pass+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | POSS_3_SING | 3.300.34/15 |

- “Geçme zorunluluğu” gibi üç örnekte iyelik ve belirtme aynı -u ile görünebilir. Kayıtlı iki başlangıcın her birinde iki okuma da var.
- “Kazanma zorunluluğuna” ve iki “zorunluluğunun” örneğinde ikinci ve üçüncü tekil iyelik yolları yarışıyor. Yönelme veya tamlayan eki iki yorumda da korunuyor.
- “Aşmama zorunluluğu vardır” ile BOUN’daki “hesaplaşma zorunluluğu vardır” paralel. İlkinde aş + ma + ma, kaynakta olumsuzluk ve eylem adı sırasıyla etiketlenmiş.
- P292’deki “çaresini bulma sorumluluğu” için kaynak sorumlu/NOUN başlangıcını istiyor. Bu ailedeki zorunlu/ADJ + A_NESS başlangıcı kaynağa ve P21 adaylarına birlikte uyuyor.

| BOUN eylem adı | Bağ | Baş ad | Durum |
|---|---|---|---|
| hesaplaşma · ess_1383@101 | nmod:poss | zorunluluğu · ess_1383@112 | Case=Nom |
| becerme · ess_316@63 | nmod:poss | zorunluluğunu · ess_316@71 | Case=Acc |

## D97 · Zorunlu sıfatı ve yüklem

[İnceleme](SONUC.md) · 34 konum

**“Zorunlu” her bağlamda ardından bir ad mı alıyor?**

TRAIN’de 30 eksiz sıfat ve bir “zorunludur” var. “Zorunlu göç”, “zorunlu hale getirmek”, “zorunlu değildir” ve “bu zorunludur” farklı görevler gösteriyor. P259’daki beş iç kayıt tek adaylı ve yazılış iç eğitimde görülmüş.

Bu beş kayıt adaylar arasında tercih veya görülmemiş biçim başarısı ölçmüyor. İki CALIB sıfatı ve önceki P55 ajan taslağı ayrı tanıklar.

Başlangıç türünü, ekli yüklemi ve sonraki sözcüklerle kurulan yüklem öbeğini ayır. Aday sayısını seçimle birlikte bildir.

| Konum | Yakın bağlam | Kaynak |
|---|---|---|
| Zorunlu · 2.1.784/0 | Zorunlu bir kullanıcı profili at | zorunlu/ADJ |
| zorunlu · 2.1.1934/15 | rici modunda kullanmanız zorunlu değildir . | zorunlu/ADJ |
| zorunludur · 3.22.16/7 | geli tesisler için de bu zorunludur . | zorunlu/ADJ + COP_GENERAL + AGR_3_SING |
| zorunlu · 3.78.31/8 |  aralık ayından itibaren zorunlu hale getirildi . | zorunlu/ADJ |
| zorunlu · 3.93.1/42 | parıp Anadolu'ya getiren zorunlu göç sürecinin öyküsünü y | zorunlu/ADJ |
| zorunlu · 3.118.9/5 |  çehrenin kazandırılması zorunlu olmuştur . | zorunlu/ADJ |
| zorunlu · 3.257.13/10 | ıktan kurtulmak uğruna , zorunlu olarak size sarılmasını  | zorunlu/ADJ |

38 TRAIN kaydı (yerel kayıt) içinde 33 iç eğitim ve beş iç değerlendirme konumu var. Beş iç seçim bu 38’e dahil. P21 üstverisindeki sekiz konumun yedisi ad, diğeri büyük harfle başlayan “Zorunlu”. Üstveride satırı bulunmayan sözcüklerde aday sayısı buradan tahmin edilmedi.

| Bölüm | Konum | Aday sayısı | Seçilen | ID |
|---|---|---|---|---|
| CALIB | Zorunlu · 3.160.27/0 | 2 | zorunlu/ADJ | 73974 |
| CALIB | zorunluluk · 3.185.31/9 | 2 | zorunlu/ADJ + A_NESS | 73975, 223957 |
| CALIB | zorunlu · 3.344.23/17 | 1 | zorunlu/ADJ | 73975 |
| INNER | zorunlu · 3.78.31/8 | 1 | zorunlu/ADJ | 73975 |
| INNER | zorunlu · 3.118.9/5 | 1 | zorunlu/ADJ | 73975 |
| INNER | zorunlu · 3.257.4/12 | 1 | zorunlu/ADJ | 73975 |
| INNER | zorunlu · 3.257.13/10 | 1 | zorunlu/ADJ | 73975 |
| INNER | zorunlu · 3.257.24/2 | 1 | zorunlu/ADJ | 73975 |

## D98 · Başlıkta ZORUNLU

[İnceleme](SONUC.md) · 4 konum

**Aynı cümlenin başlığında ve gövdesinde sıfat nasıl seçilmiş?**

“AMERİKA ZORUNLU MARKA” başlığında sıfat yolu erişilebilir. P21 özel adı seçip kabul etmiş. Aynı cümlenin “zorunlu bir marka” bölümünde sıfatı seçip kabul etmiş. P148 incelemesi başlıktaki seçimi hata adayı olarak kaydediyor.

P148 karşılaştırmasında başlıkta özel ad kararı sürüyor. P250’deki P185, P248, P249 ve P251–P255 kayıtlarında da iki çıktı aynı ayrımı koruyor. Tek cümledeki iki konum ayrı belge sayılmadı.

Büyük harf biçimini, sözcüğün adla kurduğu bağı, A3 seçimini ve kabulü ayrı izle. Başlık örneğini gelecekteki karşılaştırmaya sakla.

> AMERİKA ZORUNLU MARKA : Sondan ikinci olan Rusya , şiddetli ve istikrarsız bir ülke olarak değerlendirilirken , ' Amerika markası'nın zorunlu bir marka olduğu görüşü ortaya çıktı .

| Konum | Kaynak | P21 seçimi | Aday sayısı | Kabul | Seçilen ID |
|---|---|---|---|---|---|
| ZORUNLU · 3.13.9/1 | zorunlu/ADJ | zorunlu/PROPN | 2 | evet | 329035 |
| zorunlu · 3.13.9/20 | zorunlu/ADJ | zorunlu/ADJ | 1 | evet | 73975 |

Tüm harfleri büyük sıfatın sözlük ID’si 73973. Başlıkta kaydedilmiş 329035 ise P11 özel ad okuması. Küçük harfli 73975 ikinci konuma ait. P148’in önceki ve sonraki seçimleri başlıkta PROPN ve kabul. P250 üç sistemi karşılaştırıyor.

| Sistem | Başlık | Gövde |
|---|---|---|
| P185 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |
| P248 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |
| P249 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |
| P251 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |
| P252 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |
| P253 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |
| P254 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |
| P255 | zorunlu/PROPN · MORPH [329035] | zorunlu/ADJ · MORPH [73975] |

CALIB’deki “Zorunlu bağış” iki aday arasından sıfat seçilmiş bir karşılaştırma. Baş harfin büyük olması ile bütün harflerin büyük olması ayrı kaydedildi. Seçim farkının tek nedenini bu gözlemlerden çıkaramayız.

## D99 · Zorundasın ve zorunludur

[İnceleme](SONUC.md) · 5 konum

**“Zorunda” ile başlayan biçimler neden ayrı sayıldı?**

“Zorunludur” zorunlu sıfatına bildirme eki alıyor. “Uymak zorundasın” için kaynak zor/ADJ + ZERO_NOUN üzerinden iyelik ve bulunmaya gidiyor. P259 zor/NOUN başlangıcını seçmiş. Son çekim aynı.

Ana TRAIN’de zorunda ile başlayan 89 konum aile dışında kaldı. Yalnız “zorundasın” burada ayrıntılı karşılaştırıldı. Sözlükte bulunan “zorunluk” da “zorunluluk”tan ayrı bir madde.

Ön ek eşleşmesini tarama için kullan. Aile sınırını kök, tür ve ek dizisiyle denetle. Sonraki incelemede adlaşma ile doğrudan ad başlangıcını karşılaştır.

> Sen , Türkiye Futbol Federasyonu olarak , FIFA kurallarına uymak zorundasın .

Kaynak · zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING

P259 · zor/NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING

P259’da dört aday, kaynak erişilebilir. Başlangıç farkı incelenmeye açık. Aile dışında kalan yazılışlar aşağıda ayrı gösterildi.

| Ana TRAIN yazılışı | Adet |
|---|---|
| zorunda | 66 |
| zorunda. | 1 |
| zorundadır | 3 |
| zorundasın | 1 |
| zorundasınız | 4 |
| zorundaydı | 5 |
| zorundaydılar | 1 |
| zorundaydım | 2 |
| zorundayım | 4 |
| zorundayız | 2 |
