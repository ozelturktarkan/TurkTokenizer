# P263 · “-madan” ve “-meden” için TRAIN ne öğretti?

15 Aralık 2026 · Bağlamlar (yerel kayıt) · [Puan farkları](PUANLAR.md) · [Özet](summary.json) · [Makbuz](receipt.json) · [P262](../p262_converb_review/SONUC.md)

**18 kuşkulu konumun hepsinde P21 iki yolu da kuruyor.** Kaynak ve iç A3, 18 kez fiilden adlaşma ve ayrılmayı seçiyor. Ajan okumasında yapılmayan bir eylem veya koşul daha güçlü. Aynı yazılışla eğitim örneği bulunan 10 biçimde bu tercihin eğitimde açık bir karşılığı var. Kalan 8 biçimde de aynı tercih çıkıyor. Sonucu yalnızca görülen sözcüğün etiketini tekrarlamakla açıklayamayız.

## 1 · Eğitimde iki aday arasında nasıl seçim yapıldı?

A, `VN_MA → CASE_ABL` yolunu, Z ise `CONV_MADAN` yolunu gösterir. Kökü, kök türünü ve bu eklerden önceki olayları aynı tutarak eşledim. Örneğin “gösterilmeden” için iki yolda da edilgenlik var.

| Aynı yazılıştaki TRAIN örnekleri | Eğitim hedefi A | Eğitim hedefi Z | Yapılmayan eylem veya koşul | Zaman | Kalıp veya belirsiz |
|---|---:|---:|---:|---:|---:|
| almadan | 14 | 0 | 11 | 3 | 0 |
| etmeden | 13 | 0 | 9 | 3 | 1 |
| yapmadan | 9 | 0 | 6 | 2 | 1 |
| açmadan | 3 | 0 | 2 | 1 | 0 |
| gitmeden | 3 | 0 | 1 | 2 | 0 |
| atmadan, gecikmeden, gösterilmeden | 3 | 0 | 3 | 0 | 0 |
| uğramadan | 1 | 0 | 0 | 1 | 0 |
| yaşamadan | 1 | 0 | 0 | 0 | 1 |
| **Toplam** | **47** | **0** | **32** | **12** | **3** |

İlk iki sayı sütunu eğitim kaydından geliyor. Son üçü gerekçeli ajan okuması (yerel kayıt). Bu 47 konumda açık bir ad ve ayrılma örneği saptamadım. 32 konumu **inceleme önceliği** olarak ayırdım. Otomatik etiket değişikliği yapılmadı. Zaman grubunun sekizinde hemen ardından “önce” geliyor. Diğer dördünde zaman ilişkisi bağlamdan çıkarıldı.

- “Herhangi bir uyarı **yapmadan** … kapatırsanız” ve “gürültü patırtı **yapmadan** masayı … yaklaştırdı” yapılmayan bir eylemi anlatıyor. Aynı yazılışın “değişiklik **yapmadan önce**” kullanımında sıra öne çıkıyor.
- “Daha fazla **gecikmeden** vermesi” ile “fazla **gecikmeden** … yararlanmaya bakın” birbirine çok yakın. Her iki kaynak etiketi de A.
- “Zaman aşımına **uğramadan**” ve “hakarete **uğramadan** beraat” aynı anlam ilişkisini kurmuyor. “Yaşamadan” için tek TRAIN karşılığı da “yaşamadan yapamamak” kalıbında. Bu iki yazılış için benzer bağlam desteği zayıf.

Örnekler 24 belgede 46 ayrı kaynak cümlesinden geliyor. 14 konum tek bir belgede. Aynı haber başlığı bir cümlede iki kez geçiyor. Türkçe küçük harfle eşlenen 47 geçişin 46’sı birebir aynı yazılışta. Birinde “Gitmeden” cümle başında.

## 2 · Görülmemiş sekiz biçimde ne oldu?

| Eğitimde bulunmayan yazılışlar | Kökün eğitimdeki durumu |
|---|---|
| uğraşmadan, savrulmadan, inanmadan, kanmadan, temizlemeden, soymadan, yıkamadan | Yedisinin de fiil kökü başka yollarda doğal seçim hedefi olmuş. |
| duraksamadan | “duraksa” + VERB, P259’un saydığı doğal ve yazılmış eğitim hedeflerinde de yok. |

“Duraksamadan masaya çıktı” için A1 hem **duraksa + ma + dan** hem **duraksa + madan** yolunu üretmiş. P21’in sözlüğünde bulunup etiketli eğitim hedeflerinde görülmeyen bir kökü çözümleyebildiğine örnek. Sözlük dışında yeni kök keşfi bu incelemenin kapsamı dışında.

P259’un görülme ölçütü doğal eğitim cümlelerindeki ham sözcüğü, metin birimini, yazılmış örnekleri ve etiketli biçimleri birlikte denetliyor. Sekiz yazılışın hiçbiri bu dört alanda geçmiyor. Bu konumlar önceden incelenmiş iç geliştirme verisine ait.

## 3 · Sözcük ve bağlam puanları

[Arşivdeki aynı kök farkları](PUANLAR.md) iki adayın karşılaştırılmasını sağlıyor. Yerel bölüm sözcüğü, kökü, ekleri, büyük harf bilgisini ve ortak yol özelliklerini birlikte içeriyor. Tek bir özelliğin etkisini buradan ayıramayız.

| Odak grubu | Yerel bölüm A yönünde | Bağlam A yönünde | Bağlam Z yönünde | Son seçim A |
|---|---:|---:|---:|---:|
| Yazılışı görülmüş | 10 | 6 | 4 | 10 |
| Yazılışı görülmemiş | 8 | 8 | 0 | 8 |

“Uğramadan”, “etmeden”, “gitmeden” ve “gösterilmeden” için bağlam Z’yi destekliyor. “Etmeden”de fark yalnızca 0,004 puan. Dördünde de yerel bölüm ağır basıyor. Diğer 14 konumda iki bölüm de A yönünde. **Bu 14 örnekte bağlamın ağırlığını artırmak tek başına tercihi çeviremez.**

“Haber vermeden” çifti, eğitim etiketlerinin tek başına kararı belirlemediğini gösteriyor. TRAIN’de “vermeden” 12 kez Z. Bunların arasında “hiç haber vermeden gelin” de var.

| İç arşiv | Yerel A − Z | Bağlam A − Z | Toplam A − Z | Seçim |
|---|---:|---:|---:|---|
| Niçin bana haber vermeden geldin? | −4,107 | +4,261 | +0,154 | A |
| müşterilerine haber vermeden … | −4,107 | +1,150 | −2,957 | Z |

Hedef sözcük, iki aday ve kaynak etiketi aynı. İlkinde bağlam yerel tercihi tersine çeviriyor. İkincisinde Z önde kalıyor. Bu örnekler hangi eğitim satırının ne kadar etkili olduğunu kanıtlamıyor.

## 4 · Tek yönlü bir kuralın kaçıracağı ayrımlar

P262’deki 49 konumun 38 ayrı küçük harfli yazılışı var. Bunların 19’unda TRAIN’de aynı yazılışla A ve Z arasında seçim yapılmış. Bu kesitte **14 yazılışın tüm hedefleri A, beşinin tüm hedefleri Z**. Toplam 124 konumun 69’u A ve 55’i Z. Yukarıdaki 47 bu toplamın içinde. Altı yazılış yalnız birer kez geçiyor. Bulguyu tüm TRAIN’e genelleyemeyiz.

- Hemen ardından “önce” gelen 21 konumda 15 A ve 6 Z var. “Değişiklik yapmadan önce” A, “yetkileri vermeden önce” Z. Zaman ilişkisini ayrı kaydetmek gerekiyor.
- “Ekonomik büyümeden feragat”, “sözleşmeden kalan” ve “terk edilmeden kaçınmak” ad veya olaydan ayrılma okumasını destekliyor. TRAIN’de “fazla fark edilmeden yaşayayım” aynı edilgen biçimin başka bir işlevde kullanılabildiğini gösteriyor.
- “Sinemadan”, “semadan” (iki geçiş), “firmadan” ve “mahkemeden” doğrudan ad çekimi. “Yarışmadan” ve “yatırmadan” için tam kaynak yolunun eksikliği P262’deki gibi ayrı tutuldu.

### Sıklık tablosundaki yanıltıcı iki eşleşme

“Almaksızın” ve “edilmeksizin” kaynakta `WithoutHavingDoneSo` olarak kayıtlı. Sıklık tablosundaki anahtar `CONV_MADAN`. Aday arşivindeki karşılığı (yerel kayıt) ise `CONV_MAKSIZIN`. İki konumun da doğal seçim eğitiminde satırı yok. Dolayısıyla “almadan” için görünen bir Z sıklığı, modele o yazılışta Z seçmeyi öğreten bir örnek sayılamaz. İki farklı ekin kaynakla nasıl eşleneceği ayrı bir temsil konusu.

## İzlenebilirlik ve sınırlar

- P262’nin [18 konumluk listesi](../p262_converb_review/receipt.json) aynen korundu. Bu 18 konum 17 cümle ve 11 belgeden geliyor. 18 iç ve 47 TRAIN konumunda P15 kaynağı `ORIGINAL`, ilk ve son kaynak etiketi aynı. Kaynağın aday listesinde Z de var. Tercih P15 onarımından önceki kayıtta mevcut.
- P21 hazırlığı (yerel kayıt) sıklıkları seçim eğitimine alınma koşulundan önce sayıyor. İç A3 eğitimi (yerel kayıt) doğal örneklerden `inner_group=0` olan 189.155 konumu kullanıyor. 18 konumun tamamı grup 1. P17’nin 576 yazılmış hedefi içinde bu A/Z çifti yok.
- Arşiv kesiti (yerel kayıt) P259 görülme bilgilerini, P15 bağlamlarını, P21 aday anahtarlarını ve eğitim dizinlerini içerir. Her eşleşmede `starts` aralığı, aday sayısı ve `good` dizisindeki tek olumlu anahtar denetlendi. İç ve eğitim konumları arasında ortak belge veya bağlam imzası bulunmadı. Okuma dosyası (yerel kayıt) 18 karşılaştırmayı, 47 doğrudan ve 8 farklı biçimdeki TRAIN yorumunu ayrı tutuyor.
- İnceleme yalnız iç geliştirme arşivine dayanıyor. Yeni deney, çıkarım, eğitim, eşik seçimi veya bağımsız doğruluk ölçümü yapılmadı. P21, A1, A2, A3, kaynak etiketleri ve kapalı TEST korundu.

## P264 önerisi

Aynı yazılışın farklı görevlerini gösteren küçük bir TRAIN karşılaştırma seti hazırlayalım. İlk ayrım “hiç konuşmadan çıktı” ile “uzun bir konuşmadan sonra çıktı” türündeki karşıtlık olsun. “Konuşmadan önce” gibi zaman örneklerini ayrı tutalım. Doğal tanıklarla sonradan yazılan örnekleri ayıralım. Önce aday ve etiket gerekçelerini kaydedelim. P262’nin iç cümlelerini eğitim malzemesine taşımayalım.
