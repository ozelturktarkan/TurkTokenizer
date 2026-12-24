# P32 — Mimari doygunluk araştırması

**Mevcut kanıtlarla mimari doygunluk ilan edilemez.** Aynı iki roles sinyaliyle yapılan küçük değişiklikler yerel bir plato gösteriyor; bu, bütün mimarinin veya A2'nin bütün öğrenme biçimlerinin sınırı değil. Kullanıcının yeni sıralaması uygulandı: paketleme ve bağımsız küme hazırlığı bu çalışmada ilerletilmedi.

## Donmuş katmanların koyduğu sınır

Mevcut ve tekrar kullanılmış 23.478 sözcüklük DEV'de P21, 21.071 sözcüğün doğru analizini seçiyor. Bunların 16'sı ham sınır veya zorunlu güvenlik koşullarından geçemiyor. A1/A3 ve bu korumalar sabitken, etiketleri bilen kusursuz bir A2 en fazla **21.055 doğru tam sözcük**, yani **%89,6797** kabul edebilir. Bu tavan ilgili nüfus ve mevcut yarı otomatik referans için geçerlidir; Türkçe genelinde bir mimari üst sınırı değildir.

P21'in fiilî doğru kabulü 19.293. Dolayısıyla **1.762 doğru seçilmiş ve kabul koşullarına uygun sözcük** hâlâ reddediliyor. Bu farkın tamamının mevcut gözlenebilir özelliklerden öğrenilebilir olduğu iddia edilmez. A2 kabul koşullarına uygun riskli seçimlerin 772'sinde doğru aday A1'de yok, 563'ünde aday var fakat A3 yanlış seçiyor; 38'inin referansı belirsiz. A2 bu sözcüklerin analizini düzeltemez; yalnız kabul/ret kararını değiştirebilir.

P21, P28 ve P30'un ortak davranışı da bir kör nokta gösteriyor: **1.646 uygun doğru analiz üçünün tamamında reddediliyor; 162 riskli analiz üçünün tamamında kabul ediliyor.** Bunlar tek tek kelime istisnası üretmek için kullanılmadı.

## Mevcut roles temsilinin sınırı

P28'in komşu ilişki mesajından çıkardığı destek ve çatışma sinyalleri, kabul koşullarına uygun tam sözcüklerin 8.469'unda sıfır. Bunların içinde P28'in reddettiği **667 doğru analiz** ve kabul ettiği **30 riskli analiz** var. Tek adaylı 6.782 sözcükte, seçilen adayın alternatiflere göre farkını ölçen bu sinyal tasarım gereği sıfır.

Sıfır roles kanıtı olan birimde roles katsayılarını değiştirmek yeni bir ayrım üretmez; genel eşik değişikliği yine rotayı değiştirebilir. Tek aday olması da doğruluk garantisi değildir: doğru analiz aday kümesinde bulunmayabilir. Dolayısıyla yalnız roles yumuşatma veya katsayı ayarını tekrarlamak bütün kalan hataları çözecek bir yol değildir.

## Daha fazla eğitim verisine hâlâ tepki var mı?

Yeni model eğitmeden, P29'da zaten bulunan altı 12-belgelik temel A2 ve P25'te bulunan dört 18-belgelik temel A2 karşılaştırıldı. Her dış gruptaki aynı altı belge üzerinde, onu hiç görmemiş üç 12-belgelik modelin **kayıpları ortalandı** ve 18-belgelik modelin kaybıyla karşılaştırıldı. Tahminler birleştirilip yeni ensemble oluşturulmadı. Belge ve eş bağlam dışlamaları yeniden denetlendi. On iki belgelik kapıların yalnız tanı amaçlı eşikleri, diğer 17 CALIB belgesinde aynı P21 kuralıyla hesaplandı; dış değerlendirme etiketleri bu eşiklere girmedi.

24 belge, 15.604 uygun ve çözülmüş birimde:

| Temel A2 eğitim büyüklüğü | Brier hatası |
|---|---:|
| 12 belge, üç alt kümenin ortalama kaybı | 0,032197960 |
| 18 belge | 0,032011880 |

18−12 farkı **−0,000186080**. Sabit modellerle 2.000 tekrar/tohum 3201 belge bootstrap betimsel %95 aralığı **[−0,000229516; −0,000151439]**. Daha düşük daha iyi. Ayrıntılar ve tüm dış gruplar `results_architecture_p32/existing_data_size_diagnostic.json` içinde.

Bu, mevcut temel A2'nin bu eğitim aralığında veri artışına hâlâ tepki verdiğini gösterir. İki eğitim büyüklüğü tüm öğrenme eğrisini veya daha büyük veriyle elde edilecek kazancı belirlemez. CALIB tarihsel olarak kullanılmıştır; dış etiketlerin bu modellerden çıkarılması onu yeni bağımsız test yapmaz. Öğrenme eğrisi yorumunda veri büyüklüğü ile modelin davranışını ayırmak gerekir; bu yaklaşım [Hoiem ve diğerlerinin öğrenme eğrisi çalışmasıyla](https://proceedings.mlr.press/v139/hoiem21a.html) uyumludur. Bu makalenin sayısal sonuçları TürkTokenizer'a aktarılmadı.

## Gerçekte neleri denedik?

- P25: genel A2 kalibrasyonu. Olasılık hatası azaldı, doğru kabul kapsamı geriledi.
- P26: gözlenen komşu harf sonlarıyla A3 özellikleri. Seçim kazanımı 82, kaybı 138; genel kalite koşulları geçmedi.
- P27: komşu POS ve roles zinciri. İki kol da birlikte tanımlanan kalite koşullarını geçmedi.
- P28: donmuş A3 üstünde iki doğrusal roles katkısı. DEV'de +30 doğru kabul/−5 uyuşmazlık; yazılmış ve görülmemiş gruplarda sonuçlar karışıktı.
- P29: aynı iki sinyalin iç içe belge doğrulaması. +49 doğru kabul/+1 risk; yanlış kabulün artmaması koşulu geçmedi.
- P30: aynı sinyallerde TRAIN belge kararlılığı. P29'a göre +4 doğru kabul/+2 risk; belirgin ve tutarlı bir ilerleme yok.

Bu deneyler farklı bazı yaklaşımları sınadı, ancak tüm işlevsel kanıt temsillerini veya farklı kabul/ret öğrenme hedeflerini tüketmedi. Özellikle noktasal lojistik kaybın azalması ile yanlış kabulü azaltarak kapsam kazanmak aynı ölçüt değildir. [Seçici sınıflandırma çalışması](https://papers.nips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html), kabul kapsamı ve riskin birlikte değerlendirilmesi için dayanak sağlar; buradaki modele o makalenin risk garantileri atfedilmez.

## Sıradaki tek işlev deneyi

P33 için seçilen soru: **A2'yi noktasal olasılık kaybı yerine doğru analizleri yanlış analizlerin üstünde sıralayan bir çiftli kayıpla öğrenmek, aynı kanıttan daha güvenli kabul/ret üretebilir mi?** Çiftli lojistik sıralama fikri [Burges ve diğerlerinin çalışmasına](https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/) dayanır; burada sinir ağı veya tam RankNet uygulaması kurulmayacak.

Tek değişiklik öğrenme hedefi olacak. P21 A1/A3, fiziksel yollar, ID/BPE/sınırlar, temel A2 logiti ve P28'in iki roles sinyali sabit. P30 filtresi bu deneye eklenmeyecek. Eğitim yalnız aynı belge dışı logitlerde; test önce aynı iç içe belge doğrulamasında yapılacak. Sıralama ölçütünün iyileşmesi tek başına yeterli sayılmayacak: doğru kabul artmalı ve riskli kabul artmamalı. Bu koşullar sağlanmazsa tam model/DEV denemesine geçilmeyecek ve başka parametre taraması yapılmayacak.

Bu deney sıfır roles kanıtı bulunan örnekler için yeni bilgi üretmez; dolayısıyla her kör noktayı çözme iddiası taşımaz. Sonucu ne olursa olsun bütün mimarinin doygunluğunu matematiksel olarak kanıtlamaz. İkinci bir varyasyon ancak ilk sonucun neyi dışladığı açıklandıktan sonra değerlendirilecek.

P32'de eğitim, yeni veri toplama, paket üretme veya kararlı sürüm değişikliği yapılmadı. P21/P24/P25/P26/P27/P28/P29/P30/P31 makbuzları ve P21 kilidi kontrol edildi. TEST açılmadı.
