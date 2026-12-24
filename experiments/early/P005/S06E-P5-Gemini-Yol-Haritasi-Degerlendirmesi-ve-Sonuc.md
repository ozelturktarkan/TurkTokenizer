# Gemini yol haritasının değerlendirmesi ve S06E-P5 sonucu

9 Eylül 2026 · Temel yapı: P4 HR_0.25 · Yeni seçili yapı: P5 çıktı özellik aktarımı

**Sonuç:** Kişi, sıralı çatı ve olumluluk aktarımı uygulandı. Donmuş 6.336 sözcükte lemma+tür+ölçülen özellik doğruluğu **5.002 → 5.065**, yani **%78,95 → %79,94** oldu. Net 63 sözcük düzeldi; önceden doğru hiçbir özellikli çıktı bozulmadı. Bu havuzda gözlenen sonuçtur, sıfır risk veya bağımsız test garantisi değildir.

Yalın nesne önerisi ayrı ve daha dar bir deneyde sınandı; koruma koşullarını geçemediği için seçili P5’te kapalı. Lojistik pilot üretim filtresi yapılmadı; 0,88 eşiği eklenmedi. Eski P4 kaynakları, modelleri ve varsayılan girişleri değişmedi.

**1. Dış analizi nasıl değerlendirdim?**

| Öneri / iddia | Değerlendirme | Uygulanan karar |
|---|---|---|
| Üç eşleme düzeltmesi 75–80 hatayı sıfır riskle çözer. | İşaret edilen alanlar doğru; sayılar örtüşüyor, bazı kişi okumaları türemiş/refleksif, her alan düzeltmesi tam doğru sözcük üretmiyor. | Ayrı bileşen deneyleri ve karşı örnekler; ölçülen net kazanç 63. |
| PRON + ben/biz/sen/siz için kişi aktar. | Basit kişisel zamirlerde uygun; isim “ben”, bizimki gibi türetimler, iyelik kişisi ve yüklem kişisi ayrılmalı. | Kökü ve seçili okuması PRON olan basit kişisel zamirlerde eksik Person tamamlandı. |
| Zincirde Cau ve Pass geçiyorsa CauPass yap. | Sıra ve tekrar sayısı kaybolmamalı. Cau,Cau,Pass veya Pass,Cau aynı değildir. | Yalnız tam Cau,Pass zinciri ve VOICE_CAUS→VOICE_PASS yolu eşleniyor. |
| -mA yoksa Polarity=Pos yap. | Yüzey harfleri yeterli değil; -mA isim-fiil de olabilir, negatif zarf-fiil ve olumsuz yeterlik yolları var. | Fiil/fiilimsi biçimi ve fiilleşme kanıtı gerekli; olumsuz yollar ve mevcut Neg korunuyor. |
| Yakın yalın nesne lisansı 50–80 bağı kurtarır. | Kazanç sayısı ve özne karışıklığının biteceği öngörüsü kanıtsız. | TRAIN’de gözlenen fiillerle sınırlı bir öneri kolu denendi; gerilemeler nedeniyle kapalı tutuldu. |
| Doğru görünüm başa çıkmazsa başlığa ceza ekle. | Mevcut koşullu pozitif-görünüm kaybı zaten bunu teşvik ediyor; yeniden aynı hedefi eklemek erişilebilirlik garantisi yaratmaz. | Aynı cezayı ikinci kez eklemedim; gelecekte ayrı erişilebilirlik koruması tasarlanmalı. |
| Lojistik confidence_score kalibre P(correct) sayılabilir. | Pilotun ayrım gücü kalibrasyon kanıtı değildir; temel çıktı şeması şimdi ayrıca değişti. | Durum ve güven ayrı alanlar; confidence_score=null, NOT_CALIBRATED_FOR_PROJECTED_OUTPUT. |
| 0,88 eşiği %92+ kabul doğruluğu getirir. | Eski P4 CALIB tekrarında son çıktı+özellik doğruluğu %87,85. | Eşik uygulanmadı; güven modeli üretime alınmadı. |

**2. Aktarım düzeltmelerinin ayrı katkısı**

| Koşul | DEV doğru özellikli çıktı /4.070 | CALIB doğru özellikli çıktı /2.266 | Toplam /6.336 | Düzeltilen | Yeni yanlış |
|---|---:|---:|---:|---:|---:|
| Donmuş P4 | 3228 | 1774 | 5002 | 0 | 0 |
| Yalnız kişi | 3239 | 1809 | 5048 | 46 | 0 |
| Yalnız çatı | 3238 | 1776 | 5014 | 12 | 0 |
| Yalnız olumluluk | 3230 | 1776 | 5006 | 4 | 0 |
| Birleşik aktarım | 3252 | 1813 | 5065 | 63 | 0 |

Tekil katkılar 46+12+4=62; birleşimde 63 kayıt düzeliyor. Bir kaydın tam doğru sayılabilmesi için hem çatı hem olumluluk düzeltmesi gerekiyor. 58+13+5 toplamak doğru net kazanç hesabı değildi.

| Lemma+tür zaten doğru olan sözcüklerde alan uyuşmazlığı | Önce | Sonra |
|---|---:|---:|
| Kişi | 58 | 10 |
| Çatı | 13 | 0 |
| Olumluluk | 5 | 0 |
| Durum eki | 78 | 78 |
| İyelik sahibinin sayısı | 115 | 115 |

Kalan 10 Person uyuşmazlığı, dar basit-zamir kuralının dışında kaldı; hepsine yüzey veya kök adından kişi atamak güvenli varsayılmadı. İyelik kişisi/sayısı, durum eki ve fiilimsi görev seçimi için yeni çözüm üretilmiş sayılmıyor.

**3. Doğrulukta hangi katman değişti?**

| Ölçüt | P4 | Seçili P5 |
|---|---:|---:|
| Son çıktı lemma+tür | 5270/6336 = %83,18 | 5270/6336 = %83,18 |
| Son çıktı lemma+tür+ölçülen özellikler | 5002/6336 = %78,95 | 5065/6336 = %79,94 |
| Lemma+tür doğru, en az bir özellik yanlış | 268 | 205 |
| İç morfolojik aday, sıralama ve ilişki planı | Donmuş P4 | Aynı |

Kazanç çıktı şeması aktarımındadır. Sözcüğün kökü, türetim yolu, aday sırası veya seçilen görünüm kimliği değiştirilmedi. “Anlam doğruluğu %79,94 oldu” diye genellenemez: ölçüm önceki lemma/tür ve belirtilmiş özellik sözleşmesidir; tam morfem yolu ve bütün anlam doğruluğu değildir.

**4. Yalın nesne deneyini neden seçmedim?**

Gemini’nin tüm genel fiillere Nom lisansı açma önerisini daralttım: yalnız en az üç ayrı IMST TRAIN cümlesinde Nom/Acc nesne ile gözlenen 117 lemma; etkin, sonlu, fiil köklü genel yüklem; yalın NOUN; iyelik kişisi yok; yüklemden hemen önce veya arada aday kimliğiyle bağlanmış tek ADV. Mevcut açık istem çerçeveleri, nesnenin yazılmayabilmesi, Acc alternatifleri ve arama sınırları korundu. Nom desteği +1,25 olarak sonuçlara bakmadan sabitlendi.

TRAIN gözlemi, fiilin bütün anlamları için eksiksiz geçişlilik kanıtı değildir. Bu yüzden bu kol bir ölçüm deneyidir; kesin dilbilgisi kuralı veya üretime hazır onarım değildir.

| Havuz / bağlantı | Kaynak bağlantı | Önce tam doğru | Deneyde tam doğru | Yeni düzelen | Yeni bozulan |
|---|---:|---:|---:|---:|---:|
| DEV · nsubj | 330 | 59 | 58 | 2 | 3 |
| DEV · obj | 289 | 56 | 62 | 6 | 0 |
| DEV · obl | 361 | 67 | 67 | 1 | 1 |
| DEV · bare_obj | 95 | 3 | 9 | — | — |
| CALIB · nsubj | 185 | 67 | 67 | 1 | 1 |
| CALIB · obj | 167 | 48 | 55 | 7 | 0 |
| CALIB · obl | 152 | 57 | 57 | 0 | 0 |
| CALIB · bare_obj | 57 | 1 | 8 | — | — |

Bu bağlantılar tam hizalanan kaynak sözcüklerinde seçilmiş kısmi ilişki grafiğiyle karşılaştırıldı; tam bağımlılık çözümleyicisi LAS skoru değildir. bare_obj, obj satırının alt grubudur; toplanmaz.

| Sözcük ölçütü | DEV önce → deney | CALIB önce → deney |
|---|---:|---:|
| İç analiz lemma+tür | 3185 → 3185 | 1763 → 1762 |
| İç analiz özellik | 3060 → 3060 | 1692 → 1692 |
| Yanlış kesin iç karar | 591 → 592 | 360 → 361 |
| Son çıktı lemma+tür | 3373 → 3373 | 1897 → 1896 |

Önceden yazılan koruma koşulları: DEV **geçmedi**, CALIB **geçmedi**. Birleşik havuzda 13 ek nesne bağlantısı düzeldi; özne bağlantısında net 1, lemma+tür seçiminde net 1 kayıp ve 2 ek yanlış kesin karar oluştu. Bu yüzden `bare_objects=False` seçildi. Sonuçları gördükten sonra bonus/eşik değiştirip aynı havuzda yeni kazanan aramadım.

**5. Başlık kaybı önerisindeki eksik ayrım**

Mevcut `fit_head.py` her morfolojik adayın doğru lemma+tür görünümünü pozitif olarak işaretliyor. `numerics.objective`, doğru görünüm grubunun olasılığı düşük olduğunda zaten kaybı artırıyor. Başka bir ifadeyle doğru görünümün bastırılması mevcut hedefte bedelsiz değil.

Bununla birlikte ortalama koşullu kaybın azalması, her sözcükte en az bir doğru görünümün tepeye çıkmasını garanti etmiyor. Gerçek yeni deney; sözcük başına erişilebilirliği, yanlış kesinlik ve önceki doğru görünümleri koruma koşullarıyla birlikte ele almalı. Aynı cezanın tekrarından “94 vakanın 40–50’si kesin düzelir” sonucu çıkmaz. Seçili P5’in lemma/tür görünüm seçimleri değişmediğinden 94 başlık engeli bu turda çözülmüş sayılmıyor.

Kod: training_controls/layers_p4/fit_head.py (yerel kayıt) ve training_controls/layers_p4/numerics.py (yerel kayıt).

**6. Güven eşiği ve aday tavanı iddiaları**

| Eski P4 pilotuna 0,88 uygulanınca, CALIB | Kabul | Doğru | Doğruluk | Tüm sözcüklerde kapsam |
|---|---:|---:|---:|---:|
| İç analiz+ölçülen özellikler | 1418 | 1258 | %88,72 | %62,58 |
| Son çıktı+ölçülen özellikler | 1531 | 1345 | %87,85 | %67,56 |

Bu, eski P4 pilotunun sonradan yapılan tanısal tekrar ölçümüdür; P5 güven kalibrasyonu değildir. Kaynağı çözülemeyen kayıtlar eski tüm-sözcük sözleşmesindeki gibi uyuşmazlık sayılır. Bu sayılar tek başına her kaydın dilbilgisel yanlışlığını kanıtlamaz.

Gemini’nin raporumuza atfettiği “matematiksel paradoks” cümlesi bu raporlarda yok. 5799/6336=%91,52, sabit görünüm havuzunun mevcut kaynak sözleşmesi altındaki tüm-sözcük erişilebilirliğidir. Aynı havuz/ölçütte yalnız sıralama bu oranın üstüne çıkamaz; fakat bu, seçilmiş bir alt kümede %92 kabul doğruluğunu engellemez. Evrensel morfoloji tavanı da değildir. %92 doğruluk ve %92 kapsam ayrı hedeflerdir.

Yeni çıktıda `output_confidence.morphological_status`, `SINGLE_GROUP`, `COMPETITIVE`, `NO_ANALYSIS` veya `NOT_EVALUATED` olur. Grup tanımı eski iç analiz lemma/özellik gruplarıdır; tek grup tek analiz demek değildir. `confidence_score` null kalır ve kalibre edilmediği açıkça belirtilir. Eski lojistik model ve 0,88 eşiği uygulanmaz; BPE’ye yönlendirme politikası değişmez.

**7. Kullanım, sınamalar ve kalan işler**

```python
from s06e_p5 import load_selected

tokenizer = load_selected()
result = tokenizer.analyze_sentence("Sen geldin.")
```

Bu giriş doğrulanmış P5 aktarımını kullanır; mevcut P4 girişleri aynı kalır. Kök adayları ve ham iç özellikler korunur. Her görünümde `projection_base_features` eski alanları, `feature_projection.changes` yapılan aktarımın nedenini saklar. Sözcük tek başına incelenirse alternatifler yayımlanır; sahte bir bağlamsal kazanan üretilmez.

Altı dar kural testi geçti. Donmuş 675 DEV/CALIB cümlesinde aktarımın aday, görünüm kimliği, sıralama puanı ve planları değiştirmediği denetlendi. On yeni yazılmış cümlede canlı P4/P5 eşitliği ve BPE ID listesi/metin geri dönüşü doğrulandı. Yalın nesne deneyindeki tüm çözüm bloklarında bağımsız puan toplamı, adaylar, metin yeniden kurma ve grafik tutarlılığı kontrol edildi. TEST açılmadı; DEV/CALIB geçmişte görülmüş veridir.

Sıradaki anlamlı hedefler: kalan kişi yorumlarını tür/iyelik/kapsam ayrımıyla incelemek; 115 iyelik sayısı ve 78 durum eki uyuşmazlığını ayrı puanlamak; yalın nesne için fiil anlamı ve özne desteğiyle öğrenilmiş öneriler sınamak; başlığın erişilebilirliğini ayrı bir hedef olarak tasarlamak. Bu çalışmalar için kazanım garantisi vermiyoruz.

[export_schema_p5.py](export_schema_p5.py) · [s06e_p5.py](s06e_p5.py) · results_repair_p5/export-comparison.json (yerel kayıt) · results_repair_p5/nominal-comparison.json (yerel kayıt) · results_repair_p5/roadmap-audit.json (yerel kayıt) · results_repair_p5/selection.json (yerel kayıt)

Dilbilgisi dayanakları: [UD Türkçe kişi](https://universaldependencies.org/tr/feat/Person.html), [çatı](https://universaldependencies.org/tr/feat/Voice.html), [olumluluk](https://universaldependencies.org/tr/feat/Polarity.html), [nesne](https://universaldependencies.org/tr/dep/obj.html). Kaynak şemaların her ayrımını evrensel dilbilgisi kuralı olarak uygulamadık.
