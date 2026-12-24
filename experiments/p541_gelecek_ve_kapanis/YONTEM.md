# P541 yöntemi

## Önce kararlar, ardından karşılaştırma

Sabit P21 sözleşmesi altında P501 gözlemleri ve P508 adaylarıyla tüm eski kararlar yeniden hesaplanır. Her cümlenin kimliği, uygun konum dizini ve önceki kayıtları P540 ile birebir eşleşmelidir. P541 karar katmanı yalnız sözcükler, bitişiklik, mevcut adaylar, kişi kısıtları ve iki eski önerinin etiketsiz kanıtını görür. P435 referans yolları ve inceleme grupları yalnız karar izleri kapandıktan sonra puanlamada açılır. Hazırlık adres tablosu hiçbir yeni kararı belirlemez.

Üç yeni seçenek P540’ın önerdiği yön değişimini değerlendiren kurallardır. Her biri P539 ortak yolu ile P540 ortak yolu arasında seçim yapar. K16.2’deki 1.043 tek önerinin tamamı aynı şekilde işlenir. İki eski yol eşitse karar sabit kalır, bağlam kanıtı yine kaydedilir. Bu nedenle 100 niteleme sorusu tanı amaçlıdır. Bu tasarımla P539’a göre kazanılabilecek eşleşmeler P540’ın beş kazanımıyla sınırlıdır. Korunmayı otomatik başarı olarak yorumlamayalım.

- **dar41** dolaylı soruda soru sözü, yalın ad ve ayrı çekimli yardımcı fiilin birlikte desteklediği yargıyı sınar.
- **ek41** ana seçenektir. Ayrıca tamlayan kişisi ve bağımsız yüklemle desteklenen adlaşmayı, nesne ile belirleyicili ada ek olarak bağımsız yüklem gerektiren nitelemeyi sınar.
- **genis41** daha az kanıtla yapılan değişiklikleri karşılaştırır. Tamlayan desteği yokken adlaşma için ilk sağ sözcüğün yüklem olması ve aynı pencerede onu izleyen ayrı bir yüklem bulunması gerekir. Aynı konumdaki iki aday tek kanıt sayılır. Niteleme için yüklem ad başından sonra gelmelidir. Bu seçenek kapanış temelini belirlemez.

Kopuk birim, noktalama, farklı grup ve bağlaç üzerinden kanıt taşınmaz. Solda üç, sağda yedi sözcük içinde adaylar ayrı ayrı incelenir. Olası emir doğrudan yüklem kanıtı sağlamaz. “Günler” türünden çoğul ad ve geniş zaman çakışmaları, zamirler, soru parçacıkları ve ilişki bildiren adlar ayrıca işaretlenir. Bu işaretler örtüşebilir. Yalnız aynı gövde, çatı ve kişiyle uyumlu P21 yolları kullanılabilir. Kök denetimi ile sonuç türü ayrıdır. Ad kökünden türetilen bir yol da sıfat-fiille bitebilir.

## Sayım ve kontrol

| Başlangıç grubu | Adres | İncelenen etki |
|---|---:|---|
| P540 kaybı | 40 | P539 eşleşmesinin korunması |
| P540 kazanımı | 5 | Yeniden desteklenen kazanım |
| P540 farklı yanlış | 1 | Başka bir uyuşmazlığa geçiş |
| Güçlü niteleme | 100 | Kök, ek dizisi, sonuç türü ve bağlam |
| Diğer puanlanabilir K16.2 | 894 | 621 eşleşme ve 273 uyuşmazlık |

1.040 puanlanabilir yol dışında üç kaynak adayı eksiği ve 152 çoklu öneri ayrı tutulur. Odaktaki 119 farklı yazım ve 144 farklı kayıtlı pencere kontrol edilir. Ana ölçüm adres bazındadır. Ek ölçüm her benzersiz pencereye bir birim ağırlık verir ve aynı penceredeki adreslerin eşleşme göstergelerini ortalar. Açıklık için iki tekrarın tüm adresleri saklanır. Kaynak etiketleri değiştirilmez.

`risk_ozeti.tsv` aynı P540 işaretini P539 yolu için dondurur. Tüm seçeneklerin risk grupları bu sabit adreslerle karşılaştırılır. Asgari düzey 4 ertelemesiz, 3 güçlü karşı kanıt, 2 çatışma dahil, 1 zayıf bağ dahil anlamına gelir. Gösterim yalnız 1.040 puanlanabilir seçim ve alt kümeleri içindir. Erteleme eşleşme kazandırmaz. Sabit payda, kalan uyum ve kapsam birlikte raporlanır. A2, A3 ve BPE çalıştırılmaz.

## Genel kapanış

P541 ölçümünden sonra aynı koşuda P521 E ve sonraki öneriler 11.613 adres üzerinde eşleştirilir. 5.038 başlangıç eşleşmesinden korunan ve kaybedilenler, tek uyuşmazlıktan ve çoklu öneriden gelenler ayrı sayılır. P521’in puanlanabilen tek öneri sayısı 7.230, P539’un 7.632’dir. P541’in yeni kararları P539’un 6.981 eşleşmesine göre ölçülür. Öneri ancak ek41 kayıpsız ek eşleşme getirirse, farklı yanlışa geçiş, odak dışı değişiklik veya yeni seçici zararı yoksa ve eski kontrol sayaçları değişmezse ek41 olur. Diğer durumda ek39 korunur.

P416 kartları, P501 işaret erişimi, P503 görülmemiş sözcük grupları, P505–P519 sözlük ve kişi kontrolleri, P520 dal envanteri ve P521 sonrası eşleşmeler farklı kapsamlarla sunulur. 62 dalın tümünün yeni kurallarla yeniden sınandığı anlamına gelmez. P200 ve P201 yalnız dil modeli karşılaştırmasının ayrımını hatırlatır. Yeni eğitim veya model çağrısı yapılmaz. Genel rapor eski eksikleri gizlemeden bu geliştirme turunu kapatır.
