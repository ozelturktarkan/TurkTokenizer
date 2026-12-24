# P540 koşu incelemesi · K16.2 ve BPE’ye dönüş

**Karar önerisi, sonraki karşılaştırmada P539 ortak yolunu (`ek39`) korumak.** Yeni üç koşulda da kazanımdan fazla eşleşme kaybı var. Önerim, test edilen erteleme işaretlerini otomatik BPE kararı için kullanmamak. Bunlar kaynakla uyuşmayan seçimleri saptamakta zayıf kaldı.

[Koşu sonucu](SONUC.md) · 1.040 karar (yerel kayıt) · Erteleme ölçümleri (yerel kayıt) · 146 inceleme adresi (yerel kayıt) · 6.981 koruma adresi (yerel kayıt)

## Kayıt denetimi

Kullanıcının çalıştırdığı `20261223T000234701658Z` koşusunun makbuzu, 43 çıktı, 18 paket dosyası, 5.038 girdi özeti ve 82 yapay sınamanın tamamlanma kaydı doğrulandı. P539 ve P540 izlerinde 27.512 cümlenin uygun konum dizinleri ve 31.936 kayıtlı öneri satırındaki önceki alanlar aynı. 295.907 uygun TRAIN konumu içinde 284.294 dış konumda değişim yok. 100 çelişkinin adresi ve durumu aynı. 1.834 kişide sıfır kayıp, 41 zarfta önceden var olan 10 kayıp, 257 kontrolde iki risk ve 17 eski riskte 16 eşleşme tüm koşullarda aynı kaldı.

Dört ana dalda 11.613 konumdan 7.632’sinde tek öneri puanlanabiliyor. 3.933 çoklu öneri, 11 çelişki ve 37 puan dışı tek öneri bu orana girmiyor. K16.2’de 1.195 konumun 1.040’ı puanlanabilir tek öneri, 152’si çoklu öneri, üçü eksik kaynak adayı. K16.2 dışındaki 6.320 eşleşme her seçenekte korundu.

| Koşul | Korunan | Kazanım | Kayıp | Başka uyuşmazlığa geçiş | K16.2 eşleşmesi / 1.040 | Toplam / 7.632 | Uyum |
|---|---:|---:|---:|---:|---:|---:|---:|
| P539 ortak | 6.981 | 0 | 0 | 0 | 661 | 6.981 | %91,47 |
| P540 dar | 6.974 | 1 | 7 | 0 | 655 | 6.975 | %91,39 |
| P540 ortak | 6.941 | 5 | 40 | 1 | 626 | 6.946 | %91,01 |
| P540 geniş | 6.790 | 66 | 191 | 5 | 536 | 6.856 | %89,83 |

Ortak seçim 241 çekimli gelecek uyuşmazlığından birini, 110 adlaşma uyuşmazlığından üçünü ve diğer 28 uyuşmazlıktan birini kaynakla eşleştirdi. 661 korumadan 621’i kaldı. Odağın 379 uyuşmazlığı 414’e, dört dalın 651 uyuşmazlığı 686’ya çıktı. Tüm taramada puanlanabilen tek önerilerde 7.820 eşleşme ve 997 uyuşmazlıktan 7.785 eşleşme ve 1.032 uyuşmazlığa geçildi. 282.710 sessiz konum, 282.710 gerçek BPE kararı anlamına gelmez.

## Neden kayıp var?

Ortak kural 46 adresi değiştirdi. “Çekimli veya genişleyen baş ve yan cümle bağı” gerekçesinin tek başına kaydedildiği 26 kararda 25 kayıp ve farklı bir uyuşmazlığa geçiş var. Bu 26 konumun ikisinde eski seçici de kaynakla eşleşmişti (`3.11.57/5`, `3.138.20/7`). Bu iki örnek kontrol panellerindeki eski iki riskten ayrı ölçülüyor. Ortak koşulun 40 kaybından 27’sinde kök, başlangıç türü ve ek adlarının sırası aynı, sıfat-fiilin türü farklı. Diğer 13’ünde ek dizisi değişiyor. Bu karşılaştırma fiziksel ID eşitliği hakkında sonuç vermiyor.

- “Kazanacağı yolunda bazı duyumlar” içinde “duyumlar” için `duyumla + geniş zaman` adayı yüklem desteği vermiş. “Göreceğim senin” içinde “senin” için `se` ad kökünden çıkan yollar olası baş sayılmış. Adayın mevcut olması, komşunun bu görevi üstlendiğini doğrulamıyor.
- “Yollayacağı günler gelir” iki kayıpta aynı pencereyle tekrarlanıyor. “Günler” için `günle-` fiili yüklem kanıtı olmuş. “İsteyeceği zamanlar olabilir” örneğinde benzer şekilde `zamanla-` okuması bir kazanım getirmiş. Bu kazanımın dayanağı da tartışmalı.
- “Oluşturulacak böyle bir ekip” ve “dağıtılacak böyle bir fon” örneklerinde iki yeni yol da niteleme. İlkinde eşleşme kazanılıyor, ikincisinde kaybediliyor. Bir başka kayıp “Sen de gelecek misin?” örneğinde. Soru yapısı yüklem okumasını destekliyor. Bu örneklerdeki kaynak tercihi ayrıca incelenmeli.
- “Ne zaman anlaşılacak merak ediyorum” bağlamında soru ve ikinci yüklem birlikte çekimli yolu destekliyor. “Ekleyebileceğiniz kullanılabilir grupları” ve “yapılacağı yaşanacak olaylara bağlı” örneklerinde sağdaki sözcüğün çekimli adayı rakip niteleme olasılığıyla birlikte incelenmeli.
- Tek farklı uyuşmazlık “keyif alacağın maça gidersin” (`3.60.8/2`). P539 adlaşmayı, P540 nitelemeyi seçti. Kaynak “alacak” adını ilgi ekiyle çözmüş. “Keyif al-” ve “maça” birlikte P540 okumasını destekliyor. Eşleşme olarak saymadım.

Ortak ve dar koşulda odak dışında değişiklik yok. Geniş koşul puan dışı “yatıracakları” yolunu nitelemeden adlaşmaya çevirdi. Her ikisi de “yatır-” kökünde, kaynak “yat-” ve ettirgen çatı bekliyor. Diğer iki eksik yol “Ölecek” ve “Dayanılacak” değişmedi. Üçü de seçici kaybı dışında kaldı.

## 100 kaynak işareti

İnceleme listesi (yerel kayıt) tüm koşullarda değişmeyen 100 uyuşmazlıktan oluşuyor. Güçlü niteleme işareti varken 57 kaynak çekimli gelecek zamanı, 41 kaynak adlaşmayı, bir kaynak “yiyecek” adını seçiyor. “Yapacak tek bir şey” ve “girebileceğiniz bir alan” niteleme lehine örnekler.

**Bir sınıflama sınırı var.** `3.204.7/14` “güçlendirecek” kaydında iki yol da `PART_FUT → ADJ` ile bitiyor. Kaynak “güç” adından fiile geçiyor, öneri “güçlen-” ile başlıyor. P540 yardımcı rol alanı yalnız fiil kökünden başlayan yolları niteleme saydığı için kaynağı “sözlük” göstermiş. Bu örneği kök ve türetim farkı olarak ayırdım. Böylece 99 konumda niteleme karşısında farklı okuma, birinde aynı niteleme sonucuyla farklı kök var. Kaynaklar, koşu ve orijinal puanlar korundu. Bu 100 kayıt doğrulanmış etiket hatası sayılmamalı.

## BPE’ye bırakmanın maliyeti

Dört karar seçeneği, dört erteleme tercihi ve dokuz kapsamın 144 ölçümünü adres bazında doğruladım. Aşağıdaki satırların tümünde aynı P539 kararları kullanılıyor. Ertelenen uyuşmazlığa kazanım puanı verilmiyor. Son sütun sabit payda kullanıyor.

| Erteleme | Ertelenen eşleşme | Ertelenen uyuşmazlık | Kalan eşleşme | Kalan uyuşmazlık | K16.2 uyumu | Genel uyum | Kapsam | Eşleşme / 7.632 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Yok | 0 | 0 | 6.981 | 651 | %63,56 | %91,47 | %100 | %91,47 |
| Karşı kanıt | 40 | 6 | 6.941 | 645 | %62,47 | %91,50 | %99,40 | %90,95 |
| Çatışma dahil | 54 | 8 | 6.927 | 643 | %62,07 | %91,51 | %99,19 | %90,76 |
| Zayıf bağ dahil | 276 | 91 | 6.705 | 560 | %57,21 | %92,29 | %95,19 | %87,85 |

**İşaretler K16.2 içinde riski ters yönde sıralıyor.** En güçlü karşı kanıtı alan 46 kararın 6’sı (%13,04), herhangi bir işaret almayan 673 kararın 288’i (%42,79) kaynakla uyuşmuyor. En geniş erteleme 367 puanlanabilir seçimi ve bir aday eksiğini bırakıyor. 367 içindeki uyuşmazlık oranı %24,80. K16.2’nin tamamındaki %36,44’ten düşük. Bu yüzden kalan K16.2 seçimleri kötüleşiyor. Dört dal genelindeki oran ise düşük uyumlu dalın payı küçüldüğü için yükseliyor.

Birden çok adaydan tek yol seçilen 5.599 konumda P539 uyumu 4.948 / 5.599 (%88,37). En geniş ertelemeyle 4.672 / 5.232 (%89,30) ve kapsam %93,45. P540 ortak koşulda oranlar 4.913 / 5.599 (%87,75) ve 4.677 / 5.278 (%88,61). Tek adaylı 2.033 seçim sabit. Ortak koşulda en geniş erteleme beş kazanımı koruyor ama 236 eşleşmeyi ve 85 uyuşmazlığı dışarıda bırakıyor. Kalan 6.710 eşleşme sabit paydada %87,92 ediyor.

## Sonraki adım önerisi

P541’de **146 adresi tek incelemede** ele alalım. 40 kayıp, beş kazanım, bir farklı uyuşmazlık ve 100 güçlü niteleme işareti birbirinden ayrı. 119 farklı yazım ve 144 farklı kayıtlı bağlam penceresi var. İki tekrarın sonuç üzerindeki etkisini ayrıca gösterelim. Öncelik, sağdaki ad ve fiil adaylarının cümlede gerçekten desteklenip desteklenmediğini, aynı ek dizisindeki tür farklarını ve kök sınırı sorunlarını ayırmak.

P539’un 6.981 eşleşmesini izleyelim. Bunların 40’ı 146 adres içinde, 6.941’i dışında. K16.2’nin kalan 894 puanlanabilir konumunda 621 eşleşme ve 273 uyuşmazlık var. Karar katmanına kaynak ve grup bilgisi vermeden tüm 1.040 seçimi ve 295.907 uygun TRAIN konumunu karşılaştıralım. BPE’yi güvenilir yol seçilemediğinde ayrı bir çıkış olarak tutalım. Bu işaretlerle otomatik erteleme önermiyorum.

Bu inceleme kayıtlı, tekrarlı TRAIN verisine dayanıyor. Bağımsız başarı, gerçek A2 kabulü veya BPE oranı ölçülmedi. Deney yeniden çalıştırılmadı. Eğitim, kalibrasyon, üretim veya etiket değişikliği yapılmadı.
