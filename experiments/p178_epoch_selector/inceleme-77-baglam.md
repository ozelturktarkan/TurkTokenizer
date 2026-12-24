# P178 · İyelik ve belirtme için 77 bağlam eşleştirmesi

Yeniden kullanılan DEV belgelerinde P178’in seçimi, tekil fiziksel ek ID’si olan 77 belirtme referansıyla uyuşmuyor. Her hedef için aynı yüzey (Türkçe küçük harf), kök ve son ekten önceki kanonik zincirle iki işlevi de taşıyan TRAIN kaydı bulundu. 77 hedef 35 farklı biçim ve köke karşılık geliyor. Aynı sözcüğün tekrar eden DEV örnekleri aynı TRAIN çiftine bağlandı.

## Sözdizimsel inceleme

| DEV okuması | Hedef | Bulgular |
|---|---:|---|
| Açık belirtme | 20 | P178’in iyelik seçimi cümleyle uyuşmuyor. P21 bunların 17’sinde doğru tam yolu seçti. İkisinin de kaçırdığı üç hedef cesareti, tadı ve mercimeği. |
| İyelik veya isim tamlaması | 51 | P178’in iyelik okuması cümleyle uyumlu. Kaynaktaki belirtme referansı incelemeye aday. |
| Karar ertelendi | 6 | İki süre öbeği (ömürler boyu, ömür boyu), iki ayrı yazılmış hâl eki (Cumhuriyeti ni/nin), olduğu izlenimi yayılmasından ve toz şekeri ekleyip. |

Bunlar tek bir bağlamsal okumanın sonuçlarıdır. Kaynak etiketleri aynen saklandı. 77 örnek, bu hata türü özellikle seçilerek oluşturulduğu için oranlar tüm DEV’e veya üretime genellenemez. TRAIN çifti seçiminde iki ayrı belgeden, rolü görülebilen örnekler tercih edildi. Eğitimdeki kaynak etiketleri otomatik etiket veya önceki proje incelemesidir.

## Puanı hangi girdi taşıyor?

Puan farkı = belirtme adayının A3 puanı − iyelik adayının A3 puanı. Pozitif değer belirtmeyi, negatif değer iyeliği destekler. Bunlar olasılık veya A2 güven puanı değildir. A3’ün kaydedilmiş 3. epoch ağırlıkları, özgün aday envanteri ve bağlam işleviyle 77 seçimin tamamı tekrar hesaplandı. Fiil ve tamlayan sütunlarında gösterilen sayı, işaretlenen konumun sözcük, iki/üç harfli son parça ve varsa mastar/tamlayan yüzey işaretlerinin toplam farkıdır. Birleşik fiillerde belirtilen parçalar toplandı. Bu sütunlar bağlam puanına zaten dahildir.

- **20 açık belirtmenin 20’sinde** sözcükten gelen puan iyeliğe çalışıyor (ortanca −1,618). Ortak katkılar sınıf sabitinde −0,498, isim özelliğinde −0,583, türetimsiz gövde özelliğinde −0,584 puan. Kök ve biçimin katkısı sözcükle değişiyor.
- **15/20** örnekte bütün bağlam belirtmeye puan ekliyor (20 örnekte ortanca +0,821). Yalnız nesneyi alan fiil veya birleşik fiilin kendi konumuna bakınca 10 pozitif, 9 negatif ve 1 sıfır görülüyor. Sıfır olan gerçekleştirir beşinci sözcük. Model, iki yönde en çok dört sözcük okuyor ve harf dışı ilk birimde duruyor.
- **51 iyelik okumasının 45’inde** tamlayanın veya tamlamayı kuran sözcüğün konumları işaretlenebildi. Bu konumlar 33 örnekte iyeliği, 8 örnekte belirtmeyi destekledi. Dördünde katkı sıfırdı. Kalan altıda örtük sahip veya bütün bir alıntı gibi nedenlerle tek bir sözcüğe puan atanmadı. Sözcük penceresine girmeyen özel adın kendi katkısı sıfırdır. Model o konumda ayrıca bir sınır özelliği kullanabilir.
- **34 okunabilir TRAIN çiftinin** 14’ünde iki bağlam da beklenen işlevi öne çıkardı. Diğer 20 çiftte model seçilmiş belirtme örneğinde de iyeliği öne çıkardı. Bunlar amaçlı eşleştirilmiş TRAIN örnekleridir. 35. biçim olan boyu için tek TRAIN belirtme etiketi “ömür boyu taşıma hakkı” bağlamında. Taşınan şey süre olmadığı için bunu doğrulanmış bir belirtme örneği saymadık.

“Bir değerler sistemi oluşturmuş” ve “tavuk suyu da kullanabilirsiniz” ifadelerinde fiil bir nesne alıyor ve tamlamanın içindeki ek iyelik işlevinde kalıyor. “Hazırladığınız sosu mantının üzerinde gezdirin” cümlesindeyse tamlayan mantının, üzerinde sözcüğüne bağlı. P178’in özelliklerinde hangi öğenin hangi sözcüğe bağlandığını kodlayan bir girdi bulunmuyor.

## 77 DEV hedefi

Her satırdaki TRAIN bağlantısı aşağıdaki iki örneğe gider. Yerel puan hedef sözcüğün özelliklerini, bağlam puanı bütün komşuları ve sınırları kapsar. Son sütun ikisinin toplamıdır. Çizgi, o rol için bir sözcük işaretlenmediğini gösterir.

| Sıra · kayıt/birim | TRAIN | Kaynak cümlede hedef | İnceleme | Nesne alan fiil (katkı) | Tamlayan (katkı) | Yerel | Bağlam | Toplam |
|---|---|---|---|---|---|---:|---:|---:|
| 1 · 3.7.21/6 | [E17](#e17) | Özetle bu tıklatma **işi** ve oda denetimi zor iş ... | **İyelik.** Tıklatma işi, oda denetimi ile birlikte özne. | — | tıklatma (-0,057) | -1,433 | -0,505 | -1,938 |
| 2 · 3.7.67/2 | [E20](#e20) | Madde **metni** , bizim kuşağın dahi anlamakta zorlanacağı… | **İyelik.** Madde metni, dolu yükleminin öznesi. | — | Madde (-0,035) | -1,579 | -1,366 | -2,944 |
| 3 · 3.7.75/8 | [E28](#e28) | Madeni parayı kabul etmeme **suçu** ve bu suçun cezası niçin Türk Ceza Kanunu'nda… | **İyelik.** Kabul etmeme suçu ile bu suçun cezası, edilgen düzenlenmiş yüklemine bağlı. | — | etmeme (-0,025) | -1,667 | -0,198 | -1,865 |
| 4 · 3.34.43/2 | [E27](#e27) | Şelalenin **suyu** ancak nisan - haziran aylarında fazlalaşıyor . | **İyelik.** Şelalenin suyu fazlalaşıyor. | — | Şelalenin (-0,803) | -0,962 | -1,331 | -2,293 |
| 5 · 3.58.9/16 | [E24](#e24) | …, marka çekirdeğinde öyle çoklu bir değerler **sistemi** var ki , bu sistemin öyle penaltı kaçırmayla… | **İyelik.** Değerler sistemi var. | — | değerler (-0,112) | -1,935 | -0,861 | -2,797 |
| 6 · 3.58.10/10 | [E24](#e24) | Beckham , öyle bir değerler **sistemi** oluşturmuş ki , markasını en üst dereceden… | **İyelik.** Oluşturulan şey bir değerler sistemi. Belirtisiz nesnenin içindeki tamlama eki korunuyor. | oluşturmuş (-0,016) | değerler (-0,112) | -1,935 | -0,709 | -2,644 |
| 7 · 3.58.12/14 | [E09](#e09) | 35 yaşına geldi mi , çoğunun futbol **hayatı** biter . | **İyelik.** Çoğunun futbol hayatı biter. | — | çoğunun + futbol (-0,244) | -1,647 | +0,057 | -1,590 |
| 8 · 3.59.7/32 | [E22](#e22) | …olduğu , diğeri de 35'lik Hooijdonk'un müthiş **performansı** . | **İyelik.** Hooijdonk’un performansı. Özel adın içindeki kesme işareti A3 penceresini kesiyor. | — | Hooijdonk'un (0,000) | -1,626 | -1,244 | -2,870 |
| 9 · 3.59.16/10 | [E13](#e13) | Bu unutkanlıkla ilgili bir vitamin **ilacı** . | **İyelik.** Bir vitamin ilacı. | — | vitamin (-0,694) | -1,633 | -2,046 | -3,679 |
| 10 · 3.59.17/10 | [E09](#e09) | Yoğun ve stresli bir iş **hayatı** olanların sıkça kullandığı unutkanlık giderici… | **İyelik.** İş hayatı olanlar. | — | iş (+0,050) | -1,647 | -0,100 | -1,747 |
| 11 · 3.59.17/26 | [E13](#e13) | …kullandığı unutkanlık giderici bir vitamin **ilacı** . | **İyelik.** Bir vitamin ilacı. Aynı cümledeki hayatı ayrı hedeftir. | — | vitamin (-0,694) | -1,633 | -2,033 | -3,667 |
| 12 · 3.68.14/24 | [E25](#e25) | …davranır , G.Saray 6 - 0'ın stresiyle bu **skoru** nasıl telafi ederiz ? derdine düşerse , bu… | **Belirtme.** Bu skoru telafi eden özne biz. | telafi + ederiz (-0,013) | — | -1,658 | +1,085 | -0,573 |
| 13 · 3.68.38/16 | [E03](#e03) | F.Bahçe , G.Saray , Beşiktaş ömürler **boyu** sürecek bir rekabet içindeler . | **Açık değil.** Ömürler boyu süre bildiriyor. Kalıplaşmış kullanım. | — | — | -1,725 | -0,415 | -2,140 |
| 14 · 3.68.79/2 | [E17](#e17) | Bu **işi** de antrenör ve menajer gerçekleştirir . | **Belirtme.** Bu işi gerçekleştiren antrenör ve menajer. Yüklem sağda beşinci sözcük. | gerçekleştirir (0,000) | — | -1,433 | +0,918 | -0,515 |
| 15 · 3.68.102/4 | [E31](#e31) | Bu davranış **türü** yalnızca Bülent için geçerli değil , tüm… | **İyelik.** Bu davranış türü geçerli. | — | davranış (+0,182) | -1,741 | -0,281 | -2,022 |
| 16 · 3.86.38/30 | [E02](#e02) | …sonu gelmeyen koşuları sayesinde , insan **beyni** büyük bir gelişim gösterdi . | **İyelik.** İnsan beyni özne. Gösterilen şey bir gelişim. | — | insan (+0,042) | -1,669 | -0,608 | -2,277 |
| 17 · 3.96.20/12 | [E34](#e34) | Bumin , " Yetim kalan kız **çocuğu** ile erkek çocuk arasında hukuksal bir… | **İyelik.** Kız çocuğu ile erkek çocuk arasında. | — | kız (-0,022) | -1,782 | -0,900 | -2,682 |
| 18 · 3.99.3/34 | [E11](#e11) | …Fukuyama , " Türkiye'de iş dünyasının güvene **ihtiyacı** olduğu görülüyor " dedi . | **İyelik.** İş dünyasının ihtiyacı. Güvene, ihtiyaç sözcüğünün yönelme tümleci. | — | dünyasının (-0,225) | -1,503 | +0,041 | -1,462 |
| 19 · 3.99.22/10 | [E08](#e08) | Geleneksel olarak kültürel bir islam **hareketi** midir veya modern bir hareket midir '… | **İyelik.** Bir islam hareketi midir. | — | islam (-0,079) | -1,701 | -0,745 | -2,446 |
| 20 · 3.99.25/34 | [E08](#e08) | …, resmileştirilmesi 1920'li Avrupa'da faşizm **hareketi** yaşandı . | **İyelik.** Faşizm hareketi yaşandı. | — | faşizm (-0,022) | -1,701 | +0,166 | -1,535 |
| 21 · 3.99.26/10 | [E08](#e08) | Ayrıca Mısır'da da İslami Kardeşlik **Hareketi** ortaya çıktı . | **İyelik.** Kardeşlik Hareketi ortaya çıktı. | — | Kardeşlik (-0,157) | -1,701 | -0,178 | -1,879 |
| 22 · 3.99.28/14 | [E08](#e08) | Burada orjinal , geleneksel bir İslama dönüş **hareketi** olarak tanıtılıyor . | **İyelik.** Dönüş hareketi olarak tanıtılıyor. | — | dönüş (-0,009) | -1,701 | -0,144 | -1,845 |
| 23 · 3.100.7/36 | [E16](#e16) | …ifadedir ) dedikten sonra , ( ancak , bunun **içeriği** bir an önce doldurulmalıdır ) demesi , yine… | **İyelik.** Bunun içeriği doldurulmalıdır. Fiil edilgen. | — | bunun (-0,626) | -1,687 | -1,302 | -2,989 |
| 24 · 3.100.8/18 | [E11](#e11) | Her iki ifade de , hükümetin bu konuyu tartışma **ihtiyacı** içinde olduğunu açıkça göstermektedir . | **İyelik.** Tartışma ihtiyacı. Bu konuyu, tartışmanın nesnesi. | — | tartışma (-0,078) | -1,503 | -0,551 | -2,054 |
| 25 · 3.100.27/6 | [E28](#e28) | İşsizliği azaltmazsanız , **suçu** da azaltamazsınız " diye konuştu . | **Belirtme.** Azaltamazsınız fiilinin nesnesi suçu. | azaltamazsınız (+0,005) | — | -1,667 | +0,236 | -1,431 |
| 26 · 3.124.16/24 | [E14](#e14) | …göstermedi , ancak yetkili kurullarında bu **ismi** değerlendirmek üzere izin istediler . | **Belirtme.** Değerlendirilen şey bu isim. Sonraki istediler fiilinin nesnesi izin. | değerlendirmek (+0,334) | — | -1,724 | +1,717 | -0,007 |
| 27 · 3.124.33/14 | [E15](#e15) | Üç lider , ortaklar arasında uzlaşmazlık olduğu **izlenimi** yayılmasından endişe etti . | **Açık değil.** Olduğu izlenimi yayılmasından ifadesinde tamlama veya aktarım eksikliği olası. | — | — | -1,626 | +0,029 | -1,597 |
| 28 · 3.137.6/66 | [E09](#e09) | …önce yaşamıştı ABDULLAH VE SÜLEYMAN Fazıl'ın **hayatı** , o zamanın saray okulu olan ' Enderun ' da… | **İyelik.** Fazıl’ın hayatı Enderun’da geçti. Kesme işareti taşıyan sol sözcük puanlayıcıya girmiyor. | — | Fazıl'ın (0,000) | -1,647 | -0,378 | -2,025 |
| 29 · 3.137.15/4 | [E01](#e01) | Gönlümde sevgi **ateşi** tutuşur ama arzumu kimselere açamazdım . | **İyelik.** Sevgi ateşi tutuşur. | — | sevgi (-0,023) | -1,655 | -0,444 | -2,100 |
| 30 · 3.137.72/32 | [E18](#e18) | …önce kaleme alınıp serbestçe okunmuş olan bir **kitabı** bugün yayınlayamıyoruz ! ' | **Belirtme.** Bir kitabı bugün yayınlayamıyoruz. | yayınlayamıyoruz (+0,322) | — | -1,728 | +0,263 | -1,464 |
| 31 · 3.139.110/2 | [E17](#e17) | Yaptığınız **işi** nasıl tanımlıyorsunuz ? | **Belirtme.** Yaptığınız işi tanımlıyorsunuz. | tanımlıyorsunuz (+0,152) | — | -1,433 | -0,345 | -1,778 |
| 32 · 3.139.190/4 | [E09](#e09) | Ama iş **hayatı** beni fena halde heyecanlandırıyor . | **İyelik.** İş hayatı özne. Heyecanlandırdığı kişi beni sözcüğüyle belirtilmiş. | — | iş (+0,050) | -1,647 | -0,356 | -2,003 |
| 33 · 3.144.6/57 | [E30](#e30) | …, " " Burası için de bir şarkı yazın '' **talebi** üzerine üretmişti bu şarkıyı . | **İyelik.** Alıntının tamamı talebi sözcüğünü niteliyor. Üretilen şey bu şarkıyı. | — | — | -1,649 | +0,330 | -1,319 |
| 34 · 3.144.22/4 | [E32](#e32) | Dolayısıyla 508 **yılı** aşıp müziğiyle , diliyle günümüze gelmeyi… | **Belirtme.** 508 yılı aşan Sefarad kültürü. | aşıp (+0,012) | — | -1,812 | +0,425 | -1,387 |
| 35 · 3.144.72/37 | [E18](#e18) | …hayatını içeren " " Biz Kadınlar '' adlı bir **kitabı** yayımlandı . | **İyelik.** Bir kitabı yayımlandı. Edilgen yayımlandı, kitabın sahibini cümle açıkça söylemiyor. | — | — | -1,728 | +0,200 | -1,528 |
| 36 · 3.170.52/18 | [E23](#e23) | …tüm dünyada iş bulma imkanını yakalayacakları **programı** tavsiye ediyor . | **Belirtme.** Programı tavsiye ediyor. Yakalamak fiilinin nesnesi imkânını. | tavsiye + ediyor (+0,084) | — | -1,721 | +0,152 | -1,569 |
| 37 · 3.172.4/0 | [E17](#e17) | **İşi** olanlar bile iş arıyor , CV sayılarında yüzde… | **İyelik.** İşi olanlar, bir işe sahip olan kişiler. | — | — | -1,433 | +0,356 | -1,077 |
| 38 · 3.172.41/16 | [E11](#e11) | …İlk 500 şirkete bakın hepsinin kalifiye insana **ihtiyacı** var . | **İyelik.** Hepsinin insana ihtiyacı var. | — | hepsinin (-0,133) | -1,503 | +0,239 | -1,264 |
| 39 · 3.172.45/0 | [E22](#e22) | **PERFORMANSI** DÜŞÜK OLAN GİTTİ Müge Yalçın ( Arthur Andersen… | **İyelik.** Performansı düşük olan kişi. Sahip, açık bir tamlayan olarak yazılmamış. | — | — | -1,626 | +0,324 | -1,302 |
| 40 · 3.172.50/20 | [E17](#e17) | …şirketler çok daha önce yapmaları gereken ' bu **işi** kaç kişiyle yapabilirim ' sorusunun cevabını… | **Belirtme.** Yapılacak şey bu iş. | yapabilirim (-0,005) | — | -1,433 | +0,796 | -0,636 |
| 41 · 3.172.52/4 | [E06](#e06) | Şirketler bu **dönemi** doğru değerlendirirlerse bir daha böyle işten… | **Belirtme.** Şirketler bu dönemi değerlendiriyor. | değerlendirirlerse (-0,011) | — | -1,789 | +1,052 | -0,736 |
| 42 · 3.172.54/6 | [E17](#e17) | Çünkü şu an **işi** doğru yapanı bulmak gerekiyor . | **Belirtme.** İşi yapan kişiyi bulmak gerekiyor. İşi, yapanı sözcüğüne bağlanır. | yapanı (-0,018) | — | -1,433 | -0,103 | -1,536 |
| 43 · 3.172.57/12 | [E17](#e17) | Gerçekten iyi olan kişi krize rağmen **işi** daha iyi yapmaya devam eder , böylece kötüler… | **Belirtme.** İşi yapmaya devam eden kişi. | yapmaya (+0,038) | — | -1,433 | -0,009 | -1,442 |
| 44 · 3.175.4/8 | [E23](#e23) | Evet , Kemal Derviş'in **programı** ekonomik bir program ama ; eğer ekonomide… | **İyelik.** Kemal Derviş’in programı. Kesme işareti sol sözcüğün katkısını kesiyor. | — | Derviş'in (0,000) | -1,721 | +0,319 | -1,402 |
| 45 · 3.194.33/14 | [E11](#e11) | …SOLUYORLAR Yem yetiştirilen tarlaların gübre **ihtiyacı** da tesisten sağlanıyor . | **İyelik.** Tarlaların gübre ihtiyacı sağlanıyor. | — | tarlaların + gübre (-0,211) | -1,503 | -0,631 | -2,134 |
| 46 · 3.206.8/2 | [E05](#e05) | Türkiye **Cumhuriyeti** laik , demokratik ve çağdaş bir yapıya… | **İyelik.** Türkiye Cumhuriyeti özne. | — | Türkiye (+0,058) | -1,816 | +0,142 | -1,674 |
| 47 · 3.206.9/8 | [E04](#e04) | Bu olaya karışanlar bu **cesareti** nereden buluyor ? | **Belirtme.** Karışanlar bu cesareti buluyor. | buluyor (-0,037) | — | -1,671 | +1,570 | -0,101 |
| 48 · 3.206.15/36 | [E05](#e05) | …da " Bu çirkin saldırı , iktidarın Türkiye **Cumhuriyeti** ni nasıl bir karanlığın içine sürüklemek… | **Açık değil.** Cumhuriyeti ve ni kaynakta iki ayrı birim. Tüm öbek nesne, dış hâl ayrı yazılmış. | — | — | -1,816 | -0,452 | -2,269 |
| 49 · 3.206.16/22 | [E12](#e12) | …, şeriat sevdalılarına cesaret veren AKP **iktidarı** sorumludur . | **İyelik.** AKP iktidarı sorumludur. | — | AKP (-0,040) | -1,509 | +0,440 | -1,069 |
| 50 · 3.206.17/8 | [E05](#e05) | Bu saldırı , Türkiye **Cumhuriyeti** nin temel değerlerine yöneltilmiştir " dedi . | **Açık değil.** Cumhuriyeti ve nin kaynakta ayrı. Türkiye Cumhuriyeti’nin temel değerleri anlamı var. | — | — | -1,816 | -0,092 | -1,909 |
| 51 · 3.228.4/2 | [E29](#e29) | Bu **tadı** en yoğun olarak alabileceğiniz doğal besin ise… | **Belirtme.** Alabileceğiniz şey bu tat. | alabileceğiniz (-0,009) | — | -1,668 | +1,145 | -0,523 |
| 52 · 3.228.12/94 | [E27](#e27) | …boy domates á 8 - 10 su bardağı soğuk kemik **suyu** ( et ya da tavuk suyu da kullanabilirsiniz )… | **İyelik.** Malzeme listesinde kemik suyu. | — | kemik (-0,104) | -0,962 | -0,855 | -1,817 |
| 53 · 3.228.12/106 | [E27](#e27) | …su bardağı soğuk kemik suyu ( et ya da tavuk **suyu** da kullanabilirsiniz ) Sokarıç için : á 2… | **İyelik.** Tavuk suyu da kullanabilirsiniz. Tüm tamlama belirtisiz nesne. | kullanabilirsiniz (-0,014) | tavuk (+0,062) | -0,962 | -0,182 | -1,144 |
| 54 · 3.228.16/2 | [E27](#e27) | Çorbanın **suyu** kaynamaya başlayınca , haşlanmış mercimeği… | **İyelik.** Çorbanın suyu kaynamaya başlıyor. | — | Çorbanın (-0,749) | -0,962 | -1,091 | -2,053 |
| 55 · 3.228.16/12 | [E19](#e19) | Çorbanın suyu kaynamaya başlayınca , haşlanmış **mercimeği** ilave edip 10 dakika daha pişirdikten sonra… | **Belirtme.** İlave edilen şey haşlanmış mercimek. | ilave + edip (+0,987) | — | -1,579 | +0,959 | -0,620 |
| 56 · 3.228.22/120 | [E27](#e27) | …tuz , karabiber Sos için á 4 su bardağı et **suyu** á 2 yemek kaşığı domates salçası á 2 su… | **İyelik.** Malzeme listesinde et suyu. | — | et (-0,119) | -0,962 | +0,601 | -0,361 |
| 57 · 3.228.32/2 | [E26](#e26) | Hazırladığınız **sosu** mantının üzerinde gezdirin . | **Belirtme.** Gezdirilen şey sos. Mantının, üzerinde sözcüğüne bağlı. | gezdirin (-0,008) | — | -1,294 | -0,421 | -1,716 |
| 58 · 3.240.6/20 | [E10](#e10) | 1 - Akrabalık , eş dost , particilik , delege **hesabı** , hatır gönül . | **İyelik.** Listede delege hesabı. | — | delege (-0,010) | -1,697 | -1,340 | -3,038 |
| 59 · 3.240.19/2 | [E21](#e21) | Bu **notu** alan bürokrat daha sonra belgeyi bazı… | **Belirtme.** Notu alan kişi bürokrat. | alan (+0,066) | — | -1,659 | +1,028 | -0,630 |
| 60 · 3.240.28/2 | [E24](#e24) | Hidrofor **sistemi** : Mahmut Açıkgöz . | **İyelik.** Hidrofor sistemi, başlık. | — | Hidrofor (-0,025) | -1,935 | -1,355 | -3,290 |
| 61 · 3.246.23/8 | [E17](#e17) | Hiçbir Bakanlar Kurulu'nda parti **işi** konuşulmadığını belirten eski bakanlar , "… | **İyelik.** Parti işi konuşulmadı. Yüklem edilgen. | — | parti (-0,044) | -1,433 | -0,624 | -2,057 |
| 62 · 3.248.22/130 | [E05](#e05) | …, Katil Hükümet , Katil AKP , Yaşasın Atatürk **Cumhuriyeti** , Yaşasın asker " sloganları durmaksızın… | **İyelik.** Yaşasın Atatürk Cumhuriyeti ifadesinde özne. | — | Atatürk (-0,094) | -1,816 | -1,398 | -3,214 |
| 63 · 3.248.79/2 | [E05](#e05) | Türkiye **Cumhuriyeti** , laik ve demokratik ilkelere bağlı kalarak ,… | **İyelik.** Türkiye Cumhuriyeti yanıt verecektir. | — | Türkiye (+0,058) | -1,816 | -1,272 | -3,089 |
| 64 · 3.260.12/4 | [E06](#e06) | Merkür'ün bu **dönemi** ne zaman bitiyor ve bu konuya tekrar yer verir… | **İyelik.** Merkür’ün bu dönemi bitiyor. Bu sözcüğü tek başına belirtme kanıtı sayılmaz. | — | Merkür'ün (0,000) | -1,789 | +0,712 | -1,077 |
| 65 · 3.260.24/8 | [E33](#e33) | Şimdi bu durumun değişme **zamanı** gelmiş . | **İyelik.** Değişme zamanı gelmiş. Durumun, değişme fiilimsisinin öznesi olarak da okunur. | — | değişme (-0,003) | -1,684 | +0,332 | -1,351 |
| 66 · 3.260.34/16 | [E33](#e33) | …olan Boğalar için alışkanlıklarını değiştirme **zamanı** gelmiş bulunuyor . | **İyelik.** Alışkanlıklarını değiştirme zamanı. Alışkanlıklarını fiilimsinin nesnesi. | — | değiştirme (+0,012) | -1,684 | +0,004 | -1,680 |
| 67 · 3.270.53/0 | [E16](#e16) | **İçeriği** hiç önemli değil . | **İyelik.** İçeriği önemli değil. İçerik, sıfat yükleminin öznesi. | — | — | -1,687 | +0,306 | -1,381 |
| 68 · 3.270.60/18 | [E03](#e03) | …kazandığınız büyük onur ! size zaten ömür **boyu** yetecektir ! | **Açık değil.** Ömür boyu, süre bildiren kalıplaşmış öbek. | — | — | -1,725 | +0,509 | -1,216 |
| 69 · 3.349.14/20 | [E17](#e17) | Artık " finans ediliyor nasıl olsa " deyip , bu **işi** boş vermekten vazgeçmek gerekiyor . | **Belirtme.** Boş vermek fiil öbeğinin nesnesi bu işi. | boş + vermekten (-0,050) | — | -1,433 | +0,846 | -0,587 |
| 70 · 3.351.7/0 | [E07](#e07) | **Faizi** değişkendir . | **İyelik.** Faizi değişkendir. Faiz, sıfat yükleminin öznesi. | — | — | -1,671 | +0,934 | -0,736 |
| 71 · 3.359.5/22 | [E31](#e31) | …aynı şey demek değil aslında , her bakteri **türü** insanı hasta etmiyor . | **İyelik.** Bakteri türü özne. Hasta edilen insanı. | — | bakteri (-0,080) | -1,741 | -0,543 | -2,284 |
| 72 · 3.359.8/22 | [E31](#e31) | …ekmek mayası da , bira mayası da bir bakteri **türü** . | **İyelik.** Bira mayası bir bakteri türü. | — | bakteri (-0,080) | -1,741 | -1,458 | -3,199 |
| 73 · 3.359.28/116 | [E27](#e27) | …1 fincan sızma zeytinyağı á 1 adet limon **suyu** á 3 yemek kaşığı sirke ( elma sirkesini… | **İyelik.** Malzeme listesinde limon suyu. | — | limon (-0,065) | -0,962 | +0,219 | -0,743 |
| 74 · 3.359.37/0 | [E26](#e26) | **Sosu** hazırlamak için ; zeytinyağı , limon suyu ve… | **Belirtme.** Hazırlanan şey sos. | hazırlamak (+0,243) | — | -1,294 | +1,168 | -0,126 |
| 75 · 3.359.37/14 | [E27](#e27) | Sosu hazırlamak için ; zeytinyağı , limon **suyu** ve sirkeyi bir kaseye koyup çatalla iyice… | **İyelik.** Limon suyu, sirkeyi ile sıralanıyor. Belirtme son öğede açıkça görülüyor. | koyup (0,000) | limon (-0,065) | -0,962 | -0,775 | -1,737 |
| 76 · 3.359.38/10 | [E35](#e35) | Tuz , karabiber ve toz **şekeri** ekleyip tekrar çırpın . | **Açık değil.** Toz şekeri ekleyip. Toz şeker için belirtme doğal, toz şekeri tamlamasının belirtisiz nesne okuması da mümkün. | ekleyip (+0,011) | — | -1,184 | -0,112 | -1,296 |
| 77 · 3.359.39/2 | [E26](#e26) | Hazırladığınız **sosu** salatanın üzerine gezdirip servis yapın . | **Belirtme.** Gezdirilen sos. Salatanın, üzerine sözcüğüne bağlı. | gezdirip (-0,017) | — | -1,294 | -0,171 | -1,465 |

## Aynı kök ve zincirdeki TRAIN çiftleri

Her alıntıda kalın sözcük eğitim hedefidir. Uzun kaynaklarda hedefin çevresi gösterilir. Kaynak belge ve cümle konumu, karakter başlangıcı, fiziksel ID ve etiketin dayanağı kayda eklendi. 70 girdinin tamamında kaynak metnin özeti, hedefin karakter konumu ve A3’e giren sözcük penceresi TRAIN materyaliyle doğrulandı.

<a id="e01"></a>

### E01 · ateşi (kök ateş)

**Belirtme** · **Ateşi** gören Jimmy (James Allen McCune), karavanı samanlığın yanına sürerek…

Fiil gören (+0,493). Yerel -1,655, bağlam +0,971, toplam **-0,684**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 14.

Kaynak `wiki:7a2541d85e47b9668775bb2e26d69b9cbb39b55d5a6d8c7cb5cbf10cefca2bc4` · `tr-wikipedia-004.conllu.xz/13453694` · karakter 0 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Sınıfta, kişinin **ateşi** vardır.

Tamlayan kişinin (-0,804). Yerel -1,655, bağlam -1,143, toplam **-2,798**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 449.

Kaynak `wiki:1a2bb74aad081ea343a61736dc3d1e591790ac17e116115fde0638515dcfd89c` · `tr-wikipedia-003.conllu.xz/12308784` · karakter 17 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e02"></a>

### E02 · beyni (kök beyin)

**Belirtme** · **Beyni** koruyan ve pek çok hayati işlevi gerçekleştirmeye yarayan en önemli…

Fiil koruyan (+0,472). Yerel -1,669, bağlam +1,739, toplam **+0,070**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1.

Kaynak `wiki:6579f4fe0c9c574ffcfb4b34ea7afdc505bee0faadf2ae63861029fd55b4511a` · `tr-wikipedia-001.conllu.xz/358218` · karakter 0 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Omurgalıların **beyni** , sonradan omuriliğe dönüşecek olan arkadaki bir nöral tübün öndeki…

Tamlayan Omurgalıların (-0,702). Yerel -1,669, bağlam -2,033, toplam **-3,702**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 110.

Kaynak `wiki:9e9b917d212ad86e6eeef2e434e2a1748edf8e6607fc2af98346151189c2b73d` · `tr-wikipedia-000.conllu.xz/2258356` · karakter 14 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e03"></a>

### E03 · boyu (kök boy)

**Belirtme** · …bu tarihten sonra fiilen gazetecilik yapmasalar bile ömür **boyu** taşıma hakkı veren karttır.

Fiil —. Yerel -1,725, bağlam -0,056, toplam **-1,781**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1.

Kaynak `wiki:3b6c9b6deffee0153d2142f9fe317d1df2135f1d831f3c53806003ec0c20629d` · `tr-wikipedia-000.conllu.xz/18630682` · karakter 343 · ek ID 223452 · `UD_obj_verb`.

Kaynak etiketi kuşkulu. “Ömür boyu” taşıma süresini bildiriyor. Bu biçim için başka bir TRAIN belirtme hedefi bulunmadı.

**İyelik** · Kuşun **boyu** 16–17 cm, vücudu ince yapılı ve beyaz kuyruk tüylüdür.

Tamlayan Kuşun (-0,552). Yerel -1,725, bağlam -1,882, toplam **-3,607**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1846.

Kaynak `wiki:ed406911f53e7738e5c76374777a4d61c3eca3aec437a7f6af08033d461c9dd9` · `tr-wikipedia-001.conllu.xz/16431597` · karakter 6 · ek ID 224058 · `UD_nominal_dependent`.

<a id="e04"></a>

### E04 · cesareti (kök cesaret)

**Belirtme** · Klibin sonunda onların karşısında duracak **cesareti** gösterir.

Fiil gösterir (+0,208). Yerel -1,671, bağlam +1,145, toplam **-0,526**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 4.

Kaynak `wiki:0254f073868349db2ab76f56f2e3ebd9b1b83afa1ae22cafcb59708146b0f532` · `tr-wikipedia-003.conllu.xz/9648028` · karakter 42 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Bir yere kıpırdamayız.” Bugün onların **cesareti** Meclisimize ışık olsun.

Tamlayan onların (-0,704). Yerel -1,671, bağlam -1,253, toplam **-2,924**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 197.

Kaynak `parla:ParlaMint-TR_2018-04-24-tbmm-T26` · `tbmm-2018-04-24sit01spe0001par0011-000020` · karakter 38 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e05"></a>

### E05 · cumhuriyeti (kök cumhuriyet)

**Belirtme** · …yatarak, nohutla, kuru fasulyeyle, bulgur pilavıyla beslenerek bu **cumhuriyeti** kurdular ve bize hediye ettiler.

Fiil kurdular (+0,040). Yerel -1,816, bağlam +2,319, toplam **+0,502**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 5.

Kaynak `parla:ParlaMint-TR_2016-03-02-tbmm-T26` · `tbmm-2016-03-02sit03spe0253par0016-000010` · karakter 238 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · ROC Çin **Cumhuriyeti** 1932–1976 Şimdi (bayrak sonra eklenecektir) Chinese Taipei

Tamlayan Çin (-0,664). Yerel -1,816, bağlam -1,787, toplam **-3,603**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 4975.

Kaynak `wiki:e379f0da1c37e86cc6f04d42a14c4fb28f0973dd1ab0c6ff99ff2fc624679d34` · `tr-wikipedia-003.conllu.xz/4168257` · karakter 8 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e06"></a>

### E06 · dönemi (kök dönem)

**Belirtme** · Bu **dönemi** izleyen çağlarda bu düşüncelere bir ilave yapılmadı, ilk kez 1803…

Fiil izleyen (+0,409). Yerel -1,789, bağlam +1,252, toplam **-0,537**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 8.

Kaynak `wiki:1bf521836de96e75fac7f9dedda4d92ebe4c01b987781e419ec0e421611a39d0` · `tr-wikipedia-000.conllu.xz/3002626` · karakter 3 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · …ticaret hacminin en çok yükseldiği dönem, maalesef, bu iktidarın **dönemi** .

Tamlayan iktidarın (-0,704). Yerel -1,789, bağlam -1,901, toplam **-3,690**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 4515.

Kaynak `parla:ParlaMint-TR_2014-07-24-tbmm-T24` · `tbmm-2014-07-24sit08spe0209par0258-000070` · karakter 75 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e07"></a>

### E07 · faizi (kök faiz)

**Belirtme** · …gerçekleştirmek, İslam ülkeleriyle olan ilişkileri arttırmak, **faizi** kaldırmak, Türkiye'nin AB'ye girmesinin faydasız olduğu gibi dini…

Fiil kaldırmak (+0,247). Yerel -1,671, bağlam +1,296, toplam **-0,375**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 3.

Kaynak `wiki:009741d62325f91e70523c13a8ef4bfc733c3a5955cfc3fc4869e2ade54850ad` · `tr-wikipedia-000.conllu.xz/6071708` · karakter 166 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Kredinin **faizi** ne?

Tamlayan Kredinin (-0,803). Yerel -1,671, bağlam -0,799, toplam **-2,470**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 249.

Kaynak `parla:ParlaMint-TR_2020-11-04-tbmm-T27` · `tbmm-2020-11-04sit05spe0214par0060-000080` · karakter 9 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e08"></a>

### E08 · hareketi (kök hareket)

**Belirtme** · Bu **hareketi** gören Jukov, General Hube kuvvetlerinin tümüyle güneye çekileceğine…

Fiil gören (+0,493). Yerel -1,701, bağlam +1,464, toplam **-0,237**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 22.

Kaynak `wiki:f04ffb1cbf00366ff29ea6853e2334a5a53429aaf16232783223a8f06ccbf13b` · `tr-wikipedia-002.conllu.xz/17176139` · karakter 3 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Codex Leicester; Leonardo da Vinci'nin hidrolik, suyun **hareketi** , ayrıca jeoloji ve astronomi üzerine bazı çalışmalarının yer aldığı…

Tamlayan suyun (-0,557). Yerel -1,701, bağlam -1,887, toplam **-3,588**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 2095.

Kaynak `wiki:ad66f9371ab69bcfa586ecd3be4bc1e90dffdf6b69152ee1f0a456d3c828ad36` · `tr-wikipedia-000.conllu.xz/13279837` · karakter 55 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e09"></a>

### E09 · hayatı (kök hayat)

**Belirtme** · Biyoloji, **hayatı** inceleyen bilim dalı.

Fiil inceleyen (+0,389). Yerel -1,647, bağlam +1,053, toplam **-0,594**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 43.

Kaynak `wiki:36ff7d09ad4a5ed42a715388648178c9b8e15f30e4dccba589de598546aa59c6` · `tr-wikipedia-000.conllu.xz/16990430` · karakter 10 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Süleyman Paşa Muhakemesi (Babasının **hayatı** , 1912)

Tamlayan Babasının (-0,752). Yerel -1,647, bağlam -2,082, toplam **-3,728**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1482.

Kaynak `wiki:77cee3d9948a1dc0b6d70073546d1c43f80caa4fa644c625f1e06373ec067be9` · `tr-wikipedia-003.conllu.xz/8855275` · karakter 36 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e10"></a>

### E10 · hesabı (kök hesap)

**Belirtme** · Lütfen hesabınızı doğrulayın ve bu **hesabı** kullanmaya devam etmek istediğinizi bize bildirin.

Fiil kullanmaya (+0,155). Yerel -1,697, bağlam +1,445, toplam **-0,252**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1.

Kaynak `wiki:0dd09c6224628f2ee238999fac0704f7e95b0c9a542c9bcbabe5d9ba1a858037` · `tr-wikipedia-004.conllu.xz/19127501` · karakter 35 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Bunun **hesabı** var, gizli saklı değil.

Tamlayan Bunun (-0,626). Yerel -1,697, bağlam -0,792, toplam **-2,490**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 883.

Kaynak `parla:ParlaMint-TR_2019-07-16-tbmm-T27` · `tbmm-2019-07-16sit03spe0290par0501-000060` · karakter 6 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e11"></a>

### E11 · ihtiyacı (kök ihtiyaç)

**Belirtme** · Şimdi, Hükûmet bu **ihtiyacı** görmüyor, görmezlikten geliyor.

Fiil görmüyor (+0,016). Yerel -1,503, bağlam +1,738, toplam **+0,235**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 124.

Kaynak `parla:ParlaMint-TR_2012-10-31-tbmm-T24` · `tbmm-2012-10-31sit02spe0273par0606-000050` · karakter 18 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Köyümüzün **ihtiyacı** olan, mezarlık yanına şadırvan yapımı için çalışmalara başlanmış ve…

Tamlayan Köyümüzün (-0,514). Yerel -1,503, bağlam -0,543, toplam **-2,046**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 852.

Kaynak `wiki:2d4c80ef10c8b51484a1890f3d7994a25b987f08adc0e02cc67d24c53502b3ee` · `tr-wikipedia-004.conllu.xz/8400752` · karakter 10 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e12"></a>

### E12 · iktidarı (kök iktidar)

**Belirtme** · Onlarla birlikte bu **iktidarı** kurdular, yönettiler, her tarafta kadrolaştılar, buna niye bir şey…

Fiil kurdular (+0,040). Yerel -1,509, bağlam +1,967, toplam **+0,458**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 94.

Kaynak `parla:ParlaMint-TR_2021-06-16-tbmm-T27` · `tbmm-2021-06-16sit02spe0160par0216-000030` · karakter 20 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Klasik anarşizmde parlamento sahte bir kurumdur, halkın **iktidarı** değildir, bu yüzden oy vermemek gerekir.

Tamlayan halkın (-0,665). Yerel -1,509, bağlam -0,694, toplam **-2,202**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 64.

Kaynak `wiki:ca12cb3a49886fa2529d44618b3e889eb16dbf80fa6eda70370db3a6cd62899e` · `tr-wikipedia-000.conllu.xz/5812807` · karakter 56 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e13"></a>

### E13 · ilacı (kök ilaç)

**Belirtme** · …Bakanlığının 2011’in Nisan ayında çıkardığı bir tebliğden ötürü bu **ilacı** alamıyor.

Fiil alamıyor (+0,016). Yerel -1,633, bağlam +2,107, toplam **+0,473**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 21.

Kaynak `parla:ParlaMint-TR_2012-06-12-tbmm-T24` · `tbmm-2012-06-12sit10spe0426par0169-000040` · karakter 74 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Yani zaman her şeyin **ilacı** .

Tamlayan şeyin (-0,688). Yerel -1,633, bağlam -1,546, toplam **-3,180**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 60.

Kaynak `wiki:7e05309c05b5cfe650c1e333b3585de1f215419ce12ff3fcffd3b6e7a88ad22b` · `tr-wikipedia-004.conllu.xz/4657934` · karakter 21 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e14"></a>

### E14 · ismi (kök isim)

**Belirtme** · İlk hizmetçilerimden beri kullandığım bütün kadınlara bu **ismi** veriyorum .

Fiil veriyorum (+0,147). Yerel -1,724, bağlam +2,200, toplam **+0,476**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 174.

Kaynak `1.11` · `1.11.346` · karakter 57 · ek ID 223449 · `P176_review`.

**İyelik** · Projenin **ismi** : Etüt Proje İşleri.

Tamlayan Projenin (-0,803). Yerel -1,724, bağlam -2,133, toplam **-3,857**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 7867.

Kaynak `parla:ParlaMint-TR_2015-03-11-tbmm-T24` · `tbmm-2015-03-11sit04spe0260par0123-000060` · karakter 9 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e15"></a>

### E15 · izlenimi (kök izlenim)

**Belirtme** · Bakın, bu **izlenimi** veriyorsunuz.

Fiil veriyorsunuz (+0,517). Yerel -1,626, bağlam +2,058, toplam **+0,431**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 25.

Kaynak `parla:ParlaMint-TR_2012-12-11-tbmm-T24` · `tbmm-2012-12-11sit04spe0306par0020-000020` · karakter 10 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · İzlenim Yönetimi: Başkalarının **izlenimi** ya da algılarını kontrol etme teşebbüsüdür.

Tamlayan Başkalarının (-0,749). Yerel -1,626, bağlam -1,313, toplam **-2,940**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 36.

Kaynak `wiki:21bb36ad06385b1ccc1f48489b71eea397b7e8b0fa39f91b920f51ce00af459e` · `tr-wikipedia-004.conllu.xz/1634938` · karakter 31 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e16"></a>

### E16 · içeriği (kök içerik)

**Belirtme** · not: bu **içeriği** yazan arkadaş biraz daha araştırırsanız karaçulhanın aslında…

Fiil yazan (+0,302). Yerel -1,687, bağlam +1,275, toplam **-0,412**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 6.

Kaynak `wiki:fee6fd0cc1707a180d7981bec65872f618dc323a577e3ac95a24a3b24e8bf52d` · `tr-wikipedia-000.conllu.xz/16669901` · karakter 8 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Konunun **içeriği** , mağduriyet, tolerans, onunla ilgili değil; sadece, bu, iPad’den ses…

Tamlayan Konunun (-0,604). Yerel -1,687, bağlam -1,934, toplam **-3,621**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 940.

Kaynak `parla:ParlaMint-TR_2016-12-09-tbmm-T26` · `tbmm-2016-12-09sit03spe0079par0287-000020` · karakter 8 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e17"></a>

### E17 · işi (kök iş)

**Belirtme** · Bu **işi** yaparken, sahne oyunlarını yaratır; oyunculara, yazarın…

Fiil yaparken (+0,253). Yerel -1,433, bağlam +1,793, toplam **+0,361**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 230.

Kaynak `wiki:1d5789633d7b784c1b299e8ce43ad6eef3b9808ecd731db76be35ba2af0ac758` · `tr-wikipedia-001.conllu.xz/14797400` · karakter 3 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Bir diğer örnek, bu da 10’lu çetenin **işi** , Sabiha Gökçen Havalimanı raylı sistemler bağlantı işi.

Tamlayan çetenin (-0,803). Yerel -1,433, bağlam -2,133, toplam **-3,565**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1976.

Kaynak `parla:ParlaMint-TR_2022-10-25-tbmm-T27` · `tbmm-2022-10-25sit01spe0078par0401-000010` · karakter 37 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e18"></a>

### E18 · kitabı (kök kitap)

**Belirtme** · **Kitabı** aldınız mı?

Fiil aldınız (-0,014). Yerel -1,728, bağlam +0,452, toplam **-1,276**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 32.

Kaynak `parla:ParlaMint-TR_2021-12-11-tbmm-T27` · `tbmm-2021-12-11sit04spe0333par0393-000010` · karakter 0 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · City of Thieves (oyun **kitabı** ), Ian Livingstone'un 1983'da yazdığı oyun kitabı.

Tamlayan oyun (-0,559). Yerel -1,728, bağlam -1,889, toplam **-3,617**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 3398.

Kaynak `wiki:af8e273045d6566527076aa8aee72854d89a2667db52815366e44c7de191b1a1` · `tr-wikipedia-004.conllu.xz/8783318` · karakter 22 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e19"></a>

### E19 · mercimeği (kök mercimek)

**Belirtme** · **Mercimeği** yıkayın, üzerine kaynar su dökün ve ağzını kapatıp 2 saat bekletin.…

Fiil yıkayın (+0,461). Yerel -1,579, bağlam +1,510, toplam **-0,069**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 76.

Kaynak `recipe:d0b35d31656c9e7418c84a354020a4c6092a9c48af9ca8b4a88e24d0fad1b096` · `957/instructions/0` · karakter 0 · ek ID 223449 · `recipe_finite_action_object`.

**İyelik** · Köyün **mercimeği** civar bölgelerde meşhurdur.

Tamlayan Köyün (-0,540). Yerel -1,579, bağlam -1,366, toplam **-2,945**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 3.

Kaynak `wiki:88550642d1244e1a4e2eb88395585a409455657c4710fb0bb9a5a7e2b236e316` · `tr-wikipedia-001.conllu.xz/12837640` · karakter 6 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e20"></a>

### E20 · metni (kök metin)

**Belirtme** · …sadece bir metin almış eline, eline bir metin verilmiş bir yerden, o **metni** okudu.

Fiil okudu (-0,040). Yerel -1,579, bağlam +0,120, toplam **-1,459**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 62.

Kaynak `parla:ParlaMint-TR_2014-12-10-tbmm-T24` · `tbmm-2014-12-10sit02spe0083par0172-000040` · karakter 75 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Oyunun **metni** , TRT kurumunun isteği üzerine Ferit Tüzün tarafından bestelenerek…

Tamlayan Oyunun (-0,604). Yerel -1,579, bağlam -1,934, toplam **-3,513**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 349.

Kaynak `wiki:2d91dec1adadfb907ec12f4ce4fab767dad29c48383a497debd2da484d3f1065` · `tr-wikipedia-000.conllu.xz/6309133` · karakter 7 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e21"></a>

### E21 · notu (kök not)

**Belirtme** · Hayden muhtemelen orijinal taslaktan geriye kalan tek şey olan şu **notu** yazdı:

Fiil yazdı (+0,065). Yerel -1,659, bağlam +0,604, toplam **-1,054**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 10.

Kaynak `wiki:d3cfc84cc1051923de72f41b03addfdcec16ff2bb092c948327ac6ce9ba8ce05` · `tr-wikipedia-002.conllu.xz/6623913` · karakter 66 · ek ID 223452 · `UD_obj_verb`.

**İyelik** · …Eğitim Bakanlığı diyor ki: “4 öğrencinin notu artmış, 99 öğrencinin **notu** düşmüştür.” Millî Eğitim Bakanlığı Türk halkını aptal zannediyor.

Tamlayan öğrencinin (-0,803). Yerel -1,659, bağlam -0,723, toplam **-2,382**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 259.

Kaynak `parla:ParlaMint-TR_2014-02-06-tbmm-T24` · `tbmm-2014-02-06sit02spe0002par0017-000010` · karakter 74 · ek ID 224058 · `UD_nominal_dependent`.

<a id="e22"></a>

### E22 · performansı (kök performans)

**Belirtme** · Juventus'de ilk maçlarda (ilk üç ay) beklenen **performansı** gösteremedi.

Fiil gösteremedi (+0,024). Yerel -1,626, bağlam +0,202, toplam **-1,425**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 38.

Kaynak `wiki:3398cf844964611238c2022572c1bcf4ca285f9368a98e25ce65ed989afacde8` · `tr-wikipedia-000.conllu.xz/7328695` · karakter 46 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Anayasa Mahkemesinin **performansı** vahim, çok yavaş işliyor; çok yavaş işliyor ama verdiği kararlar var.

Tamlayan Anayasa + Mahkemesinin (-0,811). Yerel -1,626, bağlam -0,160, toplam **-1,786**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 574.

Kaynak `parla:ParlaMint-TR_2020-07-28-tbmm-T27` · `tbmm-2020-07-28sit02spe0165par0262-000020` · karakter 21 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e23"></a>

### E23 · programı (kök program)

**Belirtme** · Buna rağmen, asilerin teşkil ettikleri geçici hükumet, bu **programı** reddetti.

Fiil reddetti (+0,193). Yerel -1,721, bağlam +1,733, toplam **+0,012**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 24.

Kaynak `wiki:fcfa897d7c757d1ddc0a7cf5a22fb521687ace389bd9cb25a4d89d90ba6fe548` · `tr-wikipedia-000.conllu.xz/10898522` · karakter 58 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Örgütün **programı** , Siyah Amerikalıların ayrı bir ulus ve Siyahların Allah'ın seçkin…

Tamlayan Örgütün (-0,490). Yerel -1,721, bağlam -1,820, toplam **-3,541**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 2879.

Kaynak `wiki:ff580e257d1fc9009a219f1c51f90daa0614c86f73deedd6dbade7839270331f` · `tr-wikipedia-002.conllu.xz/1879489` · karakter 8 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e24"></a>

### E24 · sistemi (kök sistem)

**Belirtme** · o sırada yedibuçuk yaşında olan çocuk, bu **sistemi** kullanarak centerpoint'in ateşlediği ve milyonlarca kişiyi yok…

Fiil kullanarak (+0,132). Yerel -1,935, bağlam +1,673, toplam **-0,263**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 37.

Kaynak `wiki:13c69391499d49e56b0482be38b3ec05523ee0b69e3571ad6a0a2784638ea799` · `tr-wikipedia-001.conllu.xz/16519228` · karakter 42 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · Şimdi, Meclisi fesih yetkisiyle ilgili de diyorsunuz ki: “Giyotin **sistemi** var, karşılıklı olacak.

Tamlayan Giyotin (-0,705). Yerel -1,935, bağlam -0,872, toplam **-2,808**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 11110.

Kaynak `parla:ParlaMint-TR_2017-01-18-tbmm-T26` · `tbmm-2017-01-18sit05spe0656par0062-000010` · karakter 66 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e25"></a>

### E25 · skoru (kök skor)

**Belirtme** · 2 - 0 geriden gelerek , **skoru** eşitlemek kolay değil .

Fiil eşitlemek (+0,335). Yerel -1,658, bağlam +0,695, toplam **-0,963**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 6.

Kaynak `3.207` · `3.207.37` · karakter 24 · ek ID 223452 · `P176_review`.

**İyelik** · Maçın **skoru** penaltı atışlarıyla belirlendi.

Tamlayan Maçın (-0,660). Yerel -1,658, bağlam -1,215, toplam **-2,872**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 45.

Kaynak `wiki:d6932af3fbbf691dbe60cef51ed6d7ba22f5580ff48fac51965d463bc21fd106` · `tr-wikipedia-001.conllu.xz/4605647` · karakter 6 · ek ID 224058 · `UD_nominal_dependent`.

<a id="e26"></a>

### E26 · sosu (kök sos)

**Belirtme** · İlk sıcağı çıkan keke çöp şişlerle delikler açın. **Sosu** dökün. Çekinceye kadar bekleyin.

Fiil dökün (+0,555). Yerel -1,294, bağlam +1,603, toplam **+0,309**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 385.

Kaynak `recipe:25f84d6760318e3eb78396fcf7bd2cd116852fcc566bd3585cdaafc22a8a9982` · `71717/instructions/6` · karakter 50 · ek ID 223452 · `recipe_finite_action_object`.

**İyelik** · Soya **sosu** , soya fasulyeleri, kavrulmuş tahıl, su ve tuzdan yapılan fermente…

Tamlayan Soya (+0,050). Yerel -1,294, bağlam -1,280, toplam **-2,574**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 48.

Kaynak `wiki:be0b2ff67f92b1bc12fcc4869de6711417ff32be1b2f173562b52ad9e4a8690c` · `tr-wikipedia-002.conllu.xz/1598351` · karakter 5 · ek ID 224058 · `UD_nominal_dependent`.

<a id="e27"></a>

### E27 · suyu (kök su)

**Belirtme** · Beyaz köpüğü bir kaşıkla (çöp ) çıkarın. **Suyu** süzün.

Fiil süzün (+0,224). Yerel -0,962, bağlam +1,273, toplam **+0,311**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1200.

Kaynak `recipe:f81a6256aca3d78ee54b939d37db28407926e2235286cc3e9174137905d05cd7` · `14174/instructions/1` · karakter 41 · ek ID 223463 · `recipe_finite_action_object`.

**İyelik** · Malatya’nın kayısısı para etmedi, elması dalında kaldı; köyün **suyu** yok, suyu yapılmadı.

Tamlayan köyün (-0,540). Yerel -0,962, bağlam -0,667, toplam **-1,629**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1293.

Kaynak `parla:ParlaMint-TR_2014-01-30-tbmm-T24` · `tbmm-2014-01-30sit01spe0008par0068-000040` · karakter 62 · ek ID 224952 · `UD_nominal_dependent`.

<a id="e28"></a>

### E28 · suçu (kök suç)

**Belirtme** · …olmadığı ya da sevgilisi, arkadaşı olduğu kadınlara yönelik de bu **suçu** işliyor.

Fiil işliyor (+0,016). Yerel -1,667, bağlam +2,009, toplam **+0,343**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 7.

Kaynak `parla:ParlaMint-TR_2022-05-10-tbmm-T27` · `tbmm-2022-05-10sit02spe0106par0096-000040` · karakter 368 · ek ID 223452 · `UD_obj_verb`.

**İyelik** · kişinin **suçu** sabitlenene dek masum olduğu ilkesini gözetmek zorundadır.

Tamlayan kişinin (-0,804). Yerel -1,667, bağlam -1,423, toplam **-3,090**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 239.

Kaynak `wiki:d640330ceae00a402589c983bd907357770d8dcd717b2d848652a5c6909371ff` · `tr-wikipedia-002.conllu.xz/13503807` · karakter 8 · ek ID 224058 · `UD_nominal_dependent`.

<a id="e29"></a>

### E29 · tadı (kök tat)

**Belirtme** · …komposto bulundurun ki çocuklarınız artık kaybolmaya yüz tutmuş bu **tadı** tanıyıp sevsin .

Fiil tanıyıp + sevsin (+0,308). Yerel -1,668, bağlam +1,787, toplam **+0,119**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 3.

Kaynak `3.361` · `3.361.10` · karakter 104 · ek ID 223448 · `P176_review`.

**İyelik** · Yani bunun **tadı** kaçacak, onu söylüyorum.

Tamlayan bunun (-0,626). Yerel -1,668, bağlam -0,326, toplam **-1,994**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 217.

Kaynak `parla:ParlaMint-TR_2015-02-23-tbmm-T24` · `tbmm-2015-02-23sit04spe0417par0037-000010` · karakter 11 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e30"></a>

### E30 · talebi (kök talep)

**Belirtme** · …artışıyla birlikte dünya enerji talebi de sürekli artmakta olup, bu **talebi** karşılamak için ülkemizde ve küresel düzeyde enerji yatırımları her…

Fiil karşılamak (+0,277). Yerel -1,649, bağlam +1,595, toplam **-0,054**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 10.

Kaynak `parla:ParlaMint-TR_2013-01-16-tbmm-T24` · `tbmm-2013-01-16sit02spe0044par0138-000010` · karakter 94 · ek ID 223449 · `UD_obj_verb`.

**İyelik** · 7 Nisan 2015 olarak belirlenen maçın tarihi, her iki kulübün **talebi** doğrultusunda 24 Nisan'a ertelendi.

Tamlayan kulübün (-0,513). Yerel -1,649, bağlam -0,561, toplam **-2,210**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 50.

Kaynak `wiki:2619cb948316ef330596183ba170bbd712e2c33401cc5d5b4f8284d0e32ab1f5` · `tr-wikipedia-004.conllu.xz/13354770` · karakter 61 · ek ID 224055 · `UD_nominal_dependent`.

<a id="e31"></a>

### E31 · türü (kök tür)

**Belirtme** · Bu **türü** bilirsiniz, onlara "İnsanlığın anneleri" derim.

Fiil bilirsiniz (-0,028). Yerel -1,741, bağlam +1,513, toplam **-0,229**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 17.

Kaynak `wiki:17a6028197424e47d0fd11cfb295e44f640a3444166b09d212595ca124a51037` · `tr-wikipedia-000.conllu.xz/10510865` · karakter 3 · ek ID 223454 · `UD_obj_verb`.

**İyelik** · Teminatın **türü** , tutarı, iadesi ve irat kaydedilmesine ilişkin usul ve esaslar…

Tamlayan Teminatın (-0,658). Yerel -1,741, bağlam -1,988, toplam **-3,729**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 2759.

Kaynak `parla:ParlaMint-TR_2015-04-04-tbmm-T24` · `tbmm-2015-04-04sit05spe0124par0108-000020` · karakter 10 · ek ID 224060 · `UD_nominal_dependent`.

<a id="e32"></a>

### E32 · yılı (kök yıl)

**Belirtme** · Bu **yılı** tamamladıktan sonra öğrenciler istediği fakülteye girebilir.

Fiil tamamladıktan (+0,374). Yerel -1,812, bağlam +1,409, toplam **-0,402**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 21.

Kaynak `wiki:fa620fab5e97b6cd5555a7a77e40c67c20665c827844fef0147a60389071447f` · `tr-wikipedia-000.conllu.xz/15821373` · karakter 3 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · Değerli milletvekilleri, 2019 yılı Cumhurbaşkanlığımızca “Fuat Sezgin **Yılı** ” olarak ilan edilmişti.

Tamlayan Fuat + Sezgin (-0,696). Yerel -1,812, bağlam -1,818, toplam **-3,630**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 3793.

Kaynak `parla:ParlaMint-TR_2019-12-13-tbmm-T27` · `tbmm-2019-12-13sit03spe0268par0749-000010` · karakter 70 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e33"></a>

### E33 · zamanı (kök zaman)

**Belirtme** · …kanunu çıkaracağız.” Arkadaşlar, eğer niyetliysek niye başka bir **zamanı** bekliyoruz?

Fiil bekliyoruz (+1,014). Yerel -1,684, bağlam +1,478, toplam **-0,206**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 11.

Kaynak `parla:ParlaMint-TR_2021-11-24-tbmm-T27` · `tbmm-2021-11-24sit01spe0066par0300-000220` · karakter 173 · ek ID 223448 · `UD_obj_verb`.

**İyelik** · …eylemi yapan kişi eylemin kim ya da kimler için yapıldığı, eylemin **zamanı** , başladığı yer (sağ, sol, üst, alt v.s.) ve eylemin yönü tek bir…

Tamlayan eylemin (-0,694). Yerel -1,684, bağlam -2,024, toplam **-3,708**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 1038.

Kaynak `wiki:16eb983bd46788b2c5a8fccbccba60c0c0d6695efebd72d3afd2e78b1a14f212` · `tr-wikipedia-000.conllu.xz/12050125` · karakter 94 · ek ID 224054 · `UD_nominal_dependent`.

<a id="e34"></a>

### E34 · çocuğu (kök çocuk)

**Belirtme** · Baba ellerini kullanarak , parmaklarını forsepsi gibi yaparak , **çocuğu** döndüre döndüre dışarı almıştı .

Fiil almıştı (-0,002). Yerel -1,782, bağlam +0,420, toplam **-1,363**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 2.

Kaynak `1.5` · `1.5.75` · karakter 64 · ek ID 223452 · `P176_review`.

**İyelik** · Esnafın **çocuğu** , çiftçinin çocuğu, memurun çocuğu; anası babası boğazda yalı sahibi…

Tamlayan Esnafın (-0,661). Yerel -1,782, bağlam -1,991, toplam **-3,774**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 3126.

Kaynak `parla:ParlaMint-TR_2022-10-06-tbmm-T27` · `tbmm-2022-10-06sit01spe0095par0356-000050` · karakter 8 · ek ID 224058 · `UD_nominal_dependent`.

<a id="e35"></a>

### E35 · şekeri (kök şeker)

**Belirtme** · Tencereye su şekeri alıp çırpın. **Şekeri** eritin.

Fiil eritin (+0,412). Yerel -1,184, bağlam +1,460, toplam **+0,276**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 679.

Kaynak `recipe:ba8fac78b75d27c928bbbc0dcb4b6300b046e9e69cec80ba16ed61032a1c093b` · `75637/instructions/2` · karakter 33 · ek ID 223449 · `recipe_finite_action_object`.

**İyelik** · …baktığımız zaman olumlu olarak görmüş olduğumuz bu ve esasında “elma **şekeri** ” diye de nitelendirdiğimiz o süsleme içerisinde bulunan elektrik…

Tamlayan elma (-0,058). Yerel -1,184, bağlam -1,388, toplam **-2,572**. Aynı biçim, kök ve zincirde bu etiketi taşıyan TRAIN satırı 228.

Kaynak `parla:ParlaMint-TR_2021-11-30-tbmm-T27` · `tbmm-2021-11-30sit04spe0281par0073-000070` · karakter 96 · ek ID 224055 · `UD_nominal_dependent`.

## Yerel kaynaklar

P178 epoch 3 ağırlıkları (yerel kayıt) · DEV kararları (yerel kayıt) · Eğitim girdileri (yerel kayıt) · Tam aday yolları ve fiziksel ek ID’leri (yerel kayıt) · [A3 özellikleri](../p176_poss_acc_refit/model.py)
