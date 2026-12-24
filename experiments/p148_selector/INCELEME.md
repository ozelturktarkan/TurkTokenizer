# P148 — 20 örneğin dilsel incelemesi

Bu kayıtlar **ajan inceleme taslağıdır**; bağımsız insan doğrulaması veya yeni altın veri değildir. Eski referanslar korunmuştur. Hiçbir inceleme kararı eğitim etiketi olarak kullanılmadı.

Dağılım: 5 seçici hatası adayı (4 yüksek, 1 orta güven), 7 kuşkulu referans, 7 etiketleme/temsil farkı, 1 bağlamsal belirsizlik. Orta güvenli birlikte örneğinde eksiltili tümleyen çözümlemesi ayrıca incelenebilir.

Türkçe UD PRON belgesi bu/o sözcüklerini kullanıma göre PRON veya DET olarak ayırır. Bu sayfa kendisini UD v1 belgesi olarak tanımlar; bütün güncel şemalara evrensel kural diye taşınmamalıdır. [Türkçe PRON](https://universaldependencies.org/tr/pos/PRON.html), [Türkçe ADP](https://universaldependencies.org/tr/pos/ADP.html), [genel DET ve eksilti ayrımı](https://universaldependencies.org/u/pos/DET.html). Aşağıdaki cümle kararları bu kaynaklardan alınmış etiketler değil, ajan değerlendirmesidir.

## 1. marka — Referans kuşkulu

Kayıt: `3.13.5`; inceleme güveni: yüksek.

> İngiltere'de pazar günlerinde yayımlanan The Observer gazetesine konuşan Anholt , Fransa'da tatil yapan , Alman arabalarına hayran olan , İtalyan operasını tercih eden tüketicilerin bu tercihlerinin Nike veya Nestle gibi bir marka için yapılan tercihlerden farklı olmadığına işaret etti .

- P21 seçimi: `marka / NOUN / eksiz → NOUN`
- Eski referans: `mark / NOUN / CASE_DAT → NOUN`

Bir marka için: marka, ticari marka adıdır; mark kökü + yönelme burada uygun görünmüyor.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 2. bu — Seçici hatası adayı

Kayıt: `3.7.6`; inceleme güveni: yüksek.

> Vergi dairesi denetimiyle ilgili olay bu ...

- P21 seçimi: `bu / DET / eksiz → DET`
- Eski referans: `bu / PRON / eksiz → PRON`

Olay bu: bu kendi başına gönderimde bulunuyor; ardından belirlediği bir ad gelmiyor. PRON adayı uygun.

P148: A3 önerisi PRON olarak düzeldi; yeni A2 kabul etmediği için fiziksel çıktı BPE. Doğru morfolojik kabul kazanımı sayılmadı.

## 3. ilk — Etiketleme/temsil farkı

Kayıt: `3.7.72`; inceleme güveni: orta.

> Maddede geçen 30 liralık hafif para cezası , ilk önce 3506 sayılı Kanun ile 180 misline çıkarılmış .

- P21 seçimi: `ilk / ADJ / eksiz → ADJ`
- Eski referans: `ilk / ADV / eksiz → ADV`

İlk önce bütünü zarf işlevinde; ilk sözcüğünü sözcüksel ADJ veya bağlamsal ADV saymak etiketleme sözleşmesine bağlı.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 4. Gölü — Referans kuşkulu

Kayıt: `3.34.20`; inceleme güveni: yüksek.

> Farklı seviyelere göre hazırlanmış pistleri bulunan merkezin 300 metre uzunluğunda iki baby - lifti , 1674 metreden 1961 metreye çıkan , 268 kişi kapasiteli ve iki iskemleli telesiyeji ve saatte bin kişi taşıyabilen , Eğirdir Gölü eşliğinde sekiz dakikada Zirve Kafe'ye ulaşan , 1211 metre uzunluğunda bir telesiyeji var .

- P21 seçimi: `göl / NOUN / POSS_3_SING → NOUN`
- Eski referans: `göl / NOUN / CASE_ACC → NOUN`

Eğirdir Gölü eşliğinde yapısında Gölü ad tamlaması başıdır; üçüncü kişi iyelik okuması uygun, belirtme nesnesi değil.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 5. anlattığı — Etiketleme/temsil farkı

Kayıt: `3.58.2`; inceleme güveni: orta.

> Ünlü marka danışmanlığı firması Interbrand'in Singapur ofisinin başında bulunan Andy Milligan , Beckham'ın markalaşma öyküsünü anlattığı kitabında harika iş yapmış .

- P21 seçimi: `anla / VERB / VOICE_CAUS+PART_DIK+POSS_3_SING → ADJ`
- Eski referans: `anla / VERB / VOICE_CAUS+PART_DIK+POSS_3_SING → NOUN`

Anlattığı kitabında: sıfat-fiil kitabı niteler; PART_DIK son türünü ADJ/NOUN kodlama farkını tek başına anlam hatası saymıyorum.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 6. kiliseleri — Seçici hatası adayı

Kayıt: `3.34.28`; inceleme güveni: yüksek.

> Bu yaz , birkaç arkadaşla birlikte , Yusufeli'ndeki kiliseleri görmek , rafting ve Trans - kaçkar geçişi yapmak için Erzurum'a gideceğiz .

- P21 seçimi: `kilise / NOUN / NUMBER_PL+POSS_3_SING → NOUN`
- Eski referans: `kilise / NOUN / NUMBER_PL+CASE_ACC → NOUN`

Yusufelindeki kiliseleri görmek: kiliseler görmek eyleminin belirtili nesnesi; çoğul + CASE_ACC uygun. Bu cümlede iyelik okumasını destekleyen tamlayan yok.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 7. çok — Bağlam birden fazla okumaya açık

Kayıt: `3.68.46`; inceleme güveni: orta.

> Çünkü çok golcü oyuncusu var .

- P21 seçimi: `çok / ADV / eksiz → ADV`
- Eski referans: `çok / DET / eksiz → DET`

Çok golcü oyuncusu var: çok sayıda golcü oyuncu veya çok golcü bir oyuncu okumaları mümkün; DET/ADV farkını bağlam tek başına kapatmıyor.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 8. Açık — Etiketleme/temsil farkı

Kayıt: `0.1.10`; inceleme güveni: orta.

> 17 Ocak'ta 158.5 trilyon olan Açık piyasa İşlemleri borcu 10 trilyon liralık artışla 24 Ocak itibarı ile 168.5 trilyona çıktı

- P21 seçimi: `açık / ADJ / eksiz → ADJ`
- Eski referans: `açık / PROPN / eksiz → PROPN`

Açık piyasa işlemleri terimindeki büyük harf, açık sözcüğünü zorunlu olarak özel ad yapmaz; terim/özel ad etiketleme sözleşmesi incelenmeli.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 9. yıldızları — Referans kuşkulu

Kayıt: `3.58.46`; inceleme güveni: yüksek.

> Programda akademisyenler ( benim gibi ) , sektörün ustaları ve yükselen yıldızları , reklamcılığın ve reklam mesleğimin inceliklerini anlatacaklar .

- P21 seçimi: `yıldız / NOUN / NUMBER_PL+POSS_3_SING → NOUN`
- Eski referans: `yıldız / NOUN / NUMBER_PL+POSS_3_PLUR → NOUN`

Sektörün ustaları ve yükselen yıldızları: açık tamlayan sektörün tekil; çoğul yıldız + üçüncü tekil iyelik seçimi bağlamla uyumlu.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 10. ZORUNLU — Seçici hatası adayı

Kayıt: `3.13.9`; inceleme güveni: yüksek.

> AMERİKA ZORUNLU MARKA : Sondan ikinci olan Rusya , şiddetli ve istikrarsız bir ülke olarak değerlendirilirken , ' Amerika markası'nın zorunlu bir marka olduğu görüşü ortaya çıktı .

- P21 seçimi: `zorunlu / PROPN / eksiz → PROPN`
- Eski referans: `zorunlu / ADJ / eksiz → ADJ`

AMERİKA ZORUNLU MARKA başlığında zorunlu, markayı niteleyen sıfattır; tüm harflerin büyük olması özel ad için yeterli değil.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 11. seçilecek — Etiketleme/temsil farkı

Kayıt: `3.121.13`; inceleme güveni: orta.

> Bazı kimselerin yeni bir yüz arayışıyla , bugüne kadar siyasetin içinde bulunmayan genç bir kişiye oy vereceklerini duyduğumda bir konuyu düşünmekten kendimi alamadım : Amerika'ya girişi yasak olan bu kişi seçilecek olursa , dünyanın süper gücü Amerika ile ülke sorunlarını nasıl görüşecek ?

- P21 seçimi: `seç / VERB / VOICE_PASS+TAM_FUT+AGR_3_SING → VERB`
- Eski referans: `seç / VERB / VOICE_PASS+PART_FUT → ADJ`

Seçilecek olursa birleşik yapısında gelecek çekimi ile yardımcı fiilden önceki sıfat-fiil çözümlemesi arasında temsil tercihi var; doğrudan anlam hatası sayılmaz.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 12. çok — Referans kuşkulu

Kayıt: `3.68.80`; inceleme güveni: yüksek.

> Ayrıca bana ters gelen bu takımın kurgusu üzerinde çok oynanması .

- P21 seçimi: `çok / ADV / eksiz → ADV`
- Eski referans: `çok / ADJ / eksiz → ADJ`

Çok oynanması: çok, oynanma miktarını/derecesini belirtiyor; ADV seçimi uygun, ADJ referansı kuşkulu.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 13. ancak — Seçici hatası adayı

Kayıt: `3.86.3`; inceleme güveni: yüksek.

> Bir atın dayanıklılığı ise saatte ancak 21.5 km , bir antilopunki yalnızca 13.7 km ...

- P21 seçimi: `ancak / CONJ / eksiz → CONJ`
- Eski referans: `ancak / ADV / eksiz → ADV`

Saatte ancak 21.5 km: ancak sınırlayıcı yalnızca anlamında, karşıtlık bağlacı değil; ADV uygun.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 14. değil — Etiketleme/temsil farkı

Kayıt: `3.86.5`; inceleme güveni: orta.

> Antropoloji bilimi bugün bizi diğer canlılardan farklı kılan özelliği yalnızca ' beyin ' değil , aynı zamanda ' uzun süreli koşuya dayanıklılık ' olarak tanımlıyor .

- P21 seçimi: `değil / VERB / COP_PRESENT+AGR_3_SING → VERB`
- Eski referans: `değil / CONJ / eksiz → CONJ`

Yalnızca X değil aynı zamanda Y: eşlemeli bağlama işlevi var; değil sözcüğünün sözlüksel olumsuz yüklem veya CONJ olarak kodlanması sözleşme farkı.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 15. karşı — Etiketleme/temsil farkı

Kayıt: `3.76.9`; inceleme güveni: orta.

> Gelenek ile modernitenin karşı karşıya gelmesi esprili bir dille anlatılıyor .

- P21 seçimi: `karşı / ADP / eksiz → ADP`
- Eski referans: `karşı / ADJ / eksiz → ADJ`

Karşı karşıya gelmek çok sözcüklü bir yapı; ilk karşı için ADP/ADJ ayrımını yalnız bu referansla kesinleştirmiyorum.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 16. ile — Referans kuşkulu

Kayıt: `3.96.7`; inceleme güveni: yüksek.

> 1402'LİKLERE DÖNÜŞ VİZESİ Bumin , 4045 sayılı yasa ile getirilen ve 1402'liklerin giriş sınavını kazandıkları halde , sakıncalı olduklarının bildirilmesi nedeniyle işe alınmamalarının Anayasa'ya aykırı olduğu ve iptali yönünde oy kullandı .

- P21 seçimi: `ile / ADP / eksiz → ADP`
- Eski referans: `ile / CONJ / eksiz → CONJ`

4045 sayılı yasa ile getirilen: ile araç/dayanak ilişkisi kuruyor; iki eş görevli öğeyi bağlamıyor. ADP seçimi uygun.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 17. karşımızda — Etiketleme/temsil farkı

Kayıt: `3.121.30`; inceleme güveni: orta.

> Tabii , hangi koalisyon gelirse gelsin , ekonomik sorunlar değişmeden aynen karşımızda olacak ve bundan da kaçış yok .

- P21 seçimi: `karşı / NOUN / POSS_1_PLUR+CASE_LOC → NOUN`
- Eski referans: `karşı / ADJ / ZERO_NOUN+POSS_1_PLUR+CASE_LOC → NOUN`

Karşı + iyelik + bulunma ile ADJ + ZERO_NOUN üzerinden aynı sonuca gidiş, kökün sözlük türü/örtük adlaştırma tercihi; anlam farkı gösterilmedi.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 18. performansını — Referans kuşkulu

Kayıt: `3.170.19`; inceleme güveni: yüksek.

> Network destekte , network güvenilirliğini ve kalitesini arttırmak , kurumsal network entegrasyonu ve konfigürasyonu sağlamak , mevcut network'lerin performansını arttırmak , global bir intranet yaratmak gibi konular inceleniyor .

- P21 seçimi: `performans / NOUN / POSS_3_SING+CASE_ACC → NOUN`
- Eski referans: `performans / NOUN / POSS_2_SING+CASE_ACC → NOUN`

Mevcut networklerin performansını: açık tamlayan üçüncü kişi; ikinci tekil iyelik referansı bağlamla uyuşmuyor.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 19. birlikte — Seçici hatası adayı

Kayıt: `3.139.280`; inceleme güveni: orta.

> Aileniz , evlenmeden birlikte yaşamanıza nasıl bakar ?

- P21 seçimi: `birlikte / ADP / eksiz → ADP`
- Eski referans: `birlikte / ADV / eksiz → ADV`

Evlenmeden birlikte yaşamanıza: birlikte, yaşamak eylemini niteliyor; açık bir ile tümleyeni yok. Bu bağlamda ADV daha uygun; eksiltili tümleyen yaklaşımı ayrıca incelenebilir.

P148: seçim ve kabul davranışı bu örnekte değişmedi.

## 20. kurulabileceğinin — Referans kuşkulu

Kayıt: `3.99.16`; inceleme güveni: yüksek.

> Osmanlı'da dönemin Avrupası'na göre çok daha fazla hoşgörü olduğunu anlatan Fukuyama , Türkiye Cumhuriyeti'nin müslüman bir ülkede laik devletin kurulabileceğinin kanıtı konumunda bulunduğunu vurguladı .

- P21 seçimi: `kur / VERB / VOICE_PASS+ABILITY+PART_FUT+POSS_3_SING+CASE_GEN → NOUN`
- Eski referans: `kur / VERB / VOICE_PASS+ABILITY+PART_FUT+POSS_2_SING+CASE_GEN → NOUN`

Laik devletin kurulabileceğinin kanıtı: yan tümcenin açık öznesi devletin; ikinci tekil kişi iyeliği bağlamla uyuşmuyor, üçüncü tekil seçim uygun.

P148: seçim ve kabul davranışı bu örnekte değişmedi.
