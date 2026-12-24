# P7 — ilk kestirme paketi: uygulama ve deney sonucu

9 Eylül 2026. Üç kural ailesi uygulandı ve 3.260 TRAIN cümlesinde ayrı ayrı, ardından birlikte eğitildi. Her koşul aynı adayları, örnekleri ve optimizasyon bütçesini kullandı. TEST açılmadı.

DEV seçimi: **P5 kontrol**. CALIB kontrolü sonrası korunan seçici: **P5 kontrol**.

Bu rapordaki doğruluk, mevcut lemma/tür ve kaynakta denetlenen özellik göstergesidir. Tam kök–ek yolu doğruluğu değildir. Sıralayıcı başarısı ile morfolojik ID kabulü ayrı ölçülür.

## DEV: 4.070 sözcük / 293 cümle

| Koşul | İç lemma+tür | İç özellik uyumu | Yanlış kesin lemma+tür | Son görünüm uyumu | Koruma koşulu |
|---|---:|---:|---:|---:|---|
| P5 kontrol | 3185 | 3060 | 591 | 3252 | Kontrol |
| Tamlayan–iyelik | 3184 | 3059 | 593 | 3250 | Geçmedi |
| İyelik–durum | 3184 | 3060 | 592 | 3252 | Geçmedi |
| Kişi–yüklem | 3185 | 3060 | 591 | 3252 | Geçti |
| Üçü birlikte | 3184 | 3060 | 591 | 3252 | Geçmedi |

Son görünüm sütunu lemma+tür ve kaynakta ölçülen özelliklerin birlikte uyumudur. Yanlış kesin kararlar, eski seçicinin kesinleştirmesidir; etkin P6.1 kapısının yayımladığı yanlış ID sayısı değildir.

## CALIB: 2.266 sözcük / 382 cümle

| Koşul | İç özellik uyumu | Son görünüm uyumu |
|---|---:|---:|
| P5 kontrol | 1692 | 1813 |

Yeni paketlerin hiçbiri DEV üzerinde kontrolü geçen bir kazanan olmadığından, CALIB üzerinde yeni paket çalıştırılmadı. CALIB satırı doğrulanmış P5 kontrolüdür.

CALIB başlamadan önce DEV seçimi dosyaya mühürlendi. CALIB sonucuna göre yeni ağırlık veya eşik ayarı yapılmadı. DEV/CALIB daha önce görüldüğünden bu sonuçlar tarihsel geliştirme/gerileme kontrolüdür.

## Yeni özellikler doğru ve yanlış adayları ayırıyor mu?

TRAIN'de 16402 sözcükte hem uyumlu hem uyumsuz aday bulundu. Bu havuzdaki 1323 örnekte P5'in en iyi uyumsuz aday puanı en iyi uyumlu adayın üzerindeydi.

| Paket | Bu zor karşıtlarda farklı özellik üreten | Özellik farkı sıfır kalan | Öğrenilen katkı farkı iyileştiren | Kötüleştiren |
|---|---:|---:|---:|---:|
| Tamlayan–iyelik | 201 | 1122 | 130 | 71 |
| İyelik–durum | 312 | 1011 | 224 | 88 |
| Kişi–yüklem | 33 | 1290 | 25 | 8 |
| Üçü birlikte | 329 | 994 | 232 | 97 |

Ayrışmayan 994 karşıtın 322 tanesinde iki aday da NOUN. Bu durum, yalnız tür veya yakınlık bilgisinin iyelik/durum/sayı farkını her zaman ayıramadığını gösterir. Alan farkları tanılama kaydında örtüşen sayımlar olarak saklandı; dilbilimsel kök neden kararı değildir.

Özellik farkı oluşması doğru seçim garantisi değildir. Son iki sütun, sabit P5 cümle puanları üzerindeki TRAIN katkı tanısıdır; bütün cümleyi yeniden çözerek ölçülen başarı değildir. Gerçek DEV cümleleri yukarıdaki tabloda yeniden çözüldü.

## Uygulama ve sınırlar

- Tamlayan–iyelik: araya sıfat/belirleyici girebilen sınırlı pencerede sahip kişisi ve sayısı ayrı sinyaller. Nesnenin sayısı sahibin sayısına eşitlenmez.
- İyelik–durum: tamlayan/iyelik desteğinin durum ekiyle etkileşimi; TRAIN kaynaklı fiil/çatı–durum tercihi.
- Kişi–yüklem: yalın zamir adayı ile çekimli yüklem adayı karşılaştırılır; Gen zamir özne sayılmaz.
- Noktalama, eşgüdüm ve bütün adayları fiilimsi/çekimli fiil olan ara sözcükler pencereyi sınırlar. Bu, tam bir cümlecik veya ad öbeği çözümleyicisi değildir.
- Komşunun tüm farklı morfolojik okumaları kullanılır; destek ve çelişki birlikte bulunabilir. Altın etiket veya seçilmiş komşu analizi çalışma zamanı özelliği değildir.
- A3 uygulaması, yeni hesaplanmış P5 tam cümle max-marjinal puanları üzerinde yerel kısmi etiketli olabilirlik eğitimidir. Tam yapısal CRF eğitimi değildir.
- Adaylar, plan üreticisi, sözlüksel görünüm başlığı, eski başvuru seçicileri ve 224.309 ID sözlüğü korunur.

## Doğrulama

Sekiz kural testi geçti. Ek olarak 6 cümlede sıfır katkı P5 ile birebir eşleşti; 9 cümle bloğunda puan hesabı doğrulandı. Aday sırası ve kopya adaylar kanıtı değiştirmedi; etiket/seçilmiş komşu bilgisi eklenmesi özellikleri değiştirmedi. Her yeni DEV/CALIB koşusunda aday kimlikleri, tam cümle puanları ve ID üzerinden kayıpsız geri dönüş denetlendi.

## Etkin kabul politikası ve 2.000 hedefi

Bu sıralama deneyinin kendisi morfolojik kabul kapısını açmaz. Yeni seçiciye eski güven modeli otomatik uygulanamaz. Etkin P6.1 sürümü bu deney dosyalarından ayrı korunmuştur. Yeni politika devreye alınırsa bunun sonuçları ayrı raporlanmalıdır.

Bu tur seçicide koruma koşullarını geçen bir kazanç bulunmadığından yeni A2 modeli veya kabul genişlemesi uygulanmadı. **Etkin CALIB kabulü 98, incelenen kabul uyuşmazlığı 0 olarak kaldı. 2.000+ hedefi gerçekleşmedi.** Bu sıfır yalnız önceki tanılama verisine aittir; genel doğruluk garantisi değildir.

Mevcut aday havuzunda referansla uyumlu iç analiz üst sınırı 1.935, yüzeye aktarılabilir uyumlu analiz üst sınırı 1.915. 2.000+ doğru kabul için temsil/aday eksikliği ve kabul kapsamı çalışması da gereklidir; bu ilk paket havuzu büyütmez.

## Sonraki müdahale için somut sonuç

Bu paket yakın çevredeki olası sahip, ad ve yüklem okumalarını sayıyor; hangi iki adayın aynı öbeğe bağlı olduğunu kesinleştirmiyor. Bir sonraki kolda kanıtın aynı ilişki planındaki tamlayan–baş çiftinden çıkarılması, kişi/sayı/iyelik/durum özelliklerinin doğru çekim grubuna bağlanması ve doğru planın aramada erişilebilir olması ayrı sınanmalı. Eksik veya yanlış başa ait ipucunun ağırlığını büyütmek bu temsil sorununu çözmez. Ayrıca daha önce bulunan 174 iç analiz–son görünüm ayrışması, sabit aday havuzuyla 2.000 hedefine ulaşmanın önündeki ayrı bir inceleme alanıdır.

## Kanıtlar

- [Deney karşılaştırması](results_formulas_p7/comparison.json)
- Özellik tanısı (yerel kayıt)
- Değişen sözcüklerde doğrudan ve bağlamsal etki (yerel kayıt)
- Ayrıştırılamayan 994 TRAIN karşıtı (yerel kayıt)
- Eğitim ve optimizasyon (yerel kayıt)
- Önceden kaydedilen protokol (yerel kayıt)
- [Kural özellikleri](formulas_p7.py), [deney seçicisi](s06e_p7.py)
- Entegrasyon doğrulaması (yerel kayıt)
