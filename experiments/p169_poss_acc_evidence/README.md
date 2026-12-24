# P169 — TRAIN iyelik–belirtme tam yol kanıt pilotu

Durum: READY_NOT_RUN. Kullanıcı proje kökündeki **BASLAT-P169.cmd** veya bu klasördeki **BASLAT.cmd** dosyasını çalıştırır. Eski kök BASLAT.cmd önceki makbuzlarda sabittir; P162 yönlendirmesi değiştirilmez.

Bu tur, kestirmenin doğru ve yanlış adayları ayırabilecek kanıt üretip üretmediğini ölçer. **P21/P168 A3 puanları ve A2 kararları değişmez; yeni model veya A2 eğitilmez.** Üretilen tanısal tercih çalışma zamanına bağlanmaz. Sonuç seçim/kabul kazanımı diye sunulmaz. Kanıt yararlı çıkarsa A3 uygulaması ve ona özel yeni A2 ayrı bir sonraki karar olur.

## Veri ve maliyet

- P162'nin mühürlü 4.081 TRAIN ve 477 TRAIN iç doğrulama kaydı; mevcut tüm aday yolları ve etiketsiz komşu aday önbelleği yeniden kullanılır. Yeni aday üretimi, model yükleme/çıkarımı, GPU, indirme veya API yoktur. CPU ile kaynak denetimi ve küçük kural değerlendirmesi yapılır.
- Aynı belgeler ayrıdır; P162'de dışlanan şüpheli belgeler, eski tam bağlam örtüşmeleri ve kaynak tutarlılığı filtresi korunur. Hedefler EXACT_WORD, ORIGINAL, original_gold = p12_gold = gold ve P21 kanonik yoluyla eşleşmiş olmalıdır. Kullanıcı koşusunda özgün TRAIN kaynaklarıyla yeniden doğrulanır.
- Temiz sözcüğü **kaynak bütünlüğü denetlenmiş** anlamındadır. Kaynak etiketlerinin dilbilimsel olarak kusursuz olduğu iddia edilmez; ajan veya mikro model tahmini eğitim etiketi yapılmaz. İlgili komşunun doğru etiketi kurala verilmez.
- Bu, P162'nin örnekleme ve sözlük dışı ID filtrelerinden geçmiş küçük havuzdur; bütün TRAIN'i temsil ettiği iddia edilmez. İç doğrulama P162 checkpoint seçiminde daha önce kullanıldı. Ayrı belge tanısıdır, yeni bağımsız test değildir. Yakın anlamlı kopya denetimi yoktur; tam bağlam denetimi vardır.
- CALIB/DEV üzerinde yeni kural ölçülmez. P168 koruma kayıtları yalnız hash/kapsam denetimi için okunur. Kapalı TEST açılmaz.
- İlk en fazla sekiz uygun hedefin kanıt süresi kaydedilir. Yapay süre sınırı, otomatik ikinci varyant veya eşik araması yoktur. Sıfır destek de geçerli bir sonuçtur.

## Sabit G1 hipotezi

Hedef aday çifti aynı kök, kök türü NOUN, son tür NOUN ve aynı başlangıç zincirindedir. Başlangıç boş veya yalnız NUMBER_PL olabilir. **Sondaki POSS_3_SING ile CASE_ACC yer değiştirir.** Başka kök/türetim, POSS_3_PLUR veya POSS+CASE_ACC içeren zincirler bu ilk çift kapsamına sessizce katılmaz.

Nokta, ünlem, soru veya noktalı virgülle sınırlı küçük cümlecikte hedefin solunda tek yapısal dayanak, sağında tek çekimli yüklem aranır. En fazla 12 sözcük; sol mesafe 4, sağ mesafe 8. Aradaki diğer bütün sözcüklerin bütün adayları eksiz ADV olmalıdır. Virgül, alıntı işareti, bağlaç, fiilimsi, ikinci yüklem, belirsiz ek öbek veya bilinmeyen aday kapsam dışıdır. Devrik diziliş ve gizli özne/iyelik çözümü ilk kapsamda yoktur. Desteklenmeyen sözcükler silinerek kalanlardan kanıt oluşturulmaz.

İki dal:

1. **Açık üçüncü kişi tamlayan + hedef + üçüncü kişi yüklem:** Aynı hedefin iyelikli/yalın yolu hem tamlayan bağına hem bu küçük cümledeki özne–yüklem kişi ilişkisine uyar. Çoğul tamlayan otomatik olarak POSS_3_PLUR zorlamaz. Hedef çoğulsa üçüncü tekil/çoğul yüklem olasılığı korunur.
2. **Açık birinci/ikinci kişi yalın zamir + hedef + uyumlu yüklem:** Zamir ve yüklemin kişisi/sayısı uyuşmalı; hedefin belirtmeli yolu aynı küçük cümlede nesne adayı olarak desteklenir. Üçüncü kişi yalın adları bu dala almak, belirtisiz tamlama/özne belirsizliği doğuracağından kapsam dışıdır.

Her sözcüğün kanıtı **tek tam kanonik aday anahtarından** gelir. Dayanak ve yüklemin bütün aday kombinasyonları incelenir; hepsi aynı hedef yolunu desteklemiyorsa karar yoktur. Bir adaydan kişi, başka adaydan hâl alınıp yapay yol kurulmaz. Aday sırası ve aynı adayın kopyaları oy sayısını değiştirmez.

Bu biçimsel bir **G1 hipotezidir**. Fiilin sözcüksel geçişliliği/istemi, gerçek anlamsal özne veya dünya bilgisi kanıtlanmaz. Örneğin anlamsal olarak bozuk bir cümle sırf kişi/hâl örüntüsüyle gerçek doğru sayılmaz. Kaynak karşı örnekleri bu nedenle saklanır; henüz çalışan seçiciye bonus veya eleme uygulanmaz.

## Ölçüm ve dosyalar

Her rolde toplam hedef, dar çift sayısı, referansı çiftte bulunan karşıt, referansı destekleyen/ters düşen kanıt, kararsızlık ve nedenleri, desteklenen kök/belge sayıları raporlanır. Referansı çiftin dışında olan örnekler ayrı tutulur. Başka adaylar varsa bir çifte verilen destek genel aday birinciliği sayılmaz; bütün hedef için tanısal tercih yalnız tam iki adaylı durumda yazılır.

Tüm uygun örnekler `train-evidence.jsonl.gz` ve `heldout-evidence.jsonl.gz` dosyalarına yazılır. `review-queue.json` ters desteği önce gösterir; kategori başına en fazla 20, belge/rol/kategori başına en fazla iki örnek içerir. Bu kısaltma tam kanıt dökümünü filtrelemez. Referans çelişkisi otomatik referans düzeltmesi veya otomatik model hatası kararı değildir.

104 ADJ/NOUN kontrolü, iki radikal, tilki ve altı A2 kabulünün P168 kayıtları korunur. Envanterdeki dar aday çiftleri ve donmuş seçimin bu çiftlere girip girmediği ayrı raporlanır. **Aday çiftinin varlığı bağlamsal kuralın tetiklenmesi veya seçimin değişmesi değildir; tek başına hata sayılmaz.** `protection.json` bunun hash ve statik kapsam denetimi olduğunu açıkça belirtir. Puan/A2 değiştiren çalışma modu bu denetimde reddedilir. Yeni canlı regresyon çalıştırılmış gibi sayılmaz. P21'in 166 kilitli dosyası ve P168 çıktı makbuzu koşu öncesi/sonrası doğrulanır.

R1 düzeltmesi: ilk koşu `20261128T022158497512Z`, iki kuru ADJ kontrolünün alternatif kur+POSS/kur+ACC yolları nedeniyle gereksiz `P169_PROTECTED_SCOPE_OVERLAP` hatası verdi. TRAIN okunmadan durdu. Eski kaynaklar ve hazırlık makbuzu `revisions/r0-before-scope-audit-fix` altında, başarısız koşu kendi runs dizininde korundu. Kural, veri ve örnekleme değiştirilmedi; yalnız koruma raporunun yanlış sıfır-örtüşme varsayımı düzeltildi. Aynı durum yapay 113 kayıtlık koruma testine eklendi.

İlerleme: `status.json`, `GUNLUK.log`, `LATEST_RUN.txt`, koşunun `run.log` dosyası. Sonuç: `SONUC.md` ve `result.json`. Ek kayıtlar: `split-source-audit.json`, `protected-control-records.json`, `protection.json`, `cost.json`, `receipt.json`. Windows durum yazımı P162'nin benzersiz geçici dosya/yeniden deneme mekanizmasını kullanır. Aynı anda ikinci koşu ve tamamlanmış koşunun otomatik tekrarı engellenir.

`BASLAT-P169.cmd --check` yalnız AST, hash ve yapay sözleşme kontrolüdür. Hazırlıkta bu çalıştırılır; gerçek TRAIN pilotunu kullanıcı başlatır.
