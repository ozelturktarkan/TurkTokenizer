# P155 — Selanikli için aynı kök ve tam zincir karşı örnekleri

Yalnız mevcut TRAIN önbelleği, kaynak cümleler, sözlük ve kayıtlı P153 skorları incelendi. Yeni model çıkarımı, eğitim veya skor değişikliği denenmedi. Dilsel yorumlar ajan incelemesidir; yeni insan doğrulaması/otomatik eğitim etiketi değildir.

## Çiftin sınırı

Karşılaştırılan iki adayda **kök metni, sıralı olayların tamamı ve son tür aynı**; yalnız kök türü NOUN/PROPN değişiyor. Bu incelemenin dar zinciri tam olarak `[["WITH","ADJ"]]`, son türü ADJ. Sözcüğün yalnız `-li` ile bitmesi veya adaylarından birinin WITH içermesi yeterli sayılmadı.

Büyük harfle başlayan ve bu çifti içeren **648** TRAIN önbellek kaydı bulundu. Bunların **404** tanesinde mevcut referans çiftin gerçekten bir üyesi: **402 NOUN, 2 PROPN**. Kalan **244** kayıtta referans başka kök veya tam yolda. Bunlar model doğruluk sayıları değil, önbellekteki referans dağılımıdır.

`inner_group=0` için dağılım 367 NOUN / 2 PROPN; `inner_group=1` için 35 NOUN / 0 PROPN. P153'ün kullandığı fit grubunda iki pozitiften biri P154'te sorunlu bulunan BAYATLI, diğeri Selanikli. Bu sayı yalnız bu dar, iki adayın birlikte bulunduğu aileyi kapsar; bütün Türkçe köken sıfatlarının sayısı değildir.

## Mevcut karşı örnekler

| Kayıt ve bağlam | Aynı çiftte desteklenen okuma | Neyi gösteriyor? |
|---|---|---|
| Selanikli milletvekilleri — `3.93.96` | selanik / PROPN → WITH → ADJ | Hedef örnek. P21 NOUN yolunu 0.1490538 puan önde seçmiş. |
| Taşralı haberciler — `1.2.36` | taşra / NOUN → WITH → ADJ | Köken/bölge anlatımı ve ardından isim gelmesi tek başına özel isim kökü gerektirmiyor. |
| Önemli durumlarda — `1.2.83` | önem / NOUN → WITH → ADJ | Büyük harfli niteleyici, PROPN olmak zorunda değil. |
| Duygulu bir sesle — `1.2.360` | duygu / NOUN → WITH → ADJ | Duygu sözlükte gerçek özel isim olarak da var; bu özellik tek başına seçimi belirlemiyor. |
| Şerefli bir insan — `1.2.588` | şeref / NOUN → WITH → ADJ | İnsan nitelemek PROPN kökü için yeterli değil. |
| Gururlu kız — `1.2.935` | gurur / NOUN → WITH → ADJ | Aynı niteleyici+insan bağlamında cins isim kökü gerekiyor. |
| … doktor: — Akıllı uslu bir kız … — `1.14.232` | akıl / NOUN → WITH → ADJ | Ham bağlamın ilk sözcüğü olmama koşulu da büyük harf sorununu çözmüyor; alıntı başlangıcı var. |
| Üçüncü Bölüm Kırağılı bir sabahtı … — `1.9.343` | kırağı / NOUN → WITH → ADJ | Başlık sonrası büyük harf, ham sözcük indeksiyle güvenle ayrıştırılamaz. |

Bunlar basit zorlamaların karşı örnekleridir; yeni bir kural çalıştırılıp ölçülmüş gerileme sayısı değildir. Selanikli dışındaki örneklerde yeni P21 skoru üretilmedi. Ajan yorumu ve eski referans birbirinden ayrıdır; 402 referansın tamamı insan tarafından doğrulanmış sayılmadı.

## Aday çiftinin varlığı seçimi daraltmak için yetmiyor

- **Denizli** (`3.67.36`): mevcut referans `denizli / PROPN / [] / PROPN`. `deniz / NOUN veya PROPN → WITH → ADJ` çifti de adaylarda var ama şehir/takım adı okumasının kökü ve zinciri başka. Çiftin varlığı nedeniyle sözcüğü o çifte zorlamak hatalı olur.
- **Kuralı** (`2.1.1278`): kayıtlı P21 kazananı `kural / NOUN → CASE_ACC → NOUN`. Adaylarda `kura / NOUN veya PROPN → WITH → ADJ` çifti de var. Bu, çift dışı kazanan koruması örneğidir; CASE_ACC referansının ayrıca dilsel doğrulandığı iddiası değildir.
- **BAYATLI** (`3.65.1`): önceki incelemede ayrılan soyadı/referans sorunu. Görünür PROPN etiketini temiz pozitif diye eğitime katmak, eksik yalın soyadı yolunu düzeltmez.

Gelecekte skor değişikliği denenecekse mevcut kazananın ilgili çiftte olması, aynı kök ve eksiksiz aynı olay zincirinin korunması gerekir. Bunlar yalnız kapsam koşullarıdır; PROPN'e puan eklemek için dilsel gerekçe oluşturmaz.

## Sözlük kökeni de tek başına karar vermiyor

Kayıtlı fiziksel yollarda:

- Selanik için gerçek PROPN sözlük kaydı `ZL:55645` ve NOUN kaydı `ZL:20856` var; ayrıca büyük harften üretilmiş bir ad okuması aynı PROPN kanonik anahtarına gidiyor.
- Duygu için de gerçek PROPN kaydı `ZL:63364` ve NOUN kaydı `ZL:6376` var. Buna rağmen “Duygulu bir sesle” bağlamında cins isim kökü destekleniyor.
- Taşra/Şeref örneklerinde PROPN alternatiflerinin kayıtlı kaynağı büyük harf aday üretimi. Bu gözlem, gerçek PROPN sözlük kaydı olan her kökü zorla seçme kuralını geçerli kılmaz; Duygulu karşı örneği yeterli.

Bu kayıtlar yalnız inceleme kanıtı olarak kullanıldı. A3'e fiziksel yolu değiştirme yetkisi, yeni sözlük girdisi veya yeni ID eklenmedi.

## TRAIN kök sıklığına bakarken belge sızıntısı

Donmuş TRAIN sıklık kaydı: selanik PROPN=7; duygu NOUN=118 / PROPN=1; taşra NOUN=5; şeref NOUN=14; önem NOUN=286. Bunlar referans sayıları, yeni etiketler değildir.

**Selanik kökünün yedi kullanımı da hedefin bulunduğu `3.93` belgesinde.** Beşi yalın Selanik, biri Selanik'te, biri hedef Selanikli. Hedef sözcüğü çıkarmak altı kullanım bırakır ama belgeyi tamamen dışarıda tutmak **sıfır destek** bırakır. Bu sıklığı kullanıp aynı belgedeki Selanikli'yi düzeltmek bağımsız belge başarısı kanıtı olmaz. Cümle girişli mevcut Scorer'a belgenin referans etiketlerini çalışma zamanı bağlamı gibi vermek de doğru değildir.

## Karar

Büyük harf, WITH zinciri, ardından insan/isim gelmesi ve sözlükte PROPN kökü bulunması tek başına güvenli düzeltme kuralı sağlamıyor. Mevcut kayıtlar bu basit zorlamaları elemek için yeterli. Temiz, başka belgelerden gelen pozitif desteği bu dar ailede gösteremedik; Selanikli için özel bir bonus ayarlayıp başarı ilan etmiyoruz.

Yeni deney gerekli görülmedi; BASLAT.cmd değiştirilmedi. P21, referanslar ve önceki sonuçlar korundu. Sonraki veri işi, aynı yarışmayı gerçekten içeren farklı belgelerden pozitif örnekler aramak veya ayrı bir tasarımda kök türü bilgisinin farklı zincirler arasında aktarımını incelemek olabilir. Bu inceleme yeni model önerisinin başarım kanıtı değildir.

`pair-catalog.json` filtrelenen 648 kaydı, `cases.json` 11 odak örneğini, `support.json` kök sıklığı/belge denetimini, `provenance.json` kayıtlı aday kökenlerini, `receipt.json` kaynak doğrulamasını içerir.
