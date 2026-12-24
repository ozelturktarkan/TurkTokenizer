# P543 · İki A3 kolu için karar notu

**İnceleme bekleniyor.** Hazırlık tamamlandığında kullanıcı kararı olmadan eğitim çalışmaz. Bu belge ölçülecek soruyu, veriyi ve karar ölçütünü sabitler. Henüz A veya B sonucu yok.

[P542 incelemesi](../p542_a3_girdi_denetimi/KOSU-INCELEMESI.md) · 100 kontrol (yerel kayıt) · Diğer 808 konum (yerel kayıt) · [Ayarlar](plan.json) · [Paket](README.md)

## Hangi farkı sınayacağız?

A3, aynı sözcüğün mevcut P21 çözümlemelerini puanlıyor. P21 son 2–4 harfi, ekleri ve ham komşuları zaten kullanıyor. B kolunun yararlı olması için iki sözcük sonunu aday yapısıyla birlikte işlemenin bu temel modelin üzerine katkı sağlaması gerekiyor.

| Karar | A · Kontrol | B · İki ek işaret |
|---|---|---|
| Eski özellikler | P21 yerel ve bağlam sütunları | Aynı sütunlar |
| Ek bilgi | Yok | -madan/-meden ve -ca/-ce/-ça/-çe |
| Doğal öğrenme örnekleri | 189.155 | Aynı 189.155 |
| Doğal aday satırları | 853.727 | Aynı 853.727 |
| P17 yardımcı örnek | 576 | Aynı 576 |
| Başlangıç | Tüm ağırlıklar sıfır | Tüm ağırlıklar sıfır |
| Öğrenme yöntemi | L-BFGS-B, en fazla 250 yineleme | Aynı bütçe ve durma ölçütleri |

Örneğin “açmadan”ın son harfleri her iki adaya da aynı. B, görünümü her adayın başlangıç türü, ek adları ve son türüyle birleştirir. Bir sütun bu yapıya, iki sütun da yapıyla birlikte hemen soldaki ve sağdaki ham sözcüklere ayrılır. Aynı yapıdaki adaylara ayrıcalık tanınmaz. Yeni sütun sözlüğü yalnız öğrenme girdilerinden çıkarılır. Değerlendirmede görülmemiş birleşimler atlanır. Bu sütunlar model içindir. Token kimlikleri değişmez.

İki kol birlikte eğitildiğinde ölçülen fark iki işaretin ve etkileşimlerinin toplam etkisidir. Her işaretin tek başına nedensel katkısı için ayrı deney gerekir. -maksızın/-meksizin grubundaki 24 kaynak dönüşümü ayrı kalır. Altı koşullu işaret A3 çağrısında arama tamlığı bilgisi bulunmadığı için bu pakette kullanılmaz.

## Hangi örnekler nerede kullanılıyor?

| Rol | P21 örneği | İki görünümün aday yapılarını ayırdığı hizalı örnek | İşlev |
|---|---:|---:|---|
| A3 öğrenme | 189.155 | 2.880 | A ve B öğrenmesi |
| A2 öğrenme için ayrılmış | 6.754 | 120 | Yalnız A3 tanısı |
| Eşik için ayrılmış | 7.120 | 82 | Yalnız A3 tanısı |
| İç değerlendirme | 7.053 | 105 | Birincil karşılaştırma |
| Rol dışında | 14 | 0 | Kullanılmaz |

P542’de A3 öğrenme rolünde P501 ile örtüşen 189.091 örnek vardı. P21 eğitimini yeniden kurmak için kalan 63 tek çekirdekli örneği ve P501’in eski kontrolü olan bir kaydı da iki kolda tutuyoruz. Bu kayıtlar aşağıdaki 100 kontrolde bulunmuyor. P21’deki özgün hedefler ve fiziksel matris sırası korunuyor. Kontrol ayrımı cümle, belge ve içerik kayıtlarıyla doğrulanıyor.

## 83 kayıp ve 17 kazanım

Bunlar P541’deki kural ile kayıtlı eski seçicinin ayrıştığı konumlar. Kaybın anlamı yalnız eski seçicinin kaynakla eşleşmesi, kazanımın anlamı yalnız kuralın eşleşmesidir. P543’te her adresin A ve B kararı yeniden ölçülür. Geçmiş yönler hedef veya özellik olarak verilmez. 100 adresin tamamı A3 öğrenme grubunun dışında.

| Ayrılmış rol | Eski kayıp | Eski kazanım | Toplam |
|---|---:|---:|---:|
| A2 öğrenme | 21 | 3 | 24 |
| Eşik | 24 | 5 | 29 |
| İç değerlendirme | 38 | 9 | 47 |
| Toplam | 83 | 17 | 100 |

P542 kayıtlarında (yerel kayıt) işaretler 83 kaybın 11’inde ve 17 kazanımın 3’ünde görüldü. Rapor bu 14 konumu ve diğer 86 kontrolü ayrıca karşılaştırır. İki kolun ortak ağırlıkları yeniden öğrenildiği için işaretsiz konumlarda da kararlar değişebilir.

Bu gruplar yukarıdaki rollere dahildir. Sonuçlara ikinci kez eklenmez. Sonraki A2 ve eşik planında aynı kontrol adresleri ayrılır. 908 eski konumun 699’unda adaylar yarışıyor. 209 tek adaylık konum ayrıca raporlanır. Bunlar otomatik doğru kabul edilmez.

## Sonuçları nasıl değerlendireceğiz?

1. Birincil ölçüm, iç değerlendirmedeki 7.053 örnekte kaynak anahtarıyla tam eşleşmedir. A’dan B’ye kazanımı, kaybı, değişen yanlışları ve belge bazındaki farkları birlikte inceleyeceğiz. A’nın eski P21 iç ağırlıklarından ayrıldığı kararları ayrıca sayacağız.
2. İki işaret için 105 hizalı örneği, işaretsizleri, yeni yazımları ve sözlükte bulunan yeni kökleri ayrı göstereceğiz. 105 örneğin 16’sı -madan/-meden, 89’u -CA grubunda. İşaretin görülmesi tek başına doğru çözüm kanıtı sağlamaz.
3. Net kazanç yoksa, sonuç yalnız birkaç belgeye dayanıyorsa veya kazanım eski doğrularda önemli kayıplarla geliyorsa B’yi otomatik olarak seçmeyeceğiz. Ortalama log kaybını ve A3 çağrı süresini yardımcı ölçümler olarak kullanacağız. Tekrarlı iç veriler bağımsız başarı iddiası sağlamaz.
4. Burada yalnız erişilebilir çok adaylı örneklerin A3 sıralaması ölçülecek. Her modelin A2’si daha sonra kendi puanlarına bağlanmalı. Doğru ve yanlış kabul, belirsizlik, aday eksiği, gerçek BPE kullanımı ve kayıpsız geri dönüş o aşamada ayrıca ölçülmeli.

**Karar kapsamı yalnız bu iki iç A3 eğitimidir.** P21, 345.127 kimlik, sözlük, aday motoru, BPE, dış veri ve kapalı TEST korunur. Üretim modeli seçilmez. Büyük eğitim, A2 kalibrasyonu ve bağımsız değerlendirme bu pakette başlamaz.
