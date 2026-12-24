# P285 · Geri vokal ve komşu kararları

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kart verisi](desenler.json) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md)

A1 sabit adayları sunar. A3 bir yol seçer. A2 o yolu kabul eder veya sözcüğü BPE’ye bırakır. P250’deki karşılaştırmada sağ sütun P249’a aittir. P251 aynı yerde P185’i ya da P249’u kullanabilir.

## D08 · Geri vokal · tüm kayıtlar

[İnceleme](SONUC.md) · 1.038 adres

**“Geri vokal yap…” dizisinde hangi sözcüğün kararı değişti?**

P247 ve P248’de “geri” için toplam 16 sıfat kabulü açıldı. P249 yalnız ortadaki “vokal”i BPE’den ad kabulüne geçirdi. P251 de 16 üçlüyü korudu.

İki ad kabulü kaynakla uyuşmuyor. 1.038 adres komşuları, tanıkları, kontrolleri ve erken kayıtları da içeriyor. Bu sayı hata veya bağımsız örnek sayısı olarak kullanılamaz.

D37’de üç sözcüğü birlikte incele. D38 sağdaki değişimleri, D39 sınırları, D40 ilk kayıtları, D41 tanıkları gösterir.

Üçlü (48), sağ karar farkları (64), kontrol sözcükleri (81), erken kayıtlar (216) ve tanıklar (26) birbirleriyle ve 378 çiftle örtüşebilir. D08 adreslerin birleşimidir. Etiket değişikliği önerisi üretilmedi.

## D37 · Üç sözcük, iki karar

[İnceleme](SONUC.md) · 48 adres

**Yalın “vokal” hangi aşamada 68886 olarak çıktı?**

P248’de 16 yerde ad ve sıfat adayı var. A3 onunda adı, altısında sıfatı seçti. Tamamı BPE kaldı. P249’da ad 16 kez yayımlandı. Sağdaki eylemin yolu ve ID’leri korundu.

Stefan Olsdal’da kaynak VERB veriyor. Bu tür iki aday arasında yok. Creeping Death’te ADJ adayı var, P248 adı zaten seçmiş. 14 uyum “vokal”in kaynak türü içindir.

Üçlüde “geri” sıfatını, müzik görevini bildiren adı ve yap/VERB kökünden gelen çekimi ayrı kaydet. Yalnız ortadaki sözcüğü görmek için kayıt türünde “Vokal ·” ile başlayan satırları seç.

### 16 doğrudan kullanım

Aşağıdaki puanlar “vokal” için P249’da aynı ad yoluna aittir. Eşik 0,876515. P248’in “vokal” çıktısı her satırda BPE [126, 119, 491]. P249’dan P251’e dek aynı konumda MORPH [68886] var. İlk sütundaki belge adını arşivde arayabilirsin.

| Belge | Geri için 217299 | Eylem | Vokal kaynağı | P248 seçimi | Tanıksız | Tanıklı | Vokal konumu |
|---|---|---|---|---|---:|---:|---|
| Stefan Olsdal | P248 | yapar | **VERB** | ADJ | 0,586083 | 0,985284 | `tr-wikipedia-000.conllu.xz/6140712@135` |
| Amy Lee | P247 | yapsa | NOUN | NOUN | 0,778265 | 0,994011 | `tr-wikipedia-000.conllu.xz/11504914@65` |
| Enya | P247 | yaptı | NOUN | NOUN | 0,699278 | 0,990987 | `tr-wikipedia-000.conllu.xz/14209097@49` |
| Christopher Wolstenholme | P247 | yapmaktadır | NOUN | NOUN | 0,645804 | 0,988534 | `tr-wikipedia-000.conllu.xz/14861222@135` |
| Deniz Seki | P247 | yapmış | NOUN | NOUN | 0,839181 | 0,995964 | `tr-wikipedia-000.conllu.xz/15705375@215` |
| Mirkelam | P248 | yaptı | NOUN | ADJ | 0,586083 | 0,985284 | `tr-wikipedia-001.conllu.xz/2328373@61` |
| Jeordie White | P247 | yaptı | NOUN | NOUN | 0,678959 | 0,990099 | `tr-wikipedia-001.conllu.xz/15681697@67` |
| Rain Phoenix | P247 | yaptı | NOUN | NOUN | 0,642402 | 0,988365 | `tr-wikipedia-001.conllu.xz/16122112@62` |
| No Doubt | P248 | yapmasıyla | NOUN | ADJ | 0,586083 | 0,985284 | `tr-wikipedia-002.conllu.xz/612290@59` |
| Harvest | P247 | yapmıştır | NOUN | NOUN | 0,611932 | 0,986766 | `tr-wikipedia-002.conllu.xz/1973674@47` |
| Creeping Death | P247 | yapmaya | **ADJ** | NOUN | 0,717547 | 0,991744 | `tr-wikipedia-002.conllu.xz/5831768@38` |
| B2K | P247 | yaparken | NOUN | NOUN | 0,701363 | 0,991076 | `tr-wikipedia-002.conllu.xz/17421119@45` |
| Orhan Atasoy | P248 | yaptı | NOUN | ADJ | 0,586083 | 0,985284 | `tr-wikipedia-003.conllu.xz/297143@81` |
| Fettah Can | P247 | yapması | NOUN | NOUN | 0,760475 | 0,993383 | `tr-wikipedia-003.conllu.xz/13724604@138` |
| Meghan Trainor | P248 | yaptı | NOUN | ADJ | 0,586083 | 0,985284 | `tr-wikipedia-004.conllu.xz/15641391@13` |
| Oyuna Devam | P248 | yapan | NOUN | ADJ | 0,586083 | 0,985284 | `tr-wikipedia-005.conllu.xz/5331754@25` |

### Yap kökü ve son tür

“Yapmaya” ad-fiil ve yönelme, “yaparken” zarf-fiil, “yapan” sıfat-fiil içeriyor. Son türden tek başına hareket edilirse bu kullanımların bir bölümü kaçabilir. Aşağıdaki yolların tümünde kök yap/VERB.

| Biçim | Kayıtlı yol | Yayımlanan ID’ler |
|---|---|---|
| yapar | yap + TAM_AOR + AGR_3_SING → VERB | [70014, 224230, 223729] |
| yapsa | yap + TAM_COND + AGR_3_SING → VERB | [70014, 224256, 223729] |
| yaptı | yap + TAM_PAST + AGR_3_SING → VERB | [70014, 224161, 223729] |
| yapmaktadır | yap + TAM_PROG2 + AGR_3_SING + COP_GENERAL → VERB | [70014, 224200, 223729, 222931] |
| yapmış | yap + TAM_EVID + AGR_3_SING → VERB | [70014, 224173, 223729] |
| yapmasıyla | yap + VN_MA + POSS_3_SING + CASE_INS → NOUN | [70014, 223150, 224063, 223981] |
| yapmıştır | yap + TAM_EVID + AGR_3_SING + COP_GENERAL → VERB | [70014, 224173, 223729, 222943] |
| yapmaya | yap + VN_MA + CASE_DAT → NOUN | [70014, 223150, 223485] |
| yaparken | yap + TAM_AOR + CONV_KEN → ADV | [70014, 224230, 223366] |
| yapması | yap + VN_MA + POSS_3_SING → NOUN | [70014, 223150, 224063] |
| yapan | yap + PART_AN → ADJ | [70014, 223171] |

Tam sözcük kararları (yerel kayıt) · P248 aday listeleri, sınır ve arama durumu, P249 puanları ve P251 yönlendirmesi.

## D38 · Sağ sözcükte 64 değişim

[İnceleme](SONUC.md) · 64 adres

**“Geri” aynı kalırken sağındaki karar da aynı mı kaldı?**

P250’deki P249 ile P251 karşılaştırıldığında 378 “geri” çıktısı aynı. Sağdaki 40 “vokaller” BPE’den MORPH’a geçti. 11 kabul BPE’ye döndü. 13 seçim ad yerine sıfat oldu ve çıktı BPE kaldı.

40 kabulün 34’ünde kaynak çoğul ad, altısında fiil. 64 konumun hepsinde sağ sözcüğün kararı P185’ten geliyor. 16 doğrudan üçlü bu kümenin dışında.

Yayımlanan ID ile seçilen adayı ayrı karşılaştır. 51 fiziksel değişimi 13 seçim değişimiyle tek hata toplamında birleştirme.

### 40 yeni çoğul ad kabulünde kaynak türü farklı olan altı konum

Altı kaynak da “vokaller” için olumsuz fiil etiketi taşıyor. Satırlar müzisyen adlarının yanında görev sıralıyor. Bu bağlamda çoğul ad okuması güçlü bir ajan yorumu. Altı konum dört belgeye ait.

| Belge | Kaynak cümle | Konum |
|---|---|---|
| Overkill | Dave Linsk – lead gitar,geri vokaller (1999–günümüz) | `tr-wikipedia-001.conllu.xz/14810095@29` |
| Overkill | Derek "The Skull" Tailer – ritim gitar,geri vokaller (2002–günümüz) | `tr-wikipedia-001.conllu.xz/14810109@44` |
| Maroon 5 | James Valentine - ana gitar, geri vokaller (2001–günümüz) | `tr-wikipedia-002.conllu.xz/8374531@34` |
| Maroon 5 | Jesse Carmichael - klavye, ritim gitar, geri vokaller (2000–günümüz) | `tr-wikipedia-002.conllu.xz/8374546@45` |
| Room for Squares | Clay Cook – geri vokaller / | `tr-wikipedia-002.conllu.xz/17785605@17` |
| Ugly Kid Joe | Cordell Crockett – bas gitar, geri vokaller (1991–1997) | `tr-wikipedia-002.conllu.xz/18535934@35` |

P251’de 11 kabulün BPE’ye dönüşünde kaynak dağılımı beş X, üç VERB ve üç NOUN. Örneğin Kate Bush kaydında “geri vokalleriyle katkıda bulundu” içindeki çekimli ad BPE’ye dönüyor. 13 değişimde P249 ad, P251 sıfat seçti. Her iki çıktı da BPE. Kaynak yedisinde ADJ, beşinde VERB, birinde NOUN.

378 çiftin içindeki 17 yalın 68886 çıktısının 16’sı hedef üçlüler. Kalanı Kataklysm belgesindeki “geri vokal Maurizio Lacono’nun” bağlamı. Bu ad P248’de de yayımlanmıştı. P249’un yeni kabulü olarak sayılmadı.

378 çiftin kayıtları (yerel kayıt) · Her satırda iki ayrı başlangıç konumu, kaynak çözümlemeleri ve iki aşamanın kararları bulunur.

## D39 · Kontroller ve ettirgenlik

[İnceleme](SONUC.md) · 81 adres

**“Yaptırdı”, “yapısı” ve “vokalleri ben yaptım” aynı kalıbı açmalı mı?**

P251, ettirgen yolu doğrudan bağdan çıkardı. Yazılmış sekiz doğrudan örnekte 68886 korundu. 12 yakın kontrolde özel kural açılmadı. Eski 43 kontrolün 37’si aynı kaldı.

43 kontrol 61 sözcük içeriyor. Altı farkın dördünde kaynak sıfat, P251 zarf. “Geri kalanın” eski zarf hedefine uyuyor. Marco Hietala’da kaynak X ve “vokal” BPE’de. Ettirgen sınırı bu örnek görüldükten sonra seçildi.

Sözcükler arasına giren ögeyi, ad çekimini ve yap/VERB yolundaki çatı eklerini denetle. Özel kuralın susması cümlenin yanlışlığını göstermez.

### Değişen altı kontrol

| Sözcük ve yakın bağlam | P250’de P249 | P251 | Kaynak | Konum |
|---|---|---|---|---|
| geri vitesten oluşan otomatik v | ADJ · BPE [1466] | ADV · MORPH [217302] | ADJ | `tr-wikipedia-001.conllu.xz/4257042@61` |
| geri vites ise elektrik motorlu | ADJ · BPE [1466] | ADV · MORPH [217302] | ADJ | `tr-wikipedia-003.conllu.xz/10694023@99` |
| geri bir ülkeyi süper güç düzey | ADJ · BPE [1466] | ADV · MORPH [217302] | ADJ | `ess_938@222` |
| geri noktalarda tutunmaya razı | ADJ · BPE [1466] | ADV · MORPH [217302] | ADJ | `00016112_37@112` |
| geri kalanın % 40'ı ise '' Hout | ADJ · BPE [1466] | ADV · MORPH [217302] | ADV | `3.168.11/15` |
| geri vokal, yeri geldiğinde ön | NOUN · MORPH [68886] | NOUN · BPE [126, 119, 491] | X | `tr-wikipedia-002.conllu.xz/1873080@22` |

43 kontrol (yerel kayıt) içinde iki “geri vites” kullanımı ayrı adresler. P251’in P185’e dönmesi dört kaynak sıfatına zarf kabulü getirmiş. “Geri kalanın” eşik belgesindeydi. Onu yeni doğrulama örneği olarak kullanma. Marco Hietala kaydındaki değişim aynı zamanda D38’de.

“Şarkıya geri vokal yaptırdı.” örneğinde P250’deki P249, 68886 yayımladı. P251, yap yolundaki VOICE_CAUS nedeniyle “geri” ve “vokal”i özel üçlüye yönlendirmedi. “Vokal”in ad önerisi korundu ve çıktı BPE [126, 119, 491] oldu.

“Parçanın geri vokal yapısı değişti.” örneğinde “yapısı” yazılışının ilk üç harfi yeterli kanıt sağlamıyor. “İki parçada geri vokalleri ben yaptım.” cümlesinde ise ad çekimli, özne arada. 20 yazılmış sınır örneği (yerel kayıt) yalnız özel kuralın kapsamını denetliyor.

## D40 · Eski eğitimde “geri”

[İnceleme](SONUC.md) · 216 adres

**Model “geri”yi hangi görevlerde gördü?**

P21’in 189 rakip adaylı eğitim satırının hepsinde sıfat adaydı. Hedefler 168 zarf ve 21 ad. P21 CALIB’de “Albümde geri vokalleri ben yapacağım” cümlesinde kaynak “geri”yi zarf olarak işaretlemiş.

P15’in 190 konumu, P21’in ayrı CALIB ve DEV kayıtları, P55’te üç sözcük ve P7’de bir karşıt örnek var. P21 iç kayıtları aynı TRAIN adreslerine bağlı. “Vokalisti” ayrı bir kök.

Bir sözcüğün metinde bulunması, belirli bir görevde hedef olması ve o görevi karşılayan adayın bulunması için ayrı sayaç tut.

P15’in “geri” yazılışlarında bir ek kayıt `2.1.5271/14` konumundaki “Geri düğmesini” ifadesi. P21 rakip aday üstverisinde bu konumun satırı yok. Nedenini bu dosya göstermiyor.

CALIB `3.145.25/1` ve `3.145.25/2` için P21 önerileri kaynakla uyumlu. “Geri” zarf, “vokalleri” çoğul ve üçüncü tekil iyelikli ad. Arşivdeki öneri kaydından fiziksel kabul sonucu çıkarılmadı. Aynı belgedeki “Ayrıca Athena'nın vokal yaptığı bir parça daha var” örneğinde “vokal” ad, “geri” yok.

P55/73’te “güçlü bir vokal” için P21 ad yolunu [68886] önerse de BPE’ye döndü. P55/76 ve P55/80’deki “geri alma” ve “geri konulacağına” kullanımlarında 217302 yayımlandı. P7’deki “geri çekilirken” bir sıfat–zarf karşıtlığıdır. Bu dört örnek doğrudan üçlülerin dışında.

Erken adresler (yerel kayıt) · P15, P21 eğitim üstverisi, iç değerlendirme, CALIB ve DEV. P7 ve P55 kayıtları önceki arşivden bağlandı.

## D41 · Belge başına tanık

[İnceleme](SONUC.md) · 26 adres

**Kapının dayandığı tanıklar hangi sözcüğü destekliyor?**

P246–P248 aynı 12 belgeden “geri” için birer tanık kullandı. P249’da 14 başka belgenin tanığı “vokal” için. 16 hedefte seçilen ad yolunun tanık katkısı öncesi puanı eşikten düşük.

Bu satırlar eğitim için seçilmiş tanıklar. P248, “geri” kararında komşu ad adayını kullanabiliyor. P249 da “geri” kararını kullandığı için iki kararın kanıtı birbirine bağlı.

Belge kimliğini, sözcüğün yerini ve tanığın desteklediği yolu birlikte sakla. Bir tanığın farklı aşamalardaki kullanımını yeni bir belge gibi sayma.

Belge tanıkları (yerel kayıt) · P246 için 12 belge geniş 378 konumun dışında. P249’un 14 belge tanığı bu kümenin içinde ve 16 doğrudan hedefin belgelerinden ayrı. Listelerdeki görev ve çekim örnekleri doğrudan “geri vokal yap…” kullanımına yalnız dolaylı destek verir.
