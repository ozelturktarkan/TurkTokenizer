# P256 · “Çok” hangi sözcüğü ya da öbeği etkiliyor?

15 Aralık 2026 · Kayıt incelemesi · Ajan taslağı

**Üç DEV uyuşmazlığı içinde belirleyici okumasını en güçlü destekleyen örnek “çok yüzyıllar önce”.** “Çok radikalleştirici bir güç” için derece, “yönlerinden çok Kral ve heyeti” için karşılaştırma okuması güçlü. Son iki örnekte kaynak etiketinin ayrıca incelenmesi yararlı olur. Üçü de resmi uyuşmazlık sayısında kalıyor.

Kaynak metinler ve beş çözümleme (yerel kayıt) · TRAIN ve ek CALIB örnekleri (yerel kayıt) · [Dosya özetleri](receipt.json) · P255 sonucu (yerel kayıt)

## Kayıtlardaki ortak nokta

P185 ve P249 beş konumda da **çok + ADV** yolunu önerdi. Bu yolun ek dizisi boş, tek morfoloji kimliği `153767`. P21 kayıtlarında her konum için dört aday var. Kaynak yolu da her seferinde adaylar arasında. İki model sağ komşunun hem türünde hem tam yolunda anlaşıyor. Beş sağ komşunun önerisi de P21 kaynak yoluyla eşleşiyor.

| Küme ve kayıt | Metin parçası | “çok” kaynağı | Sağdaki ortak öneri | P254 puanı |
|---|---|---|---|---:|
| DEV 3.99.38 | partiyi **çok** radikalleştirici bir güç | DET | radikal → BECOME → VOICE_CAUS → V_AGENT | 0,908193 |
| DEV 3.144.8 | Önce , **çok** yüzyıllar önce | DET | yüzyıl → NUMBER_PL | 0,806005 |
| DEV 3.252.14 | yönlerinden **çok** Kral ve heyeti | ADJ | kral, eksiz | 0,722097 |
| CALIB 3.37.36 | çekmekten **çok** dürbünle kuşları izlerken | ADV | dürbün → CASE_INS | 0,680189 |
| CALIB 3.299.101 | için **çok** taciz ediyorlar | ADV | taciz, eksiz | 0,672105 |

Beşi de `other_nominal` grubunda. P254 eşiği 0,668114. Korunan iki CALIB puanı da üç DEV puanının altında. Bu grupta tek bir alt sınırı yükselterek iki doğru kabulü koruyup üç uyuşmazlıktan birini elemek mümkün değil. Bunlar kapı puanları, doğruluk olasılığı olarak yorumlanmamalı.

Üç DEV hedefinde P185 ve P251, zarf önerisine rağmen BPE `[434]` çıkardı. P249, P254 ve P255 aynı zarfı MORPH `[153767]` olarak çıkardı. CALIB satırları, P254’ün açtığı ve P255’in koruduğu ortak önerilerdir. CALIB komşuları için arşivdeki öneriler kullanıldı. Komşunun gerçekte hangi kimliklerle çıktığına dair varsayım yapılmadı.

## Beş bağlamın dilsel incelemesi

### 1. Bir gücün niteliği · DEV 3.99.38

> İslami bir partiyi çok radikalleştirici bir güç olarak nötralize edebilirseniz

Kaynakta hedef `çok+Det`. “Radikalleştirici” için kayıtlı yol **radikal → radikalleş → radikalleştir → radikalleştirici**. Son adım eylemden ad türetiyor. İki A3 bu yolda birleşse de iki kolun da bu komşu için fiziksel çıktısı BPE.

“Bir güç” tekil bir öbek. “Ne kadar radikalleştirici?” sorusuna “çok” yanıtı doğal. “Çok sayıda güç” okumasını “bir” zayıflatıyor. Türetilen ad öbek içinde niteleyici işlev görebiliyor. Bu yüzden ADV önerisi dilsel olarak savunulabilir. Kaynağın DET tercihi ayrıca incelenmeli.

TRAIN 3.355.6’daki “çok etkileyici bir heykeldi” yakın bir karşı örnek. Sağ öneri yine `V_AGENT` ile bitiyor. Burada kaynak ADV ve hedefte iki kolun ortak öneri koşulu sağlanmış. Bu ekin tek başına reddi doğru bir ortak öneriyi de hedefler.

### 2. Sürenin miktarı · DEV 3.144.8

> Önce , çok yüzyıllar önce , İsrail topraklarından kovulmuştu Museviler .

Kaynakta `çok+Det`. İlk “Önce” ile hedef arasındaki virgül komşuluğu kesiyor. Sağda **yüzyıl + lar** var. Ardından gelen “önce” ADV. “Birçok yüzyıl önce” yorumu miktarı çoğul zaman adına bağlıyor. Tüm öbeğin zamanı belirtmesi, içindeki “çok”un da zorunlu olarak zarf olduğu anlamına gelmiyor. “Çok önce” benzeri uzaklık vurgusu da olası.

Bu üç kayıt içinde kaynakla uyumlu bir seçici düzeltmesi için en güçlü aday bu. Doğru DET yolu A1’de var. A2 ancak zarf kabulünden vazgeçip BPE’ye dönebilir. DET yolunu seçmek A3’ün işi.

### 3. İki konunun karşılaştırılması · DEV 3.252.14

> Ziyaretin siyasi ve ekonomik yönlerinden çok Kral ve heyeti hakkında dedikodulara ve magazin haberlerine geniş verildi .

Kaynakta `çok+Adj`. Solda **yön + ler + i + nden** var. Kayıtlı ekler çoğul, üçüncü tekil iyelik ve ayrılma durumu. İki A3 aynı çözümlemeyi öneriyor. İki kol da “yönlerinden” için BPE çıkarıyor. Sağda “Kral” eksiz ad, “ve” bağlaç, “heyeti” iyelikli ad.

“Ziyaretin yönlerinden ziyade Kral ve heyeti hakkındaki haberler” okuması, “çok sayıda kral” okumasından daha doğal. Sıfat etiketi bu bağlamda incelemeye değer. Kaynak cümlenin sonundaki “geniş verildi” ifadesi aynen korunuyor. Okuma, eksik olabilecek bir sözcüğü varsaymaya dayanmıyor.

### 4. İki etkinliğin karşılaştırılması · CALIB 3.37.36

> Turistlerin çoğunu harabelerin fotoğrafını çekmekten çok dürbünle kuşları izlerken görebilirsiniz

Kaynakta `çok+Adverb`. **Çek + mek + ten** adlaşmış eylem ve ayrılma durumu taşıyor. **Dürbün + le** araç bildiriyor. “İzlerken” ise `izle → TAM_AOR → CONV_KEN`. Fotoğraf çekme ile kuş izleme karşılaştırılıyor. “Çok” dürbünleri saymıyor.

Önceki örnekte ayrılma eki iyelikli bir ada, burada mastara geliyor. İki örnekte de “-DAn çok” karşılaştırmaya elverişli. Kaynakta hedef türleri farklı. Tek başına ayrılma ekine dayalı bir karar bu iki örneği ayıramaz. TRAIN 1.2.736 “Bencillikten çok bir rahibe fedakarlığı” ve 1.15.164 “bir çaba olmaktan çok bir oyun” örneklerinde kaynak ADV. Bunların sağında DET var. İsim grubuna eklenmediler.

### 5. Birleşik yüklem · CALIB 3.299.101

> Beni gay zannettikleri için çok taciz ediyorlar .

Kaynakta `çok+Adverb`. “Taciz” eksiz bir ad, “ediyorlar” ise **et → TAM_PROG1 → AGR_3_PLUR**. Birlikte yüklem kuruyorlar. “Çok” eylemin yoğunluğunu veya sıklığını belirtebiliyor. Her iki yorum da zarfı destekliyor.

TRAIN 3.5.162 “çok mücadele eder” ve 3.186.27 “çok yardım etmiş” örneklerinde de hedef ADV ve ortak öneri var. TRAIN 1.7.184 “çok dikkat etmelidir” için kaynak DET ve ortak öneri yok. Adın ardından “etmek” gelmesi de kaynak türünü tek başına belirlemiyor.

## TRAIN desteğinin sınırı

P255’in kayıtlı 674 TRAIN konumu içindeki `other_nominal/NOUN` grubunda 45 belgeden 58 örnek var. Bunların 31’inde “çok” ADV, 27’sinde başka türde. **Ortak öneri koşulunu sağlayan 24 örneğin tamamı ADV.** Aşağıdaki ayrım sağdaki iki A3’ün seçtiği yolun son ek olayına dayanıyor. Kaynak türleri “çok”a ait.

| Sağ önerinin son olayı | Kayıt | ADV | DET | ADJ | PROPN | Hedefte ortak öneri |
|---|---:|---:|---:|---:|---:|---:|
| Çoğul · NUMBER_PL | 6 | 0 | 6 | 0 | 0 | 0 |
| Eylemden ad · V_AGENT | 6 | 1 | 3 | 1 | 1 | 1 |
| Ek olayı yok | 28 | 20 | 7 | 1 | 0 | 14 |
| Araç · CASE_INS | 0 | 0 | 0 | 0 | 0 | 0 |
| Diğer son olaylar | 18 | 10 | 4 | 4 | 0 | 9 |

Çoğul grubundaki altı sözcük “şeyler”, “iyiler”, “gariplikler”, “acılar”, “yanlışlar” ve “terleyenler”. Altı ayrı belgede geçiyorlar. Bunların yalnız üçünde “yüzyıllar” gibi tek olay çoğul eki. Diğerlerinde çoğuldan önce türetim veya tür değişimi var. Bu altı örnek yanlış zarf kabulü olarak sayılamaz.

Ayrı CALIB karşılaştırmasında “çok işler” DET, “çok etkileyici” ADV, “çok düşündürücü” DET, “çok candan” ADV ve “çok dışına” ADJ. Beşinde de ortak öneri koşulu sağlanmamış. Bu örnekler 34 doğru CALIB kabulüne katılmadı. Özellikle 3.37.32 ve 3.299.1, iki koruma örneğiyle aynı belgelerden geliyor.

## Karar

P255’teki **41 ek doğru ve 3 ek uyuşmazlık** P251’e göre aynen korunuyor. Bu beş örnekten bir kural, yeni eşik veya eğitim etiketi çıkarılmadı. P21 kararlı sürüm. Bu inceleme tekrar bakılan geliştirme verisine dayanıyor. İnsan doğrulaması veya bağımsız başarı ölçümü yapılmadı.

Sonraki adım için öncelik çoğul zaman adlarını ve diğer çoğul adları TRAIN içinde karşılaştırmak. Önce iki modelin gerçekten ortak zarf önerdiği konumlarda karşıt kaynak türü desteği aranmalı. Kapsamı genişletmek için P254’ün mevcut TRAIN kayıtları kullanılabilir. Eşik altında kalanlar ayrı tutulmalı. Karşıt kanıt bulunmazsa karar değişmemeli. Diğer iki DEV örneği ayrı bir kaynak incelemesinde kalmalı.
