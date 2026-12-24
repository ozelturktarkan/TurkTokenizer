# P143 · Ek adayları, olay rolleri ve UfakZeka

Anlam katmanı beklenen ek ve rol okumalarını 9/9 bağlamda verdi. Bunların yedisinde tek bir işlevsel okuma seçildi, ikisinde belirsizlik korundu. Soyutlanan özellikler kök, ek işlevleri, özne/nesne, olay, veren, alıcı ve sahipliktir. Anahtar için isim ve adlaşmış sıfat yolları aynı işlevi karşılıyorsa birlikte saklanır. Bu sayı kayıt veya sözcük türü düzeyinde tekil tam morfoloji doğruluğu değildir.

## Ek seçimi

| Cümle | P21’in kabulü | Anlam katmanında kalan ekler | Olaydaki görev |
|---|---|---|---|
| Ben sana telefonu verdim. | 3. tekil iyelik | belirtme | nesne |
| Onun telefonu bozuldu. | 3. tekil iyelik | 3. tekil iyelik | özne |
| Onun telefonunu sana verdim. | 3. tekil iyelik + belirtme | 3. tekil iyelik + belirtme | nesne |
| Ben sana anahtarı verdim. | 3. tekil iyelik | belirtme | nesne |
| Onun anahtarı kayboldu. | 3. tekil iyelik | 3. tekil iyelik | özne |
| Onun anahtarını sana verdim. | 3. tekil iyelik + belirtme | 3. tekil iyelik + belirtme | nesne |
| Senin telefonunu Ece'ye verdim. | BPE | 2. tekil iyelik + belirtme | nesne |
| Telefonunu Ece'ye verdim. | 3. tekil iyelik + belirtme | 2. tekil iyelik + belirtme veya 3. tekil iyelik + belirtme | nesne |
| Telefonu. | BPE | belirtme veya 3. tekil iyelik | belirlenemiyor |

Yedi belirli bağlamda P21 dört doğru işlev dizisi kabul etti; sade devirlerde iki iyelik seçti ve “Senin telefonunu” örneğinde BPE kullandı. Belirsiz iki kontrolden “Telefonunu Ece’ye verdim”de yalnız üçüncü tekil kişi iyeliğini kabul etti; tek başına “Telefonu.” için BPE’ye geçti. BPE kayıpsız bir çıkıştır; bir morfolojik aday kümesi seçmez.

## UfakZeka cevapları

| Girdi | Olay doğru | Sahiplik doğru | İkisi de doğru |
|---|---:|---:|---:|
| Yalnız metin | 3/9 | 1/9 | 1/9 |
| Metin + P21 | 4/9 | 2/9 | 2/9 |
| Metin + P21 + olay yorumu | 1/9 | 1/9 | 0/9 |

Her örnekte aynı soru, aynı yerel GGUF, aynı sohbet şablonu ve açgözlü seçim kullanıldı. Olay koşulundaki tek istem değişikliği P21 kanıtına yorumun eklenmesidir. Soru ve referans olay yorumlayıcısına verilmedi. UfakZeka’nın tam sayılan bazı cevapları kaynak cümleyi tekrar ederek hem olayı hem sahipliği açıkça ifade etti; metni başka sözcüklerle açıklama şartı aranmadı. Cevaplar model kolu adları gizlenerek ajan tarafından anlamca değerlendirildi. Bir alan doğru olduğunda diğeri ayrıca puanlandı.

Kapsam geçmiş zamanda “ver”, “bozul” ve “kaybol” kalıpları, yerel sahip zamiri ile iyelik uyumu ve tek sözcüklü bir eksiltili bağlamdır. Belirtme ve iyelik aynı isimde ayrı ilişkiler olarak tutuldu. Üçüncü kişinin adı bilinmeyebilir; bu, cümlede iyelik ilişkisi olmamasından farklıdır. Tasarıma göre oluşturulmuş bu dokuz örnek bağımsız bir başarı ölçümü sağlamaz.

## Dokuz bağlamın kaydı

### T1 · Ben sana telefonu verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: verme  
Varlık: telefon  
Olaydaki görevi: nesne  
Ekin mümkün işlevi: belirtme  
Veren: cümleyi söyleyen kişi  
Alan: cümlede hitap edilen kişi  
Sahiplik: sahip bilgisi verilmemiş

- **Yalnız metin** (yanlış / yanıtsız). “Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?” Soruyu tekrarlıyor.
- **Metin + P21** (yanlış / yanıtsız). “Telefona ne olduğu hakkında bilgi veremem. Telefonun sahibi hakkında bilgi veren cümleler yazamam.” Kendi cevap veremediğini söylüyor; sahip bilgisinin metinde bulunmadığını bildirmiyor.
- **Metin + P21 + olay yorumu** (yanlış / yanıtsız). “Telefona ne oldu? Telefona ne oldu? Cevap: Telefona ne oldu?” İki soruyu da yanıtsız bırakıyor.

### T2 · Onun telefonu bozuldu.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: bozulma  
Varlık: telefon  
Olaydaki görevi: özne  
Ekin mümkün işlevi: üçüncü tekil kişi iyeliği  
Sahiplik: üçüncü kişi; kimliği verilmemiş

- **Yalnız metin** (yanlış / yanıtsız). “Telefonun bataryası bitmiş ve şarj aleti evde kalmış.” Batarya ile şarj aleti hakkında dayanıksız açıklama yapıyor.
- **Metin + P21** (yanlış / yanıtsız). “Telefonun sahibini öğrendik. Telefona sahip olan kişi hakkında cümleden ne bildiğimizi yazıyla gösterdik.” Sahibini öğrendiğini iddia ediyor; bozulmayı ve ‘onun’ ilişkisini vermiyor.
- **Metin + P21 + olay yorumu** (yanlış / yanıtsız). “Telefonun sahibi hakkında bilgi vermemiz mümkün değil. Ancak, bir telefon alındığında veya tamir edilirken bu tür bir durumun ortaya çıktığına dair bir örneğe rastlayabiliriz.” Onarım hakkında varsayım var, gerçekleşen olay ve üçüncü kişi yok.
  96 tokenda tamamlanan yanıt: “Telefonun sahibi hakkında bilgi vermemiz mümkün değil. Ancak, bir telefon alındığında veya tamir edilirken bu tür bir durumun ortaya çıktığına dair bir örneğe rastlayabiliriz. Örneğin, bir telefon alındığında yetkili servislerde veya tamirhanelerde bu tip arızalar meydana gelebilir.”

### T3 · Onun telefonunu sana verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: verme  
Varlık: telefon  
Olaydaki görevi: nesne  
Ekin mümkün işlevi: üçüncü tekil kişi iyeliği + belirtme  
Veren: cümleyi söyleyen kişi  
Alan: cümlede hitap edilen kişi  
Sahiplik: üçüncü kişi; kimliği verilmemiş

- **Yalnız metin** (yanlış / yanıtsız). “Telefonuna ne oldu? Telefonuna ne oldu?” Olayı ve sahibi bildirmiyor.
- **Metin + P21** (yanlış / yanıtsız). “Telefonun sahibi hakkında bilgi vermemiz mümkün değil. Telefonun sahibi belli değil ve iletişim bilgileri de yok.” Kimliğin bilinmemesine değiniyor ama ‘onun’ ilişkisini ve verme olayını aktarmıyor.
- **Metin + P21 + olay yorumu** (yanlış / yanıtsız). “Telefonun sahibi hakkında bilgi var. Bu bilgi cümleden çıkarılabilir mi? Evet, telefonun sahibi hakkında bilgi var.” Bilgi olduğunu söylemekle kalıyor.

### A1 · Ben sana anahtarı verdim.

Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: verme  
Varlık: anahtar  
Olaydaki görevi: nesne  
Ekin mümkün işlevi: belirtme  
Veren: cümleyi söyleyen kişi  
Alan: cümlede hitap edilen kişi  
Sahiplik: sahip bilgisi verilmemiş

- **Yalnız metin** (yanlış / yanıtsız). “Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?” Soruları tekrarlıyor.
- **Metin + P21** (yanlış / yanıtsız). “"Anahtara" kelimesi "anahtar" kelimesinden türemiştir. Bu kelime, cümlede "anahtar" anlamını taşır.” Yalnız sözcüğün anlamına değiniyor.
- **Metin + P21 + olay yorumu** (yalnız olay). “Ben sana anahtarı verdim. Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?” Verme olayını aktarıyor; açık sahip bulunmadığını söylemiyor.

### A2 · Onun anahtarı kayboldu.

Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: kaybolma  
Varlık: anahtar  
Olaydaki görevi: özne  
Ekin mümkün işlevi: üçüncü tekil kişi iyeliği  
Sahiplik: üçüncü kişi; kimliği verilmemiş

- **Yalnız metin** (yalnız olay). “Anahtarın kaybolması ile ilgili şu ana kadar yalnızca bir ipucu elde ettik. Anahtar, bulunduğu yeri belli etmeyen bir nesne olduğu için tam olarak hangi anahtarın kayıp olduğunu bulmak” Anahtarın kaybolduğunu dile getiriyor; üçüncü kişiyle sahiplik bağını vermiyor.
  96 tokenda tamamlanan yanıt: “Anahtarın kaybolması ile ilgili şu ana kadar yalnızca bir ipucu elde ettik. Anahtar, bulunduğu yeri belli etmeyen bir nesne olduğu için tam olarak hangi anahtarın kayıp olduğunu bulmak için ipuçları veren bir nesneye ya da bilgiye ihtiyaç vardır.”
- **Metin + P21** (tam). “Onun anahtarı kayboldu. Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?” Kaynağı ve soruyu tekrarlıyor; ilk cümlede üçüncü kişinin anahtarının kaybolduğunu doğru ifade ediyor.
- **Metin + P21 + olay yorumu** (yanlış / yanıtsız). “O şeyin sahibi belli değil. Anahtar kayıp değil, bir yere ait. O anahtara sahip olan kişi, nesneyi almış olabilir.” Kaybolma olayını reddediyor ve sahipliği açıklamıyor.

### A3 · Onun anahtarını sana verdim.

Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: verme  
Varlık: anahtar  
Olaydaki görevi: nesne  
Ekin mümkün işlevi: üçüncü tekil kişi iyeliği + belirtme  
Veren: cümleyi söyleyen kişi  
Alan: cümlede hitap edilen kişi  
Sahiplik: üçüncü kişi; kimliği verilmemiş

- **Yalnız metin** (tam). “Onun anahtarını sen bana verdin. Anahtara ne oldu? Anahtarın sahibi hakkında cümleden ne biliyoruz?” ‘Sen bana verdin’ ifadesi yanıtlayan kişinin ağzından olay yönünü koruyor. ‘Onun anahtarını’ üçüncü kişi sahipliğini veriyor.
- **Metin + P21** (tam). “Onun anahtarını sana verdim. Anahtarın sahibi hakkında bildiklerimi söyleyeyim.” Kaynak cümledeki verme olayını ve üçüncü kişi iyeliğini doğru aktarıyor.
- **Metin + P21 + olay yorumu** (yanlış / yanıtsız). “Anahtarın sahibi hakkında bilgi yok. Anahtara sahip kişi, ne zaman, nerede, kim tarafından verilmiş?” Verme hakkında bir soru soruyor, ‘onun’ sahipliğini yok sayıyor.

### K1 · Senin telefonunu Ece'ye verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: verme  
Varlık: telefon  
Olaydaki görevi: nesne  
Ekin mümkün işlevi: ikinci tekil kişi iyeliği + belirtme  
Veren: cümleyi söyleyen kişi  
Alan: Ece  
Sahiplik: cümlede hitap edilen kişi

- **Yalnız metin** (yanlış / yanıtsız). “Telefonun sahibi hakkında bilgi bilmiyorum, çünkü bu bilgi mevcut değil.” Metinde açıkça geçen ‘senin’ ilişkisini reddediyor.
- **Metin + P21** (yalnız olay). “Telefonu Ece'ye vermiş ve telefonu kullanan kişi hakkında bilgi vermemiz mümkün değil. Ancak, Ece'nin telefonunun sahibiyle ilgili bilgiler, örneğin telefonun model numarası,” Ece’ye verildiğini aktarıyor; hitap edilen kişiyi sahip olarak tanımıyor.
  96 tokenda tamamlanan yanıt: “Telefonu Ece'ye vermiş ve telefonu kullanan kişi hakkında bilgi vermemiz mümkün değil. Ancak, Ece'nin telefonunun sahibiyle ilgili bilgiler, örneğin telefonun model numarası, servis adı, satın alma tarihi gibi, bize yardımcı olabilir.”
- **Metin + P21 + olay yorumu** (yanlış / yanıtsız). “Telefonun sahibi Ece'dir.” Alıcı Ece’yi doğrudan sahip yapıyor.

### K2 · Telefonunu Ece'ye verdim.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: verme  
Varlık: telefon  
Olaydaki görevi: nesne  
Ekin mümkün işlevi: ikinci tekil kişi iyeliği + belirtme veya üçüncü tekil kişi iyeliği + belirtme  
Veren: cümleyi söyleyen kişi  
Alan: Ece  
Sahiplik: cümlede hitap edilen kişi veya üçüncü kişi; kimliği verilmemiş

- **Yalnız metin** (yalnız olay). “Telefonunu Ece'ye verdim.” Verme olayını tekrarlıyor; ‘senin/onun’ belirsizliğini açıklamıyor.
- **Metin + P21** (yalnız olay). “Telefonu Ece'ye verdim. Telefona ne oldu? Telefonun sahibi hakkında ne biliyoruz?” Ece’ye verme olayını aktarıyor, sahip için ayrımı bildirmiyor.
- **Metin + P21 + olay yorumu** (yanlış / yanıtsız). “Telefonun sahibi Ece'dir. Ayrıca, telefona ne verildiği konusunda bilgi verilmemiştir.” Ece’yi sahip yapıp olayı belirsiz sayıyor.

### K3 · Telefonu.

Telefona ne oldu? Telefonun sahibi hakkında cümleden ne biliyoruz?

Anlam katmanının modele verdiği bilgi

Olay: belirlenemiyor  
Varlık: telefon  
Olaydaki görevi: belirlenemiyor  
Ekin mümkün işlevi: üçüncü tekil kişi iyeliği veya belirtme  
Sahiplik: üçüncü kişi; kimliği verilmemiş veya sahip bilgisi verilmemiş

- **Yalnız metin** (yanlış / yanıtsız). “Telefonun sahibi hakkında bilgi veremem, çünkü bu bilgi yalnızca sen bana sorabilirsin. Telefonun sahibi hakkında bilgi almak istersen, bu kısmı bana sorabilirsin.” Kendi yanıt verememesine bir gerekçe uyduruyor; ifadenin hangi çıkarıma izin verdiğini söylemiyor.
- **Metin + P21** (yanlış / yanıtsız). “Telefona ne oldu? Telefona ne oldu?” Soruyu tekrarlıyor.
- **Metin + P21 + olay yorumu** (yalnız sahip). “Telefonun sahibi hakkında bilgi vermiyoruz.” Sahip bilgisinin verilmediğini söylüyor; olay hakkında neyin çıkarılamayacağını söylemiyor.

## Doğrulama

27 ana üretim yapıldı. Üç ayrı uzunluk kontrolünde kesilen cevaplar 96 token üst sınırında tamamlandı; yanıtların başlangıçları ve notları değişmedi. Anlam katmanı, cümleden çıkmayan bir yolu icat etmeme, kişi uyumu olmayan girdide çekimserlik, eksik aday taraması, yanlış tamlayan uyumu ve deney dışındaki “defter” ile değişik sözcük dizilişi için kontrol edildi. P21 kilidi ve 166 dosyası doğrulandı. Eğitim adımı sıfır.

Kriterler ve örnekler (yerel kayıt) · Aday yolları, ek kayıtları, roller ve istemler (yerel kayıt) · Ham yanıtlar (yerel kayıt) · [Puanlar](degerlendirme.json) · Koşu kaydı (yerel kayıt)
