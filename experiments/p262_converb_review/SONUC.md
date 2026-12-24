# P262 · İki zarf-fiil sorunu

15 Aralık 2026 · Bağlamlar (yerel kayıt) · [Kural ve geçiş incelemesi](DESEN.md) · Ajan taslağı (yerel kayıt) · [Makbuz](receipt.json)

**“Bankaya yatırmadan” için aranan zarf-fiil P21’in adaylarında var. “Soğan sararıncaya kadar” için aranan fiil yolu A1’de kurulamıyor.** İlkinde kaynak etiketi ve bağlamsal tercih, ikincisinde eklerin bağlanma kuralı incelenmeli.

## 1. Yarışmadan ve yatırmadan

| Bağlam | Kaynak yolu | İç A3 önerisi | Bağlama ilişkin ajan yorumu |
|---|---|---|---|
| yarışmadan birinci çıkmak | yarışma + dan | yarış + ma + dan | “Hangi etkinlikten?” sorusu anlamlı. Etkinlik adı ve ayrılma okuması güçlü. |
| bankaya yatırmadan yastık altına sokmak | yat + ettirgenlik + ma + dan | yatır + ma + dan | “Bankaya yatırmaksızın” aynı ilişkiyi koruyor. Olumsuz zarf-fiil daha güçlü. |

İki yüzeyde de P21’in **iki kanonik adayı** var. Birinde fiilden adlaşma ve ayrılma ayrı olaylar, diğerinde tek zarf-fiil olayı var. Fiziksel izlerde (yerel kayıt) yarış ve yatır tabanından sonra ilk yol flE0003 ve hlE0025, ikinci yol flE0086 kayıtlarını kullanıyor. Her ikisinde de aynı ham metin geri elde ediliyor.

İki örnek de P260’ta eksik tam yol olarak kalıyor. İlkinde kaynak yarışma adından, ikinci örnekte yat fiili ve ettirgenlikten başlıyor. Bu yüzden ikisini A3’ün kaynak adayı mevcutken yaptığı seçim hatalarına eklemedim. Özellikle ikinci örnekte yalnız kök sınırını değiştirsek bile cümlenin işleviyle ilgili soru açık kalır.

## 2. İç arşivdeki karşılaştırmalar

P259 iç arşivindeki doğrudan sözcükle hizalanmış, değerlendirmeye uygun konumlarda Türkçe küçük harfe göre sonu madan veya meden olan 49 geçiş var. Bunlar 39 ham yazılışı ve 23 belgeyi kapsıyor. Eğitimde görülmüş ve görülmemiş biçimler birlikte. Beş geçişte “sinema + dan”, “sema + dan” (iki kez), “firma + dan” ve “mahkeme + den” var. Bunlarda son harfler yanıltıcı.

Diğer **44 konumda aynı kök, tür ve önceki eklerden sonra iki yol da mevcut**. İç A3 bunların 39’unda adlaşma + ayrılma, 5’inde zarf-fiil seçmiş.

| Arşivdeki tam yol karşılaştırması | Konum |
|---|---:|
| İki okuma da var, kaynakla tam uyum | 38 |
| Kaynak zarf-fiili var, seçici adlaşma + ayrılma öneriyor | 4 |
| İki okuma da var, kaynakla kök sınırı farklı | 2 |
| Yalnız ad çekimi var, tek aday kaynakla uyumlu | 5 |
| Toplam | 49 |

Dört farklı seçim “vermeden”, aynı haberdeki iki “öldürmeden” ve “girmeden” örnekleri. İki ayrı belgede geçen “haber vermeden” için kaynak aynı zarf-fiili seçmiş. İç A3 birinde adlaşmayı, diğerinde zarf-fiili seçmiş. Yalnız son harflere veya iki sözcüğe sabit bir etiket atamak bu karşılaştırmayı açıklamaz.

### Ajan taslağı ile kaynak uyumunu ayırmak

| İlk bağlam okuması | Konum | İç A3 önerileri |
|---|---:|---|
| Eylem gerçekleşmiyor veya koşul bildiriyor | 26 | 5 zarf-fiil, 21 adlaşma + ayrılma |
| Zaman sınırı | 13 | 13 adlaşma + ayrılma |
| Etkinlik veya kavram adı ve ayrılma | 4 | 4 adlaşma + ayrılma |
| Doğrudan ad çekimi | 5 | 5 ad çekimi |
| Kalıp, yorum açık | 1 | “Düşünmeden edemiyor” için adlaşma + ayrılma |

İlk gruptaki 21 adlaşma önerisinin **18’inde kaynak da aynı tam yolu veriyor**. Kalan üç geçişin ikisinde kaynak zarf-fiili seçmiş. “Yatırmadan”da ise kaynakla kök ayrımı var. 49 bağlamın notları (yerel kayıt) ajan yorumudur. Bu 18 geçiş doğrulanmış etiket hatası sayılmadı.

“Diğerlerini ise soymadan … doğrayın” ve “Süzüp yıkamadan bir kenara koyun” örneklerinde yapılmayan işlem açık. Buna karşılık “ekonomik büyümeden … feragat etmek” ve “sözleşmeden kalan” için ayrılma güçlü. “Başlamadan bir hafta önce” türündeki zaman ilişkileri ayrı tutuldu. Benzer yapılarda kaynak bazen zarf-fiil, bazen adlaşma seçiyor. “Önce” sözcüğü tek başına bir etiketi zorunlu kılmıyor.

## 3. Getirinceye ve sararıncaya

P260 sıra 23, 639 ve 767’de kök ve tür var. Arama tamamlanmış. Üçünde de yerli analiz ve kanonik aday sayısı sıfır. “Getirince” fiil adayı arşivde bulunuyor. “Getirinceye” için aynı dal -ye ekine geçemiyor.

P21’in kullandığı motor (yerel kayıt) zarf-fiili ADV ve END durumuna götürüyor. Buradan devam sınıfı açılmıyor. Oysa projeyle gelen morfoloji kaynağında (yerel kayıt) When sonrasında örtük adlaşma ve yönelme için ayrı bir bağlantı var. **-IncA → sıfırla adlaşma → yönelme** yolu gelecekteki ayrı bir sürüm için somut bir aday. [Teknik not](DESEN.md) arama ve kanonik gösterimdeki iki ayrı gereksinimi açıklıyor.

Seçilmiş 13 TRAIN örneğinde kaynak aynı zinciri istiyor. 11’inde hiç aday yok. İki “gelinceye” örneğinde yalnız gelin + ce + ye yolu var. Bunlar aynı ham yazılışın iki bağlamı. “Muhallebi kıvamına gelinceye” için gereken gel fiilini bu aday karşılamıyor. “Ölünceye dek” ve “bitinceye ve kahve içilinceye kadar” da yalnız hemen sağdaki “kadar” sözcüğüne güvenilemeyeceğini gösteriyor.

## 4. Sonraki adım

P263 önerisi, kaynakla seçicinin anlaştığı 18 kuşkulu kaydı eğitim tarafındaki benzer fiillerle karşılaştırmak. Aynı fiilin hem açık bir ayrılma hem de yapılmayan eylem okuması aldığı örnekleri yan yana koy. Önce kaynak tercihinin fiile göre kalıplaşıp kalıplaşmadığını araştır. Zaman sınırlarını ve “düşünmeden edememek” gibi kalıpları ayrı koru. P21’e bir düzeltme eklemeden önce bu ayrımı yeni eğitim etiketi taslağında açıkça tanımla.

Kapsam arşiv kayıtları (yerel kayıt), aday izleri (yerel kayıt) ve [özet](summary.json) içinde saklandı. 32 seçilmiş TRAIN örneği ve beş yalın -IncA karşılaştırması ana 49 geçişe eklenmedi. TRAIN belgesinde bulunmak seçicinin o örnekle eğitildiğini göstermiyor. Bu çalışma iç geliştirme incelemesidir. Canlı çıkarım, yeni eğitim, A2 kabul ölçümü ve kapalı TEST erişimi yok. Kararlı P21 ve etiketleri korundu.
