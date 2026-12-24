# P417 · Yöntem ve kaynaklar

[Sonuç](SONUC.md) · [İşaretler](isaretler.json) · [Dallar](dallar.json) · [Statik dizin üretimi](arsiv.py) · [Makbuz](receipt.json)

## Dayanaklar

- [P416 kuralları](../p416_ortak_morfolojik_kurallar_archive/kurallar.json) içindeki her dil ailesinin dalları dosya sırasıyla 1’den numaralandı. Her dalın `requires` dizisi bölünmeden alındı. Sözlük anahtarı birebir aynı. G01–G05 denetim başlıkları işaret üretmiyor.
- [P416 karar sözleşmesi](../p416_ortak_morfolojik_kurallar_archive/SOZLESME.md) ve [aday karşılaştırma kodu](../p416_ortak_morfolojik_kurallar_archive/ortak.py) işaretlerden sonra uygulanacak aday kısıtlarını veriyor. Eksik kanıtı olumsuz bilgiye çevirmiyoruz. `match` alanı boş olan K01.3, K10.1 ve K18’in üç dalı aday elemez.
- [A3 çağrısı](../early/a23/runtime.py) içinde `Scorer.score(words, index, keys)` hedefe ait kanonik anahtarlarla çalışır. [P21 sıralayıcısı](../early/P021/path_ranker_p21.py) aynı anahtarı yinelenen bağımsız destek olarak değerlendirmemize imkân vermez. Adaylar arasında bir özelliğin mümkün olması başka, tamamında ortak olması başkadır.
- [P21 teklif aşaması](../early/P021/pipeline_p21.py) her uygun birim için `candidate_keys` ve `search_complete` alanlarını döndürür. Bunlar teklif sonrasında erişilebilir. [Ortak ham bağlam](../early/P019/context_p19.py) birimlerin aralık, grup ve konumunu tutar. Sözcük dizisi ham boşluk ayrıntılarını taşımaz. Korunan aralıklar grup sınırı oluşturur.
- [P21 olay temsili](../early/P021/typed_candidates_p21.py) kök, kök türü, sıralı olay ve tür çiftleri ile son türü ayırır. P21 kilidi (yerel kayıt) ve bu incelemede başvurulan altı kilitli kod dosyası denetlendi. A23 çağrı dosyasının özeti ayrıca kaydedildi.

## Karar ölçütü

İşaretler tablosu (yerel kayıt) elle hazırlanmış ajan taslağıdır. Her satırda kısa ad, sınıf, görülecek kanıt ve yanlış genellemeyi önleyen sınır vardır. Bir işaret birden fazla kaynağa ihtiyaç duyabilir. Sınıf, işaretin tam anlamını kurmak için gereken ek bilgiye göre seçildi. Örneğin bir adayda `CASE_ACC` görülmesi girdiyle saptanabilir. Bu gözlem [İnceleme](DALLAR.md) işaretine eşitlenmedi. Fiil biçimi de tek başına yerel anlamın geçişliliğini vermez.

**B** Türkçe I/İ dönüşümü ve NFC yalnız karşılaştırma kopyasına uygulanır. Birim yazımı korunur. Noktalama, kesme ve ek sınırı yeniden düzenlenmez.

**A** Tamamlanmış ve boş olmayan aday kümesindeki her anahtar denetlenir. `NOUN` ve `PROPN` tabanında son tür korunur. Ad yolunda yalnız `NUMBER_PL`, `POSS_*` ve `CASE_*` olayları kabul edilir. Çekim için en az bir olay, çoğul için doğrudan `NUMBER_PL` gerekir. Dış hâl yokluğu için bütün yollarda tüm `CASE_*` olaylarının yokluğu aranır. Ad çoğulunun gösterilememesi tekillik kanıtı oluşturmaz.

Fiil gözlemlerinde aynı `VERB` tabanı aranır. Olumsuzluk için ilk olayın tek bir `POLARITY_NEG` olması, K12 için tam olarak `TAM_AOR → CONV_KEN` ve son tür `ADV`, gelecek sıfat-fiili için `PART_FUT` ile son tür `ADJ` veya `NOUN` gerekir. `TAM_FUT` rakibi varsa gelecek sıfat-fiili bildirilmez. Bunlar dar yeter koşullardır. Örneğin çatıdan sonra gelen olumsuzluk bu dar kapsamda kaçabilir.

**C** Aynı grupta ardışık iki morfolojik birim arasında yalnız düz boşluk veya sekme kabul edilir. Her iki tarafta arama tamamlanmış ve aday bulunmuş olmalı. Tüm yollarda aynı fiil kökü, son tür fiil, solda `TAM_AOR`, sağda `POLARITY_NEG → TAM_AOR` aranır. Sonda `AGR_3_SING` bulunabilir. Taraf bilgisi ancak bu çiftle birlikte verilir. Satır sonu, noktalama, farklı grup, korunan aralık veya rakip ad yolu çifti engeller.

**Y ve S** için tabloda aramaya başlanacak ipuçları yazılıdır. Bunlar gözlem bileşeninin çıkışı değildir. Belirsiz bir baş, olay sınırı, sahip veya anlam yorumunu geçerli saymak P416’nın önkoşullarını zayıflatır. Başka bir çözümleyici veya sonraki deneylerle bazı işaretlerin sınıfı yeniden değerlendirilebilir.

## Girdi ve korumalar

[Gözlem taslağı](gozlem.py) bir P21 `Context` nesnesi, o metne ait önceden mevcut teklif alanları, birim dizininden tam arşiv adresine eşleme ve hedef birim dizini bekler. P21 çağrısı yapmaz. Eşlemenin aynı metne ait olması çağıranın sorumluluğundadır. Konum kimliğini kanıt olarak kullanmaz. Kaynak etiketi, doğru çözüm, seçilen yol, model puanı veya kayıt sıklığı okumaz.

Üç yazım adresi (yerel kayıt) ve 52 eski aday eksikliği (yerel kayıt) tam adresleriyle iki ayrı grupta saklanır. İki grup da hedef ve komşu kanıtı dışında bırakılır. Adresi eksik birim de kullanılmaz. Arama durumu bilinmiyorsa B dışındaki işaretler üretilmez. Bozuk anahtar sessizce atılmaz. Yolların ortaklığı yalnız mevcut motorun aday uzayını anlatır. Doğru yolun motorda eksik olabileceği ayrıca hesaba katılmalıdır.

## Yeniden denetim

`arsiv.py --check` önceki makbuzu, kilit özetini, kullanılan dosyaları, kontrol kümelerini, TSV kapsamını, dal eşlemelerini ve çıktıların içeriklerini karşılaştırır. `gozlem.py` için sözdizimi ve sınıf bildirimleri okunur. Bileşen içe aktarılmaz. Seçim, eğitim, aday üretimi veya veri taraması çalışmaz. Seçeneksiz çağrı yalnız bu klasördeki statik dizinleri ve makbuzu yeniden yazar.

`dallar.json` içinde `missing_after_B`, `missing_after_BA`, `missing_after_BAC` ilgili sınıflardaki gerekli işaretlerin elde edildiği varsayımından sonra kalan koşulları gösterir. `single_link` yalnız bir Y kaldığında ve S gerekmediğinde doğrudur. `summary.json` içindeki `measured_coverage` boş tutuldu. Gerçek veri üzerinde gözlenme ve doğruluk ölçülmedi.
