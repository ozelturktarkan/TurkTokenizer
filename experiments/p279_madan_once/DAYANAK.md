# P279 · Etiket kararının dayanakları

[Sonuç](SONUC.md) · 17 inceleme kartı (yerel kayıt) · Kaynak ve eğitim kayıtları (yerel kayıt) · Aday çiftleri (yerel kayıt)

**İncelenen belgelerde “-madan önce” için her durumda A ya da Z seçilmesini isteyen bir TrMor2018 talimatı bulamadım.** Aşağıdaki kaynaklar farklı soruları yanıtlıyor.

## 1. Kaynak etiketi neyi gösteriyor?

TrMor2018 veri açıklaması (yerel kayıt) hedefi ilk çözümleme olarak tanımlıyor. Derlem açıklaması (yerel kayıt) eğitim verisinin yarı otomatik hazırlandığını belirtiyor. [Kaynak makalenin 6–7. sayfaları](https://arxiv.org/pdf/1805.07946#page=6) otomatik ilk geçişin ardından belirli örneklerin gözden geçirildiğini ve sistematik sorunların düzeltildiğini anlatıyor. Buradan tek tek bu 17 konumun nasıl karara bağlandığını çıkaramıyoruz.

P15 dışa aktarım kaydı (yerel kayıt) ilk etiketlerin ve adayların korunduğunu belirtiyor. İncelenen 17 sözcükte, sağdaki 10 “önce”de ve R118’deki “sonra”da kayıtlı hedef ilk kaynak etiketiyle aynı ve durum `ORIGINAL`. P15 ile P21’in aynı hedefi göstermesi iki ayrı inceleme anlamına gelmiyor.

## 2. P21 iki yolu nasıl temsil ediyor?

[P11 kaynak eşlemesi](../early/P011/morphology_p11.py) ve [P12 kök eşlemesi](../early/P012/morphology_p12.py) üzerinden [P21’in kullandığı dönüştürücü](../early/P021/morphology_p21.py) ile bu konumların kaynak adaylarını eşledim. Dönüştürücü verilmiş etiketi bir anahtara çeviriyor. Yanındaki sözcüğe bakıp bir etiket seçmiyor.

| Yol | P15 kaynağındaki son bölüm | P21 olayları | Son tür |
|---|---|---|---|
| A | `Noun+Inf2+A3sg+Pnon+Abl` | `VN_MA` + `CASE_ABL` | NOUN |
| Z | `Adverb+WithoutHavingDoneSo` | `CONV_MADAN` | ADV |

A adlaşan eyleme ayrılma durumunu ekliyor. Z bütün sonluğu tek zarf-fiil olayı olarak tutuyor. Olayın adı cümledeki eylemin hiç gerçekleşmediğine dair ayrı bir doğruluk etiketi vermiyor. Sözcüğün son türü ile bütün öbeğin cümlede zaman zarfı görevinde olması ayrı sorular.

P15’te “önce”nin edat adayı `önce+Postp+PCAbl`. Eşlemede `PCAbl` kaynak alt türü olarak saklanıyor. Kanonik anahtar `["önce","ADP",[],"ADP"]`. Dokuz P21 adayı arasında bu anahtar da `["önce","ADV",[],"ADV"]` da var. Bir edat adayının bulunması, solundaki sözcükte `CASE_ABL` seçildiğini göstermiyor. [A3 sözleşmesinde](../early/a23/runtime.py) kaynakta seçilmiş komşu etiketi girdi olarak verilmiyor.

## 3. Yerel örnekler bir etiketleme kuralı veriyor mu?

P8–P23 mimari notları, ilgili kaynak eşlemeleri ve eğitim denetimi dosyalarında `WithoutHavingDoneSo`, `CONV_MADAN` ve “-madan / -meden önce” ifadelerini kontrol ettim. [P23 kaydının](../early/P023/S06E-P23-Etiket-Inceleme-Kaydi.md) 188. maddesinde “başlamadan önce” cümlede geçiyor. İncelenen sözcük “biriyseniz” olduğu için o kaydı “başlamadan”a verilmiş bir karar saymadım.

[P263](../p263_madan_train_review/SONUC.md) ve [P264](../p264_madan_contrasts/SONUC.md) zaman ilişkisini diğer işlevlerden ayırıyor. [P265](../p265_madan_blind_review/YONTEM.md) ve [P266](../p266_madan_remaining/YONTEM.md) açık zaman işaretini `T+` olarak kaydediyor. Bu işaret A veya Z yolunun doğrulandığını bildirmiyor. P279’da da bu ayrımı korudum.

## 4. Dilbilimsel çözümleme hangi olasılığı destekliyor?

Martina Gračanin-Yüksek, [A Note on –mAdAn (önce), §2–3](https://dergipark.org.tr/tr/download/article-file/52694#page=7) çalışmasında “önce”li yapıda `-mA` bölümünü adlaştırıcı olarak çözümlemeyi öneriyor. Yazarın dayanakları arasında olumsuzluk gerektiren ifadelerin kullanımı ve ek bir olumsuzluk ekinin kabul edilebilirliği var. [Sonuç bölümünde](https://dergipark.org.tr/tr/download/article-file/52694#page=15) konuşurların bu ölçütlerde farklı değerlendirmeler bildirdiğini de açıklıyor.

Bu çözümleme, zaman bildiren örnekler için **A yolunu ciddiye almayı** destekliyor. Makaledeki biçimbirim çözümlemesi ile P21’in olayları bire bir eşlenmiş değil. Çalışma TrMor2018 için bağlayıcı bir etiketleme yönergesi vermiyor. Bu 17 kayıt üzerinde yeni bir konuşur değerlendirmesi de yapılmadı.

## Kapsam

Yerel denetim yalnız seçilmiş iç TRAIN kayıtlarını, bunların makbuzlarını, kaynak belgelerini ve temsil kodunu kapsıyor. Örnek dizinleri ve P21 eğitim hedefleri arşivle karşılaştırıldı. Kaynakların kapalı veya elle etiketlenmiş değerlendirme bölümleri açılmadı. Model çalıştırılmadı.
