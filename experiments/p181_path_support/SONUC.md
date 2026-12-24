# P181 · P180’in 160 kabulü

23.478 DEV sözcüğünde birleşik pilot, P180’in P21’e göre elde ettiği 224 net doğru kabulü 226’ya çıkardı. Referansla uyuşmayan kabul sayısı 160’tan 155’e indi. Eski kuyrukta altı karar BPE’ye döndü, 154 uyuşmaz kabul sürdü ve başka bir sözcükte bir uyuşmaz kabul açıldı. Eski 160 kayıttaki hiçbir referans yolu yeniden seçilip doğru kabul edilmedi.

| Aynı DEV | Referansla eşleşen kabul | Uyuşmaz kabul | Belirsiz kabul | BPE |
|---|---:|---:|---:|---:|
| Kararlı P21 | 19.293 | 174 | 3 | 3.898 |
| P180 | 19.517 | 160 | 3 | 3.688 |
| Belge desteğini genel kapıya ekleyen pilot | 19.564 | 169 | 3 | 3.632 |
| Belgelerde aynı yolu arayan pilot | 19.544 | 165 | 3 | 3.656 |
| İşaret sözcüğü için işlev seçicisi | 19.526 | 161 | 3 | 3.678 |
| Birleşik pilot | **19.519** | **155** | **3** | **3.691** |

Her ölçümde ayrıca 110 bölünmüş kaynak sözcüğü var. Bunların ikisinde en az bir alt parça morfolojiyle kodlanıyor.

## P180’in eklediği 24 uyuşmaz kabul

P180 yalnız A2’yi değiştirdi. A3’ün seçtiği tam yol, P21 ile aynı. A1 aramasını ve tüm aday puanlarını 160 kayıtta yeniden üreterek bunu doğruladık.

**Referans yolu bulunan 12 kayıt.** Onunda referans ikinci sırada. “Kemerini”de üçüncü, “sandıkları”nda beşinci. On iki sözcüğün onunda seçili yolun yerel puanı daha yüksek. “Kaybettiği pazarı”nda bağlam sıfat-fiili destekliyor, ama yerel bileşen isim yolunu toplamda 0,16 puan öne geçiriyor. A2’de kök ve tür terimi seçilen yola +0,507 logit ekliyor. “Yerindedir”de yerel bileşen referanstaki yerinde sıfatını 0,08 puan öne koyarken bağlam yer + iyelik yoluna 0,98 puan kazandırıyor. “Vardıklarını”nda hem yerel bileşen hem bağlam ek bir ad çoğulu içeren yolu destekliyor. Bu üçüncü yorum, sayı ve kişi temsilinin ayrıca doğrulanmasını gerektiriyor.

**Referans yolu bulunmayan 12 kayıt.** Beş “pet”, bir “alakart” ve bir “gözdağı” tek adaylı. Yedi kayıtta yüzey-yol ve kök-tür katkıları sıfır. Ek zinciri terimi −0,046, aynı zincir ile tek adayın ortak terimi +0,383 logit. A2 puanı 0,8580’den 0,8944’e çıkıyor ve 0,88184 eşiğini geçiyor. Başlıklardaki iki “OLAN”da yüzey-yol +0,585 ve kök-tür +0,633 ekliyor. İki cümlede de özel ad referansı şüpheli. “İçeri”de en büyük destek kök ve türden +0,424, “geçirmelidirler”de +0,879, “üzerlerinde”de +0,767. A2 genel yol güvenini öğreniyor, aramada bulunmayan bir ek zincirini doğrulayamıyor.

[24 kaydın puanları](PUANLAR-24.md) · 160 kayıtta tüm kanonik adaylar, yerel ve bağlamsal puanlar, dört A2 katkısı (yerel kayıt)

## Dilsel okuma

| Ajanın cümle içi değerlendirmesi | Referans yolu A1’de | Referans yolu A1’de yok | Toplam |
|---|---:|---:|---:|
| Referans yolu daha güçlü | 38 | 6 | 44 |
| P180’in seçtiği yol daha güçlü | 41 | 11 | 52 |
| İki okuma, yetersiz bağlam veya temsil sorunu | 38 | 26 | 64 |
| Toplam | 117 | 43 | 160 |

İlk 24’ün dağılımı 3 referans lehine, 7 seçili yol lehine, 14 belirsiz. “Kırmızı lahananın”da renk sıfatı, “kendi alanınızda”da alan ismi, “kemerini”de üçüncü kişinin kemeri dilsel olarak güçlü. “Pet şişe”de malzeme adının türü ile “gözdağı”nda kalıplaşmış iyeliğin kökün içinde sayılması temsil kararı gerektiriyor. 52 seçili yol, kaynakta bağımsız inceleme için öneri olarak işaretlendi. İnsan doğrulaması yapılmadı ve resmi değerlendirme özgün etiketleri kullandı.

[160 sözcüğün gerekçeli incelemesi](INCELEME-160.md) · Cümle, kimlik, iki tam yol, önerilen referans ve pilot kararları (yerel kayıt)

## Toplu düzeltme nasıl çalışıyor?

TRAIN’de aynı tam yolun farklı belgelerde görülmesini sayan model 271 belgeden 294.194 özgün ve hizalı sözcük kullandı. Bir belgenin bir sözcüğü sık tekrarlaması o sözcük için birden çok belge oyu oluşturmuyor. İşlev seçicisi ise çıplak belirleyici–zamir ve -DIK ortaç türü için ayrı ayrı eğitildi. TRAIN’de “bu/o/şu” için 266 belgede 5.046, ortaç için 263 belgede 3.067 örnek bulundu. Tam cümle imzaları CALIB ve DEV’e karşı elendi. Modelin kullandığı komşu türleri TRAIN sözcüklerinden tahmin ediliyor.

A2 her bileşenin A3 kimliğiyle eşleştirildi. CALIB’in 24 belgesinde öğrenme, ayrı 17 belgesinde eşik seçimi yapıldı. İşaret sözcüğü dalı CALIB’de 174 doğru ve 6 uyuşmaz kabulden 177 doğru ve 4 uyuşmaz kabule geçti. -DIK dalı aynı koşulları karşılamadığı için etkinleşmedi.

Birleşik karar, P180 kabul etmişse aynı fiziksel yolu ikinci modelin de kabul etmesini istiyor. P180’in reddettiği önerilerde yalnız etkin işlev dalı yeni kabul açabiliyor. A2, A3’ün seçtiği yolu başka bir yolla değiştiremiyor. Birleşim önceki pilotların DEV sonuçları görüldükten sonra oluşturuldu. 17 CALIB belgesinde P180’in 9.880 doğru ve 79 uyuşmaz kabulüne karşılık 9.876 doğru ve 76 uyuşmaz kabul verdi. Her iki koşulda iki belirsiz kabul vardı. Kapsamın iki veri bölümünde ters yönde değişmesi ve DEV’in tasarımda kullanılması nedeniyle sonuç pilot düzeyinde tutuldu.

**DEV’de eşlenmiş sonuç.** Dokuz doğru kabul açıldı, yedi doğru kabul BPE’ye döndü. P180’in daha önce eklediği 377 doğru kabulden 376’sı korundu. Yeni dokuz doğru kabulün içinde “Kim o?” ve “Havuç bu.” var. Altı eski uyuşmaz kayıt “Bildiğiniz”, “ofisleri”, iki “karşı”, “DEĞİL” ve “ilk” için BPE’ye döndü. Bunlardan yalnız “ilk” için inceleme referansı daha güçlü buldu. Yeni uyuşmazlık “ve o, gamların defterinde … kalsın” cümlesinde zamir kabulü. Kaynak belirleyici yazıyor, özne okuması zamiri destekliyor. Resmi 155 sayısına bu kayıt dahil. Değişen 23 kabul/ret kararının hepsinde seçili kanonik yol aynı kaldı. İyileşme bu DEV’de A2’den geldi.

**A3 için kalan ortak sorun.** Referans lehine bulunan 38 erişilebilir yolun 11’inde seçici, fiilin belirtili nesnesi için iyelik seçiyor. Bunlar “kiliseleri görmek”, “iki takımı … koyar”, “düğümü çözecek”, “bu sonuçları … desteklemiş”, “kuralları koyarken”, iki “istikrarı” kullanımı, “kararı … açıklayacağım”, “harcı sürdükten”, “faizleri düşürmek” ve “balıkları yıkayıp” örnekleri. Karşı yönde “Galata’nın çocukları”nda açık tamlayan varken belirtme seçiliyor. “Süt ürünleri imal etmek”te ise fiilin nesnesi tamlamanın tamamı ve seçilen iyelik yolu korunmalı. Bu üç grubu ayırmak için gereken sinyal, fiilin nesnesiyle hedef sözcüğün kendi tamlayanı arasındaki bağdır.

Birleşik sayım (yerel kayıt) · 23 değişen karar (yerel kayıt) · Geriye kalan 155 uyuşmaz kabul (yerel kayıt) · Canlı denetim (yerel kayıt)
