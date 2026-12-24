# P418 · İki uçlu ilişki taslağı

[Bağ kurucu](bag.py) · [P416 denetimi ve karşılaştırma](pilot.py) · [Yapay sınamalar](kontrol.py) · [Veri hazırlığı](hazirla.py) · [P417](../p417_baglam_isaretleri_archive/SONUC.md)

## 1. Verinin ayrılması

P391 ve P398’in Ana TRAIN cümleleri tam adresle birleştirilir. Kaynak sözcükleri ve başlangıçları karşılaştırılır. Aynı adres için önceki tamlayan listesi, yazım ve aday anahtarları uyuşmalıdır. 3 yazım ve 52 eski aday eksikliği hiçbir hedef veya komşuyla kesişemez. Çalışma sırasında P416 ve P417 kontrol adresleri ayrıca karşılaştırılır. Konum kimliği sıra, izleme ve dışlama amacıyla kullanılır.

P11’in kayıtlı TRAIN adayları kullanılır. P21 farkındaki tam bir yüzey kaydı varsa o satır eskisinin yerini alır. Fiziksel yollar aynı kanonik anahtarı taşıdığında tekilleştirilir. 1.060 ayrı yazımın 1.047’si önbellekte. Geri kalan 13 yazım noktalama ve işaretlerden oluşuyor. 101 hedefin bütün anahtar kümeleri önceki P21 kayıtlarıyla eşleşti. Hazırlıkta yeni aday üretilmedi.

P21’in `source_view` işlevi arşivdeki sözcükleri tek boşlukla birleştirir. Bu düzen kaynak belgenin kaybolmuş satır sonlarını geri getirmez. Tam aralığı eşleşmeyen birimi tahminle bağlamıyoruz. Birim, grup ve metin sınırlarını koruyoruz. Noktalama, korunan aralık, satır sonu veya tüm yollarında fiil, ilgeç ya da ünlem olan öğe yerel aramayı keser. Her kesitte tüm olası çiftler incelenir. Sözcük uzaklığına göre en yakın başı seçen bir kural yoktur.

## 2. Tek ilişki, dört işaret

Solda dış çekimi `CASE_GEN` ile biten ad, özel ad veya zamir, sağda dış ad katmanında iyelik taşıyan baş aranır. Bir dış hâl iyelikten sonra gelebilir. Türetimden önce kalmış iyelik yeni başa taşınmaz. Birinci ve ikinci kişi zamirlerinde kişi ve sayı eşleşir. “O” zamirinde üçüncü tekil aranır. Diğer adlarda üçüncü kişi iyeliği aranır. Adın çoğul olması doğrudan çoğul iyeliğe dönüştürülmez.

Her aday çifti için izin veren **iki anahtar birlikte** tutulur. Aynı ham aralıktaki olası tamlayan ve tamlananlar her iki yönde sayılır. Birden çok baş, birden çok tamlayan, başka bir ilişkinin içine girme veya zincirleme durumunda seçim yapılmaz. Açık bir eşgüdüm, eksik arama, boş küme veya kontrol adresi üzerinden geçilmez. Bu sınırın bitişiğindeki kesit de destekli sayılmaz. Yakındaki ilgisiz bir bağlaç da bu ilk sürümde gereğinden fazla çekimserliğe yol açabilir.

| Durum | Ölçüt | P416 bağlantısı |
|---|---|---|
| Destekli · supported | Tek yönlü rakip yok, iki uç birbirini tekil olarak buluyor. Bütün yol çiftleri kişi uyumlu. Aradaki tüm yollar basit sıfat, belirleyici veya sayı. Başka kapsam uyarısı yok. | Dört işaret tek bir ilişkiye bağlı olarak verilir. |
| Varsayım · hypothesis | Tek yerel eşleşme var. Rakip çözüm, olası ikinci görev, ad tamlaması veya niteleyici belirsizliği sürüyor. | Gerçek kanıt boş tutulur. Ayrı `if_link` alanında bağ varsayılırsa hangi adayların kalacağı gösterilir. |
| Çekimser · blocked | Uçlar yarışıyor, kapsam kesişiyor, arada açıklanamayan birim, eşgüdüm, fiilimsi ya da eksik girdi var. | Dört işaret de verilmez. |
| Yerel çift yok · none | Hedef için aynı kesitte kişi uyumlu çift bulunamadı. | İyeliğin yokluğu veya belirtili nesne görevi çıkarılmaz. |

Yüzeydeki “-ın” veya “-ı” tek başına bağ kurmaz. “Evin o bölümü” örneğinde “o”nun olası belirleyici yolu aranabilir, rakip okumaları saklanır. “O bölümü veya sürücüyü” dizisinde açık tamlayan olmadan iyelik ataması yapılmaz. “Tekel’in içki bölümünü” örneğinde “içki” gibi araya giren yalın bir ad ayrı bir öbek kurabilir. Bu tür ilişkilerde ihtiyatlı davranılır. Örnekler tasarımı anlatır, koşu sonucu içermez.

## 3. P416 dalları

| Uç | Aynı ilişkiyi tanımlayan işaretler | Dallar |
|---|---|---|
| Tamlayan | `tamlanan_bulundu` ve `ilgi_bagi_hedeften_basliyor` | K03.1, ayrıca ad çoğulu ortaksa K05.4 |
| Tamlanan | `tamlayan_cozuldu` ve `hedef_tamlanan` | K03.2, ayrıca dış hâl yokluğu ortaksa K04.2 |

Ek iki işaret [P417’nin ortak yol denetiminden](../p417_baglam_isaretleri_archive/gozlem.py) gelir. P416’ya özgün anahtar kümesinin tamamı verilir. [P416](../p416_ortak_morfolojik_kurallar_archive/ortak.py) etkin dalın aday koşulunu ayrıca arar. Örneğin K04.2 üçüncü kişi iyeliği ister. Koşul karşılanmazsa `unsupported_reading` görünür. P416’nın kalan anahtarları ve iki uçla uyumlu alt küme ayrı yazılır. Dört işaret aynı bağın iki yöndeki anlatımıdır. Dört bağımsız oy olarak puanlanmaz. İyelik ve belirtme birlikte mümkün olduğundan nesne görevi otomatik verilmez.

## 4. Ne ölçülüyor?

Önce 97 cümlenin bütün yerel bağları `baglar.jsonl` içine yazılır. Ardından hedefler için önceki arşivle adres kümesi eşitliği denetlenir. İki tamlayandan yalnız birini bulmak tam eşleşme sağlamaz. Önceki açık tamlayanı olmayan bir konumda bağ önermek de uyuşmazlık olarak raporlanır. Hiç bağ kurulmaması başarılı tahmin sayılmaz.

- `prior_in_pairs` beklenen bütün tamlayanların engellenenler de dahil olmak üzere olası çiftler içinde bulunduğu hedef sayısıdır.
- `exact` ve `mismatch` yalnız destekli veya koşullu öneri yapılan hedeflerde, iki grup ayrı ayrı hesaplanır.
- `prior_key_retained` önceki taslağın tamlanan anahtarının iki uçla uyumlu kümede kaldığını gösterir. `single_joint` bu kümenin tek elemanlı olduğu hedefleri sayar.
- `targets` 101 adresi, `deduplicated` metin ve sözcük sırasına göre ilk adresi koruyarak 98 konumu, `by_surface` yazım gruplarını verir.

Önceki ilişkiler aynı geliştirme arşivindeki ajan taslaklarıdır. Bu pilot bağımsız insan doğruluğunu, yeni köklere genellemeyi veya model başarımını ölçmez. Kapsam dışındaki örtük tamlayanlar, serbest sözcük sırası, iç içe öbekler ve yan cümleler ileride ayrıca ele alınabilir.
