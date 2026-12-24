# P539 · Yöntem

## Karar alanı

Temel koşul `ek38`. P537 ortak (`ek37`) ve P538 geniş (`genis38`) diğer iki referanstır. P501 gözlemleri ve P508 adaylarıyla önce P538 izi yeniden kurulur. Önceki tüm kararlar cümle düzeyinde aynıysa P539 karşılaştırmasına geçilir. 295.907 uygun konumun içinde ana dört dalda 11.613 konum vardır. K02.2 ve K04.2 dallarında 5.828 etkin konum taranır. Bunların 5.529’u koruma, 281’i uyuşmazlık, 18’i aday eksiğidir. Diğer iki daldaki 1.437 eşleşme de korunur.

P537 ortak ile P538 geniş farklı yollar seçtiğinde iki yolu aynı bağlamda karşılaştırırız. Bu seçim ölçütü doğrudan aday anahtarlarını kullanır. 59 konumun (yerel kayıt) 43’ü K02.2, 16’sı K04.2 dalındadır. Kimlik ve sonuç listeleri yalnız hazırlık ve ölçüme girer. Önceki seçim aynıysa yolu koruruz. Alternatif yol mevcut ve izinli olmalıdır.

| P538 geçmişi | Konum | P538 ortakla eşleşen | Hedef |
|---|---:|---:|---|
| Ortak kazanım | 31 | 31 | Yeni bağ kanıtının önceki kazanımlara etkisini ölçmek |
| Ortak kayıp | 2 | 0 | Türetim ve nesne bağlantısını yeniden incelemek |
| Geniş ek kazanım | 15 | 0 | Ek bağlam desteği olan yolları almak |
| Geniş ek kayıp | 11 | 11 | Riskli genellemeleri ayırmak |
| Toplam | 59 | 42 | 17 olası ek eşleşmeyi sınamak |

## Bağlam ve seçim

- “Bütün büyüklüğüyle” ve “bütün varlığıyla” için dış ek zinciri sabit tutulur. Önceki zamirin hâli, sıfat kökünün çekim desteği ve sağdaki yüklem birlikte incelenir.
- “Vereceğin kararı bekleyeceğim” örneğinde “kararı” belirtmeli nesne olabilir. İki yanda gelecek okuması ve solda ilgi seçeneği varsa `ihtiyat39` önceki iyeliği de sınar. Bu koşulun ayrı tutulmasının nedeni kayıtlı kaynak tercihinin tartışmalı oluşudur. “Aldığın görevi hatırla” olumlu kontroldür.
- “Kovanın üstünü de … örttükten” için “de” bağlaç ve emir olabildiğinden bu emir okuması tek başına yüklem kanıtı sayılmaz. En çok beş sözcük sağda, kesintisiz bağlamda yeni eylem kanıtı aranır. “İşi yargı sürecine taşıdığını” ve “kilidi orta sahada çözdüğünü” örneklerinde aradaki öbeğin hâli ayrı izlenir.
- Diğer rakiplerde yalın ad, adlaşmış sıfat, eylem adı, zarf ve iyelikli baş değerlendirilir. Aynı çözümleme yolunda bulunması gereken ekler farklı adaylardan toplanmaz.

Kök, nesne, tür ve baş koşulları kendi kararlarını ayrı dener. Düzey 0 eski ortak seçimi korur. Dar, ortak ve geniş koşullarda alt sınırlar sırasıyla 3, 2 ve 1’dir. İhtiyat koşulu ortak kararı esas alır ve çift gelecek belirsizliğini ayırır. Eşikler bağlam kurallarıdır, olasılık anlamına gelmez. Aynı örnekler tasarımda kullanıldığı için bu bir TRAIN regresyonudur. Bağımsız doğruluk, yeni köklere aktarım veya gerçek kullanım performansı ölçülmez.

## BPE önerisini nasıl değerlendireceğiz?

P538’de 7.632 puanlanabilir tek önerinin 6.966’sı eşleşti (%91,27), 666’sı kaynakla uyuşmadı. Bu 666 konuma zaten bir morfolojik yol önerilmişti. Seçim anında hangisinin yanlış olduğunu bilmiyoruz. Puanlanan 2.033 tek adaylı örneğin tümü eşleşti. Birden çok aday arasından tek öneri seçilen 5.599 örneğin 4.933’ü eşleşti (%88,11). Aday sayısına göre bu ayrım yalnız ölçümde yapılır.

P539 dört ana dalın tek önerilerini iki şekilde inceler. İşaretler kaynakla karşılaştırmadan önce dondurulur. Kaynak etiketi, aday eksiği bilgisi, şüphe notu ve başarısız adres listesi ertelemeyi belirlemez.

1. **Yerel ayrılık** P539 ortak yolunun dar, geniş veya ihtiyat koşullarından biriyle ayrıldığı tek önerileri erteler.
2. **Geçmiş ayrılığı** yerel işaretlere ek olarak E, P526 dar, P528, P532, P537 ortak, P538 ortak ve P538 geniş koşullarından en az birinin başka bir tek yol seçtiği konumları erteler. Eski çoklu öneriler ve çelişkiler rakip tek yol sayılmaz.

Her iki senaryoda da ham sonuç aynen saklanır. BPE’ye bırakılması önerilen bir konum ayrı sayılır. Kaynakla çelişen bir öneriyi ertelemek ona doğru morfoloji puanı kazandırmaz. Doğru bir öneriyi ertelemek kapsam kaybıdır. 3.933 çoklu öneri, 11 çelişki ve 37 puan dışı tek öneri, puanlanabilir 7.632 tek öneriden ayrı gösterilir. Puan dışındaki 37’nin 34’ünde kaynak yolu adaylarda eksik, üçünde kaynak etiketi yoktur.

| Ölçü | Hesap |
|---|---|
| Ham uyum | Eşleşme / 7.632 |
| Erteleme sonrası uyum | Kalan eşleşme / kalan puanlanabilir tek öneri |
| Puanlanabilir kapsam | Kalan puanlanabilir tek öneri / 7.632 |
| Sabit paydada kazanım ve kayıp | Kalan eşleşme / 7.632 ile ham uyumu birlikte izle |
| Ertelemenin maliyeti | Ertelenen eşleşmeleri ve ertelenen uyuşmazlıkları yan yana say |

Tercih ölçütü yanlış tek önerilerin azalması ve eşleşmelerin korunmasıdır. Yalnız uyum yüzdesinin yükselmesi karar için yeterli değildir. 152 eski kaynak şüphesi ve dokuz bağlam kontrolündeki dört yeni kaynak şüphesi ayrıca raporlanır. Bu kayıtlar ajanın inceleme notlarıdır, etiketleri değiştirilmez.

[P21 akışında](../early/P021/pipeline_p21.py) kabul edilen yol morfolojik kodlamaya girer. Yol kabul edilmezse ham yazım BPE ile kodlanır. P539 yalnız ertelemenin sonuçlarını tahmin eder. A2 kabulünü, A3 sıralamasını veya BPE’nin kendisini çalıştırıp değiştirmez. Bu sayılardan gerçek üretim BPE oranı çıkarılamaz.
