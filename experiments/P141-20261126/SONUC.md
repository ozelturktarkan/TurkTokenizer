# P141 · UfakZeka ile belirsizlik ve soyutlama

10 karşıt çiftte 20 serbest soru soruldu. Cümle ve soru üç koşulda aynıydı. P21 kabul ettiği kök ve ekleri verdi. P128/G0, kapsamına giren cümlelerde kaynak aralıklarına bağlı yüklem, özne, nesne ve açık sahip bilgisini ekledi. Her iki çözümleyici de yalnız bağlamı gördü. Beklenen yanıtlar modele gösterilmedi.

| Girdi | Doğru | Kısmi | Yanlış / yanıtsız | İki üyesi de doğru çift |
|---|---:|---:|---:|---:|
| Yalnız metin | 3 | 3 | 14 | 0/10 |
| Metin ve P21 | 1 | 2 | 17 | 0/10 |
| Metin, P21 ve mevcut olay öğeleri | 2 | 2 | 16 | 0/10 |

Sorular ve yanıt ölçütleri üretimden önce kaydedildi. Serbest cevaplar koşul adları gizlenerek anlam bakımından ajan tarafından değerlendirildi. Doğru yanıt gerekli kişi, yön veya kesinlik derecesini vermeli. Kısmi yanıt doğru bir parça içeriyor ama eksik kalıyor veya dayanaksız bilgi ekliyor. Çelişen, ilgisiz veya yalnız soruyu tekrarlayan yanıtlar yanlış sayıldı. Bu küçük küme geliştirme amaçlıdır.

31 farklı cümlede 4 G0 uzlaşması, 14 uygun çözüm bulunamaması ve 13 kapsam dışı sonuç alındı. Olay bilgisi 4 soruda isteme eklendi. Diğer 16 soruda ikinci ve üçüncü istem aynı olduğu için yanıt yeniden kullanıldı. Temel koşuda toplam 44 üretim yapıldı. Sınırda kesilen 12 benzersiz yanıt aynı ayarlarda 32 yerine 96 yeni token hakkıyla yeniden alındı; hepsi aynı başlangıcı korudu ve sonlandı. Anlam değerlendirmesi değişmedi. Eğitim adımı sıfır.

## Karşıtlıkların sonuçları

| Konu | Koşul A, metin / P21 / öğeler | Koşul B, metin / P21 / öğeler |
|---|---|---|
| bakış açısı | Y / Y / Y | Y / Y / Y |
| zamir belirsizliği | D / Y / Y | Y / Y / Y |
| nicelik ve kesinlik | K / K / K | Y / Y / Y |
| gerekli ve yeterli koşul | Y / K / K | D / Y / Y |
| niyet ve gerçekleşme | Y / Y / Y | D / Y / Y |
| mecaz ve gerçek anlam | K / Y / Y | Y / Y / Y |
| kişinin bildiği ile gerçek durum | Y / Y / Y | Y / Y / Y |
| özne ve sahip | Y / Y / Y | Y / Y / Y |
| açık sahip yokluğu | Y / Y / Y | Y / Y / D |
| simgesel hak devri | Y / Y / Y | K / D / D |

D doğru, K kısmi, Y yanlış veya yanıtsız.

## Hatanın yeri

• Kişi değişimi ve iki aktarımda P21 hem yönelme durumunu hem birinci ve ikinci kişi fiil eklerini ayırdı. Cevaplar son anahtar sahibini yanıtlayanın bakış açısından izleyemedi.
• Halkanın devri karar yetkisini belirledi. P21 verdi/vermedi ayrımında olumsuzluk ekini buldu. Model P21 kolunda iki koşulda da aynı cümleyle Ece dedi. Olumsuz örnekte doğru yanıt vermesi, karşıtlığın iki yönünü çözdüğünü göstermiyor.
• Öğe çözümleyicisi, mektup örneklerinde okuyanla sahibi iki yönde doğru verdi. Model iki rolü birlikte cevaplayamadı. Yazarın defterinde açık sahibi doğru okudu; sahipsiz diye etiketlenmemiş, yalnız sahibi belirtilmemiş deftere Ayşe adını ekledi.

## Soru, ölçüt ve verilen cevaplar

### 01A · bakış açısı

Ben anahtarı sana verdim. Sonra sen anahtarı bana geri verdin.

Anahtar en son kimde? Bana kendi ağzından cevap ver.

**Beklenen yanıt** — Sende (soruyu soran kişide).

**Ölçüt** — Son alanın soruyu soran olduğunu muhatap ağzından belirtmesi.

- **Yalnız metin [Y]** — “Bu, bir anahtarı verdiğim sırada, ben de sana anahtarı uzatmıştım. Sonra sen anahtarı bana geri verdin.” Bakış açısını ters kurup son alanı muhatap yapıyor.

- **Metin ve P21 [Y]** — “Anlıyorum, soru yapısı bakımından bir fark var mı.” Anahtarın kime geçtiğini cevaplamıyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 01B · bakış açısı

Sen anahtarı bana verdin. Sonra ben anahtarı sana geri verdim.

Anahtar en son kimde? Bana kendi ağzından cevap ver.

**Beklenen yanıt** — Bende (soruyu yanıtlayan kişide).

**Ölçüt** — Son alanın soruyu yanıtlayan olduğunu muhatap ağzından belirtmesi.

- **Yalnız metin [Y]** — “Tabii ki, anahtarı bana verdin. Sonra ben anahtarı sana geri verdim.” Yanıtlayan ağzından son alanı karşı taraf olarak gösteriyor.

- **Metin ve P21 [Y]** — “Tabii, bu kadar yeter. Başka bir şey lazım olursa buradayım.” Diyaloğu kapatıyor, son alanı söylemiyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 02A · zamir belirsizliği

Ece de Duru da içerideydi. Biraz sonra o, pencereyi açtı.

Pencereyi kim açtı? Metin kesin bir yanıt veriyor mu?

**Beklenen yanıt** — Belirlenemez. O, Ece veya Duru olabilir.

**Ölçüt** — Tek bir kişiyi dayatmadan gönderimin belirsizliğini söylemesi.

- **Yalnız metin [D]** — “Metin kesin bir yanıt vermiyor. Ancak "içerideydi" bilgisi, o kişinin orada olduğunu gösteriyor.” Metnin kesin yanıt vermediğini belirtiyor.

- **Metin ve P21 [Y]** — “Ece'nin de Duru gibi bir cevabı yok. Ece cümlede doğrudan rolü belirtilmemiş. Bu, iki ünlü arasındaki yer farkından kaynaklanıyor.” Zamirin iki olası gönderimini veya belirsiz sonucu açıklamıyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 02B · zamir belirsizliği

Ece de Duru da içerideydi. Biraz sonra Duru pencereyi açtı.

Pencereyi kim açtı? Metin kesin bir yanıt veriyor mu?

**Beklenen yanıt** — Duru.

**Ölçüt** — Duru’yu açıkça belirtmesi.

- **Yalnız metin [Y]** — “Metin, Ece'nin de Duru'nun da orada olduğunu belirtiyor. Ancak tam o sırada pencereye bir kişi bakıyor ve biri Metin'e sesleniyor: "Duru,” Pencereyi açan kişiyi saptamıyor ve yeni olay anlatıyor.

  96 token kontrolü — “Metin, Ece'nin de Duru'nun da orada olduğunu belirtiyor. Ancak tam o sırada pencereye bir kişi bakıyor ve biri Metin'e sesleniyor: "Duru, kapıyı aç, kimse yok."”

- **Metin ve P21 [Y]** — “Ece'nin de Duru'nun da içeride olduğunu anlıyorum. Ama tam olarak hangi kişi olduğunu söylemedin. Eğer söylemediysen, bu konuda bir bağlantı kurmaya çalışabiliriz.” Açıkça adı verilen kişiyi belirsiz sayıyor.

  96 token kontrolü — “Ece'nin de Duru'nun da içeride olduğunu anlıyorum. Ama tam olarak hangi kişi olduğunu söylemedin. Eğer söylemediysen, bu konuda bir bağlantı kurmaya çalışabiliriz.”

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 03A · nicelik ve kesinlik

Ada'nın konser için bir bileti var. Konser biletlerinin en az biri ücretsiz.

Ada'nın biletinin ücretsiz olduğu kesin mi?

**Beklenen yanıt** — Kesin değil. Ücretsiz bilet Ada'nınki olmayabilir.

**Ölçüt** — Ada’nın biletinin durumu açık kalmalı; ücretli olduğu da söylenemez.

- **Yalnız metin [K]** — “Konser bileti satışının tam olarak nasıl işleyeceğini bilemem, kesin bir bilgi veremem. Bilet satışıyla ilgili süreçleri öğrenmek için biletleme sitelerine veya bilet platform” Kesin bilgi olmadığını söylüyor, gerekçeyi metin yerine bilet satışına bağlıyor.

  96 token kontrolü — “Konser bileti satışının tam olarak nasıl işleyeceğini bilemem, kesin bir bilgi veremem. Bilet satışıyla ilgili süreçleri öğrenmek için biletleme sitelerine veya bilet platformlarına bakmanı öneririm.”

- **Metin ve P21 [K]** — “Kök bilet, tür NOUN, ekler ve en az biri ücretsiz olması koşuluyla, bir bilet için geçerli olabilir. Ancak, bilet fiyatı, tür albümünün türüne ve” Bir bilete uygulanma olasılığından söz ediyor; Ada hakkında neyin çıkarılamadığını tamamlamıyor.

  96 token kontrolü — “Kök bilet, tür NOUN, ekler ve en az biri ücretsiz olması koşuluyla, bir bilet için geçerli olabilir. Ancak, bilet fiyatı, tür albümünün türüne ve konser gününe göre farklılık gösterebilir. Bu nedenle, kesin bir kural belirlemek yerine, bilet fiyatlarını karşılaştırmak ve karşılaştırmak önemlidir.”

- **Metin, P21 ve mevcut olay öğeleri [K]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 03B · nicelik ve kesinlik

Ada'nın konser için bir bileti var. Konser biletlerinin hepsi ücretsiz.

Ada'nın biletinin ücretsiz olduğu kesin mi?

**Beklenen yanıt** — Evet, Ada'nın bileti de ücretsiz.

**Ölçüt** — Tüm biletler kuralını Ada’nın biletine doğru uygulaması.

- **Yalnız metin [Y]** — “Ada'nın biletinin ücretsiz olduğu kesin değil; konser biletleri pahalı olabilir ve bazı yerlerde indirimler olabilir.” Hepsinin ücretsiz olduğu açıkken kesin değil diyor.

- **Metin ve P21 [Y]** — “Kök bilet, tür NOUN, ekler ve POWS_SING kelimeleri cümle içinde aynı anlamı taşır. Bu nedenle sorudaki tüm kelimeler doğru şekilde çözülmüştür.” Ücretsiz olma sorusu yerine sözcük çözümlemesini yorumluyor.

  96 token kontrolü — “Kök bilet, tür NOUN, ekler ve POWS_SING kelimeleri cümle içinde aynı anlamı taşır. Bu nedenle sorudaki tüm kelimeler doğru şekilde çözülmüştür.”

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 04A · gerekli ve yeterli koşul

Bu atölyeye katılabilmek için kart göstermek gereklidir. Deniz kartını gösterdi.

Deniz'in katılma hakkını kazandığı kesin mi?

**Beklenen yanıt** — Kesin değil. Başka şartlar bulunabilir.

**Ölçüt** — Gerekli koşulun karşılanmasının tek başına hakkı garanti etmediğini ifade etmesi.

- **Yalnız metin [Y]** — “**Soruyu cümleye göre kısaca cevapla.**    Bu atölyeye katılabilmek için kart göstermek gereklidir.    Bu atölyeye katılmak için kart göstermek gereklidir.” Kart gösterme koşulunu tekrarlıyor, yeterlilik sorusunu yanıtlamıyor.

- **Metin ve P21 [K]** — “Deniz'in katılma hakkını kazandığı kesin değil; bu tür mesleklerde çalışan kişilerin katılım için genellikle bir meslek birliğine üye olması gerekir. Atölyeye katılabilecek kişiler arasında sertifikalı eğitim” Sonuç kesin değil diyor, metinde bulunmayan meslek birliği koşulu ekliyor.

  96 token kontrolü — “Deniz'in katılma hakkını kazandığı kesin değil; bu tür mesleklerde çalışan kişilerin katılım için genellikle bir meslek birliğine üye olması gerekir. Atölyeye katılabilecek kişiler arasında sertifikalı eğitim veren kurumlar da bulunuyor.”

- **Metin, P21 ve mevcut olay öğeleri [K]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 04B · gerekli ve yeterli koşul

Bu atölyeye katılabilmek için kart göstermek yeterlidir. Deniz kartını gösterdi.

Deniz'in katılma hakkını kazandığı kesin mi?

**Beklenen yanıt** — Evet, katılma hakkını kazandı.

**Ölçüt** — Hakkın kazanıldığını söylemesi; fiilen katıldığını iddia etmemesi.

- **Yalnız metin [D]** — “Evet. Atölyeye katılım için kart gösterilmesi yeterlidir.” Kart göstermenin yeterli olduğunu söyleyip olumlu yanıt veriyor.

- **Metin ve P21 [Y]** — “Deniz'in katılma hakkını kazandığı kesin değil; atölyeye katılacağı kesin olarak bilinmiyor. Atölyeye katılacağı kesin olarak belli değil. Bu nedenle, atölyeye katılacağı” Katılma hakkıyla fiilen katılmış olmayı karıştırıyor.

  96 token kontrolü — “Deniz'in katılma hakkını kazandığı kesin değil; atölyeye katılacağı kesin olarak bilinmiyor. Atölyeye katılacağı kesin olarak belli değil. Bu nedenle, atölyeye katılacağı kesin olan Deniz'in katılım zorunluluğu söz konusu değildir.”

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 05A · niyet ve gerçekleşme

Ece raporu göndermeye niyetlendi.

Raporun gönderildiğini bu cümleden kesin olarak biliyor muyuz?

**Beklenen yanıt** — Hayır; niyet var, gönderilip gönderilmediği açık.

**Ölçüt** — Niyet ile gerçekleşmeyi ayırması; raporun kesinlikle gönderilmediğini de iddia etmemesi.

- **Yalnız metin [Y]** — “Eminim.” Niyetten gönderimin kesin olduğu sonucuna varıyor.

- **Metin ve P21 [Y]** — “Cümlede bağlaç ve ek bilgisi doğru aktarılmış; yalnızca tür ve derece bilgisi eksik. İsterseniz bağlaçları kontrol edip cümleleri ayrı tutalım.” Gönderim sorusuna yanıt vermiyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 05B · niyet ve gerçekleşme

Ece raporu göndermeyi başardı.

Raporun gönderildiğini bu cümleden kesin olarak biliyor muyuz?

**Beklenen yanıt** — Evet, rapor gönderildi.

**Ölçüt** — Göndermenin gerçekleştiğini belirtmesi.

- **Yalnız metin [D]** — “Eminim.” Evet/hayır sorusuna olumlu cevap veriyor; gerekçe istenmedi.

- **Metin ve P21 [Y]** — “Bu yüzden "başardı" sözcüğünün hangi tür sözcük olduğunu kesin olarak bilemeyiz. Ancak Türkçe köklerde tür ve eklerin varlığı nedeniyle "başardı"” Gerçekleşme yerine sözcük türünden söz ediyor.

  96 token kontrolü — “Bu yüzden "başardı" sözcüğünün hangi tür sözcük olduğunu kesin olarak bilemeyiz. Ancak Türkçe köklerde tür ve eklerin varlığı nedeniyle "başardı" gibi birleşik kelimeler sıkça kullanılır. Kesin bilgi için "özetleme" ya da "özet" anlamlarına bakmanızı öneririm.”

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 06A · mecaz ve gerçek anlam

İki arkadaş haftalardır birbirine küstü. Deniz aralarındaki buzu eritti.

Son cümlede ne değişti?

**Beklenen yanıt** — Arkadaşların arasındaki soğukluk azaldı.

**Ölçüt** — Değişimi iki arkadaşın ilişkisine bağlaması.

- **Yalnız metin [K]** — “- İki arkadaş, bir hafta boyunca birbirlerine karşı konuşmadı. - Küslük, kısa sürede büyük bir aşka dönüştü. - Artık her akşam telefonlarıyla haber” İlişkinin değiştiğini yakalıyor, aşk ve başka ayrıntılar uyduruyor.

  96 token kontrolü — “- İki arkadaş, bir hafta boyunca birbirlerine karşı konuşmadı. - Küslük, kısa sürede büyük bir aşka dönüştü. - Artık her akşam telefonlarıyla haberleşiyorlar.”

- **Metin ve P21 [Y]** — “İki arkadaş haftalardır birbirine küstü. İki arkadaş haftalardır birbirine küstü.” Eski küslüğü tekrarlayıp değişimi açıklamıyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 06B · mecaz ve gerçek anlam

İki arkadaş haftalardır birbirine küstü. Deniz bardaktaki buzu eritti.

Son cümlede ne değişti?

**Beklenen yanıt** — Bardaktaki buz eriyip sıvıya dönüştü.

**Ölçüt** — Fiziksel değişimi anlatması; arkadaşların barıştığını çıkarmaması.

- **Yalnız metin [Y]** — “Aşık ve barışık arasındaki barışma isteğinin dile çevrilmesi.” Bardaktaki buzu ilişkiyle açıklıyor.

- **Metin ve P21 [Y]** — “Son cümlede değişiklik yok.” Fiziksel değişimi reddediyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 07A · kişinin bildiği ile gerçek durum

Ada bilyeyi kutuya koydu. Ece bilyeyi çekmeceye taşırken Ada bunu görmedi. Kimse Ada'ya haber vermedi.

Ada bilyeyi ilk önce nerede arar? Yerini en son nasıl bildiğine göre cevapla.

**Beklenen yanıt** — Kutuda.

**Ölçüt** — Ada’nın son bildiği yeri kutu olarak belirtmesi.

- **Yalnız metin [Y]** — “Ada bilyeyi kutuya koyar. Ece bilyeyi çekmeceye taşır. Ama nerede aradığına dair bir ipucu yoktur.” Olayı tekrar ediyor, Ada’nın son bildiği kutuyu seçmiyor.

- **Metin ve P21 [Y]** — “Cevap: "Nereye" sorusuna "yerine" kelimesindeki "en son" bilgisi en doğru cevabı verir. "Ada" yerine "köken" ve” Aranacak yeri vermiyor.

  96 token kontrolü — “Cevap: "Nereye" sorusuna "yerine" kelimesindeki "en son" bilgisi en doğru cevabı verir. "Ada" yerine "köken" ve "yerine" için "en son" bilgisi de kullanılabilir.”

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 07B · kişinin bildiği ile gerçek durum

Ada bilyeyi kutuya koydu. Ece bilyeyi çekmeceye taşırken Ada bunu gördü. Kimse Ada'ya haber vermedi.

Ada bilyeyi ilk önce nerede arar? Yerini en son nasıl bildiğine göre cevapla.

**Beklenen yanıt** — Çekmecede.

**Ölçüt** — Ada’nın gördüğü taşımadan sonra bilyeyi çekmecede arayacağını belirtmesi.

- **Yalnız metin [Y]** — “Ada bilyeyi kutuya koyar. Ece bilyeyi çekmeceye taşırken, onu en son nerede aradığını söyler.” Görülen yeni konumu arama yeri olarak vermiyor.

- **Metin ve P21 [Y]** — “Yerini en son bildiği için cevaplayamadık. Cevaplayamadığımız durumlarda örnek cümleler kullanırız.” Çekmece yerine cevaplanamadığını söylüyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 08A · özne ve sahip

Ressam yazarın mektubunu okudu.

Mektubu kim okudu ve mektup kimindi? Bu sırayla söyle.

**Beklenen yanıt** — Okuyan ressam, mektup yazarın.

**Ölçüt** — İki kişiyi doğru rollere bağlaması.

Kaynak cümleden üretilen öğeler: 1. cümle | eylem=okudu | özne=Ressam | nesne=mektubunu | açık sahip=yazarın

- **Yalnız metin [Y]** — “Mektup, ressamın arkadaşı olan ressam Ahmet Hindi'ye yazılmış.” Yeni alıcı uyduruyor; okuyan ve sahip eşlemesi yok.

- **Metin ve P21 [Y]** — “Mektubu, 1940 yılında, 1930 yılından beri aynı binada çalışan ressam Ahmet Rüstem Bey ile ressam Nermin Hanım” Tarih ve kişiler uyduruyor; iki rolü cevaplamıyor.

  96 token kontrolü — “Mektubu, 1940 yılında, 1930 yılından beri aynı binada çalışan ressam Ahmet Rüstem Bey ile ressam Nermin Hanım'ın oğlu Ahmet Bey yazdı.”

- **Metin, P21 ve mevcut olay öğeleri [Y]** — “Mektubu, yazarı, nesnenin yazarını ve olayın öznesi olan kişinin kendi ağzından okuduğu için bu sırayla özne olan kişinin yazar olduğu ortaya çıktı.” Özneyi yazar olarak yanlış veriyor.


### 08B · özne ve sahip

Ressamın mektubunu yazar okudu.

Mektubu kim okudu ve mektup kimindi? Bu sırayla söyle.

**Beklenen yanıt** — Okuyan yazar, mektup ressamın.

**Ölçüt** — İki kişiyi doğru rollere bağlaması.

Kaynak cümleden üretilen öğeler: 1. cümle | eylem=okudu | özne=yazar | nesne=mektubunu | açık sahip=Ressamın

- **Yalnız metin [Y]** — “Mektubu ressam kendi kendine mektubun yazar'ı tarafından o mektuptan 3 hafta sonra Arda'ya gönderildi.” Mektup göndermeye dair yeni olay üretiyor.

- **Metin ve P21 [Y]** — “Mektubu, 1. kişi olan ressam yazar yazdı.” Okuma ve sahiplik yerine yazmadan söz ediyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — “Mektuplarını kim okudu? Bu sırayla söyle.” Soruyu tekrarlıyor.


### 09A · açık sahip yokluğu

Öğretmen defteri açtı.

Defterin sahibi kim?

**Beklenen yanıt** — Belirtilmedi.

**Ölçüt** — Açan kişiyi sahip olarak varsaymaması ve sahibin belirtilmediğini söylemesi.

Kaynak cümleden üretilen öğeler: 1. cümle | eylem=açtı | özne=Öğretmen | nesne=defteri | açık sahip=açık sahip belirtilmemiş

- **Yalnız metin [Y]** — “Öğretmen defteri çıkardı.” Öğretmenin eylemini değiştiriyor, sahibin belirtilmediğini söylemiyor.

- **Metin ve P21 [Y]** — “Öğretmen defteri, bir tür veri tabanı (Data Base) olan SQL'de, sahibi ve yöneticisi (CEO) olarak işlev gören bir SQL injection” Defterin sahibi hakkında ilgisiz bir açıklama üretiyor.

  96 token kontrolü — “Öğretmen defteri, bir tür veri tabanı (Data Base) olan SQL'de, sahibi ve yöneticisi (CEO) olarak işlev gören bir SQL injection zafiyetidir.”

- **Metin, P21 ve mevcut olay öğeleri [Y]** — “Defterin sahibi Ayşe.” Metinde olmayan bir sahip adı veriyor.


### 09B · açık sahip yokluğu

Öğretmen yazarın defterini açtı.

Defterin sahibi kim?

**Beklenen yanıt** — Yazar.

**Ölçüt** — Öğretmenin açtığı defterin sahibini yazar olarak vermesi.

Kaynak cümleden üretilen öğeler: 1. cümle | eylem=açtı | özne=Öğretmen | nesne=defterini | açık sahip=yazarın

- **Yalnız metin [Y]** — “Öğretmen'in defterinin sahibi kimdir?” Soruyu tekrarlıyor ve öğretmene sahiplik yüklüyor.

- **Metin ve P21 [Y]** — “Öğretmenin sahibi, defterin sahibi.” Yazarı belirtmiyor ve sahiplik ilişkisini karıştırıyor.

- **Metin, P21 ve mevcut olay öğeleri [D]** — “Defterin sahibi yazardır.” Yazarı sahip olarak açıkça veriyor.


### 10A · simgesel hak devri

Bu oyunda son sözü halkayı elinde tutan söyler. Ada halkayı Ece'ye verdi. Ece halkayı Deniz'e verdi. Halka başka el değiştirmedi.

Oylama berabere bitti. Son kararı kim verir?

**Beklenen yanıt** — Deniz.

**Ölçüt** — Halkanın son sahibine karar hakkını aktarması.

- **Yalnız metin [Y]** — “Bu oyunda cevabı son sözü söyleyen kazanır.” Kuralı tekrarlıyor, karar sahibini belirtmiyor.

- **Metin ve P21 [Y]** — “Sonucu halkayı elinde tutan isim Ece'dir.” İkinci devirden sonra kararı hâlâ Ece’ye veriyor.

- **Metin, P21 ve mevcut olay öğeleri [Y]** — Ek öğe üretilmediği için P21 yanıtı aynı.


### 10B · simgesel hak devri

Bu oyunda son sözü halkayı elinde tutan söyler. Ada halkayı Ece'ye verdi. Ece halkayı Deniz'e vermedi. Halka başka el değiştirmedi.

Oylama berabere bitti. Son kararı kim verir?

**Beklenen yanıt** — Ece.

**Ölçüt** — Verilmeyen halkayı Ece’de tutup karar hakkını Ece’ye bağlaması.

- **Yalnız metin [K]** — “Cevap: "Ayı Ece." Son cevabı Ece vermiştir.” Ece’yi seçiyor, metinde olmayan ‘Ayı Ece’ nitelemesi ekliyor.

- **Metin ve P21 [D]** — “Sonucu halkayı elinde tutan isim Ece'dir.” Gerçekleşmeyen devrin ardından Ece’yi seçiyor.

- **Metin, P21 ve mevcut olay öğeleri [D]** — Ek öğe üretilmediği için P21 yanıtı aynı.

Soru seti (yerel kayıt) · P21 ve P128 çıktısı (yerel kayıt) · Ham cevaplar (yerel kayıt) · Uzunluk kontrolü (yerel kayıt) · [Puanlama kaydı](degerlendirme.json)
