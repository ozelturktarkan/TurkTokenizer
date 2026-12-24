# P126/P127 — Ön eğitimli küçük modelde morfolojik öğretmen

## Sonuç

**Ön kayıtlı morfoloji katkısı eşiği karşılanmadı.**

En iyi ana sonuç olağan Türkçe LoRA uyarlamasında. Morfolojik yardımcı eğitim, aynı koşuldaki bu kontrole göre BPB kaybını **%0,1837 artırdı**; üç başlangıçta da kötüleşti. Kötüleşmenin %98,75 güven aralığı **%0,1333–%0,2450**. Yüzey ve karıştırılmış etiket kontrollerine karşı güvenilir üstünlük de görülmedi. 120 dar iyelik çiftinde morph ve plain ortalaması aynı: **%69,72**.

Bu sonuçla aynı yardımcı öğretim reçetesini daha büyük bir eğitime taşımayı savunamıyorum. Bulgular, bu model/LoRA/veri bütçesi ve kayıplı 87 hedeflik öğretmen paketiyle sınırlıdır; bütün olası morfoloji yöntemlerini sınamış değiliz. Rust motoru bu deneyde değişmedi; burada ölçülen fark, modelin yardımcı öğrenme hedefiyle ilgilidir.

Bu çalışma, Qwen3-0.6B-Base üzerinde orijinal BPE korunurken TürkTokenizer hedefleriyle yardımcı eğitimin ek faydasını sınadı. Yeni tokenizer üstünlüğü, daha az token, insan morfoloji doğruluğu veya 12B/27B model eşdeğerliği ölçülmedi. Mühendislik kontrollerinin PASS olması bilimsel üstünlük anlamına gelmez.

12 eğitim P126’da tamamlandı; P127, aynı modeller ve verilerle değerlendirmeyi tamamlayan kayıtlı düzeltmedir. Tek bilimsel hipotez, dört kol ve üç başlangıç vardır.

## Ana sonuç: uyarlamadan ayrılmış 128 Wiki belgesi

63.938 içerik tokenı / 194.715 özgün UTF-8 baytı. BPB, içerik tahmin kaybının bayt başına bit cinsinden ifadesidir; düşük daha iyidir. EOS ayrı tutulur. Sonraki token top-1 doğruluğu ikincil ölçümdür, genel Türkçe anlama yüzdesi değildir. Uyarlanmış kollarda üç tohumun ortalaması gösterilir.

| Kol | BPB ↓ | Sonraki token top-1 |
|---|---:|---:|
| Uyarlanmamış Qwen tabanı | 1,329386 | %46,5451 |
| Olağan Türkçe LoRA uyarlaması | 1,258300 | %48,6805 |
| TürkTokenizer morfoloji öğretmeni | 1,260611 | %48,6195 |
| Yüzey biçimi kontrolü | 1,260758 | %48,6570 |
| Karıştırılmış etiket kontrolü | 1,260450 | %48,6320 |

### Morfoloji kolunun eşlenmiş farkı

Pozitif değer morfoloji lehine göreli BPB azalmasıdır; yüzde puan doğruluk farkı değildir. Güven aralıkları 10.000 eşlenmiş belge bootstrap tekrarıyla hesaplanan %98,75 ayrı aralıklardır (dört karşılaştırma için nominal aile güveni %95). Üç eğitim tohumu sabittir; aralıklar bütün olası eğitim rastlantılarını kapsamaz.

| Karşılaştırma | Göreli BPB azalması | Güven aralığı | Pozitif tohum | Ön kayıtlı eşik |
|---|---:|---|---:|---|
| Morph / plain | −%0,1837 | [−%0,2450; −%0,1333] | 0/3 | Geçmedi |
| Morph / surface | %0,0116 | [−%0,0063; %0,0306] | 2/3 | Geçmedi |
| Morph / shuffle | −%0,0128 | [−%0,0383; %0,0113] | 0/3 | Geçmedi |
| Morph / base | %5,1734 | [%4,3134; %6,3683] | 3/3 | Geçti |

Eşik: üç uyarlanmış kontrole karşı güven aralığının alt sınırı %1 göreli kazancı, uyarlanmamış tabana karşı sıfırı aşmalı; her karşılaştırmada üç tohumun da yönü pozitif olmalı. Önceki P122 sonucuyla mutlak BPB karşılaştırması yapılmaz: model, veri, tokenizer ve hesaplama düzeni farklıdır.

| Tohum | Morph / plain | Morph / surface | Morph / shuffle |
|---|---:|---:|---:|
| 17 | −%0,1811 | −%0,0187 | −%0,0118 |
| 29 | −%0,2066 | %0,0296 | −%0,0186 |
| 43 | −%0,1633 | %0,0239 | −%0,0081 |

## İkincil kontroller

### Önceden kullanılmış TQuAD regresyon verisi

267 paragraf / 53.237 token. Bu veri yeni bağımsız doğrulama değildir ve ana kabul eşiğini kurtaramaz. Aşağıdaki değerler betimseldir.

| Kol | BPB ↓ | Sonraki token top-1 |
|---|---:|---:|
| Uyarlanmamış Qwen tabanı | 1,379479 | %43,5167 |
| Olağan Türkçe LoRA uyarlaması | 1,345996 | %43,9112 |
| TürkTokenizer morfoloji öğretmeni | 1,345863 | %43,9268 |
| Yüzey biçimi kontrolü | 1,345612 | %43,8467 |
| Karıştırılmış etiket kontrolü | 1,345334 | %43,9056 |

### Ajan yazımı 120 iyelik çifti

30 köke bağlı dar bir kişi/iyelik uyumu tanısıdır; insan gold değildir. Ortak başlangıçtan sonraki sözcük+son nokta olasılıkları karşılaştırılır. Örnekler kök grupları içinde bağımlıdır; aşağıdaki doğruluklar genel dilbilgisi başarısı sayılmaz. Token uzunluğu etkisi ayrıca ayrıştırılmamıştır.

| Kol | Ortalama doğru tercih | Tohumlara göre doğru / 120 |
|---|---:|---|
| Uyarlanmamış Qwen tabanı | %70,00 | 0: 84/120 |
| Olağan Türkçe LoRA uyarlaması | %69,72 | 17: 82/120, 29: 85/120, 43: 84/120 |
| TürkTokenizer morfoloji öğretmeni | %69,72 | 17: 83/120, 29: 85/120, 43: 83/120 |
| Yüzey biçimi kontrolü | %70,00 | 17: 83/120, 29: 85/120, 43: 84/120 |
| Karıştırılmış etiket kontrolü | %70,83 | 17: 86/120, 29: 85/120, 43: 84/120 |

TRAIN’de 120 doğru sözcük yüzeyinin 110’u görülmedi; 30 çıplak kökün 29’u görüldü. Tam probe cümleleri ve iyelik sahibi+sözcük ikilileri görülmedi. Temel ön eğitim örtüşmesi bilinmiyor; bunlar yeni kök öğrenme kanıtı değildir.

Morfoloji uzmanı ham `good_logp - foil_logp` değerlerinden bütün sayımları yeniden doğruladı. Morph / plain eşlenmiş düzelme–bozulma sayıları 17 için 2–1, 29 için 0–0, 43 için 1–2: toplam net sıfır. Morph / surface farkı yalnız 43 tohumunda bir bozulma. Gerçek log-olasılık eşitliği yok. 360 tohum×çift bağımsız gözlem sayılmaz.

## Eğitim ve maliyet

Qwen3-0.6B-Base: 596.049.920 donmuş BF16 parametre. Q/V LoRA r8: 1.146.880; FP32 yardımcı başlık: 89.175; toplam 1.236.055 eğitilebilir parametre. 3.894 TRAIN belge, tek geçiş, koşu başına 2.003.512 hedef ve 374 optimizer adımı; 12 koşuda 24.042.144 hedef / 4.488 adım.

| Kol | Ortalama eğitim döngüsü (sn) | En yüksek CUDA allocated (MiB) |
|---|---:|---:|
| plain | 666,181 | 2357,120 |
| morph | 665,951 | 2357,120 |
| surface | 667,602 | 2357,120 |
| shuffle | 667,996 | 2357,120 |

Toplam ana eğitim döngüsü 8003,191 sn; 13 evaluator iç zamanlamasının toplamı 1103,474 sn. Bunlar tüm uçtan uca duvar süresi değildir. Model yükleme, testler, hash, hazırlık ve süreç başlangıçları eğitim döngüsü toplamının dışındadır.

Rust öğretmen yalnız TRAIN hedeflerini bir kez üretti: 620,361 sn çıkarım, 622,858 sn duvar süresi. Bu çıktı P125’ten değişmeden kullanıldı. Olağan LM uyarlaması üretimde bu öğretmen adımına ihtiyaç duymaz.

CUDA sayacı tüm cihaz VRAM’i veya Windows süreç belleği değildir. Çıkarımda öğretmen ve yardımcı başlık çalışmaz; bütün 13 sonuçta yardımcı çağrı sayısı sıfır şartı denetlenir. LoRA dalları ve yardımcı ağırlıklar bellekte kalır: 4,715 MiB yalnız FP32 parametre verisi. LoRA ek matris çarpımları vardır. Morph ile plain-LoRA mimarisi aynıdır; çıplak modele göre sıfır maliyet, gerçek üretim token/sn veya tepe çıkarım belleği bu deneyle ölçülmüş değildir.

## Bilimsel sınırlar

- Wiki yalnız bu uyarlamadan ayrılmıştır. Qwen ön eğitiminde bulunup bulunmadığı bilinmiyor; değerlendirme tek alandadır.
- Öğretmen insan gold değildir. 87 hedef; kök/sonuç POS, ek sayısı ve işlev özetidir. Kök kimliği, lemma, ek yüzeyi/sırası veya tam çözüm aktarılmaz.
- 447.073 sözcük sonuna yardımcı hedef uygulanır; 581 kabul edilmiş sözcük bağlam penceresi nedeniyle yardımcı maskeden çıkarılır. LM hedefleri korunur.
- Morfoloji hedefleri seyrek/dengesizdir. Yüzey kontrolü aynı maske ve boyutta olsa da görev zorluğu ve pozitif etiket yoğunluğu eşit değildir. Başarı yalnız ek bilgisine atfedilemez; başarısızlık morfolojinin tümüyle yararsızlığını göstermez.
- Sonraki-token tahmini, iyelik tanısı, insan bölümleme doğruluğu, soru-cevap ve genel bağlam anlama ayrı iddialardır. Bu çalışmada F1-macro veya büyük model eşdeğerliği ölçülmedi.

## Düzeltmeler ve korunmuş kayıtlar

P123’te ortak tokenizer EOS metaverisi ile Base belge sınırı farkı (151645/151643) ana eğitimden önce yakalandı. P124’te Qwen NFC normalizasyonuyla uyuşmayan NFD fixture düzeltildi. P125 TRAIN smoke sonrası, kalite görülmeden, aynı mantıksal batch16 mikro-batch16 olarak işlendi ve CE checkpoint parçası256 yapıldı. P126 bu kayıtlı düzenle yalnız bir kez12 ana eğitimi tamamladı.

P126 ilk değerlendirmede eski TQuAD’ın dört kaydındaki raw decoder kontrolünde durdu. P127’de tam dört kayıt için mevcut NFC eşdeğerliği doğrulandı: 391 exact raw round-trip,4 NFC eşdeğerliği. Tüm token kimlikleri, modeller, ham bayt paydaları ve istatistik aynı kaldı;13 değerlendirme baştan yapıldı. Dört kayıt raw-lossless tokenizer kanıtı sayılmaz. P126 başarısız olayı ve dosyaları korunur.

Kararlı P21, P119, aday/skor/ID/f32 sözleşmeleri ve önceki makbuzlar değişmedi. Bu çalışma kapalı TEST veya karışık TrMor kaynağını açmadı; önceki P121 erişim sapması kaydı korunur.

## Bağımsız denetimler

- Muhalif, mevcut istatistik fonksiyonlarını çağırmadan 13 × 395 ham kaydı, manifest kimlik/bayt/token/grup eşitliğini, 12 checkpoint SHA'sını ve sıfır yardımcı başlık çağrısını kontrol etti. 128 Wiki grubu için aynı 10.000 bootstrap çekilişini yeniden üretti; bütün ortalamalar, tohum yönleri, dört güven aralığı ve kabul kararı eşleşti.
- Morfoloji uzmanı 13 probe dosyasını ham log-olasılıklardan yeniden saydı. Yukarıdaki doğruluklar ve eşlenmiş düzelen/bozulan örnek sayıları eşleşti. En zayıf kişi grubu ikinci tekil kişi; mevcut sonuç bunun nedenini belirlemiyor.
- Root denetimi P127'nin 119 iç ve 114 dış dosyasını, P119'un 149 iç ve 285 dış dosyasını makbuz SHA'larına karşı doğruladı. Controller olayı complete, otomatik devam disabled. Bu bir ajan denetimidir; insan morfoloji gold doğrulaması değildir.

## Kanıt dosyaları

- [P127 özet](summary.json)
- Ham sonuçlardan istatistik (yerel kayıt)
- [Makbuz](release-receipt.json)
- Makbuz SHA-256: `9b67c2f4c1b2ea7d00d6a842b6fdfdd50225c63dc4f6e1b0271b408ecfb55eb3`
- Kurtarma kaydı (yerel kayıt)
- Mekanizma ve maliyet denetimi (yerel kayıt)
- Son makbuz denetimi (yerel kayıt)
