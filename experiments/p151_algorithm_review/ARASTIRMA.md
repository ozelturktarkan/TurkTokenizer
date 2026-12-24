# P151 — Seçici algoritmaları: kaynak incelemesi ve mimari kararı

27 Kasım 2026. Kullanıcının açık internet araştırması talimatıyla mevcut kod, önceki deneyler ve birincil yayınlar incelendi. **Araştırma tamamlandı; yeni model uygulanmadı, indirilmedi, eğitilmedi veya çalıştırılmadı.** P21 ve önceki deneyler değişmedi. Aşağıdaki mimari bir deney önerisidir; başarımı kanıtlanmış bir proje sonucu değildir.

## Mevcut algoritmanın gerçek sınırı

`path_ranker_p21.py`, 1.048.576 ağırlıklı, hash özellikli doğrusal aday puanlayıcıdır. Kök, kök türü, tam olay dizisi, ardışık olay çiftleri, son tür, harf sonları, büyük harf ve komşu sözcük özellikleri kullanır. Dolayısıyla ek sırasını hiç görmüyor demek yanlış olur. Yakın bağlam ±3, daha uzak kelime özellikleri ±12 konuma kadar uzanır; bunlar öğrenilmiş bir tam cümle/bağımlılık temsili değildir. Sözcük adayları ayrı ayrı sıralanır. Yerel ve bağlam puanları ayrıdır; softmax aday kümesi üzerinde hesaplanır. Doğru aday kümede yoksa yüksek softmax yine yanlış olabilir.

`training_controls/architecture_p21/native_train.py` doğal aday seçimi kaybına 0,02 katsayılı eski sentetik bağlam CE katkısı ekler; etkin `paired` katsayısı 0'dır. Eğitim kütüphanesinde çiftli kayıp bulunması, seçili P21'in onu kullandığı anlamına gelmez. A3 zaten bir aday sıralayıcıdır; önerilen yenilik sadece kayba “ranking” adı vermek değildir.

A2 (`confidence_p21.py`, `gate_train.py`) seçilen tam yolu kabul/reddeder. İki aşamalı lojistik uyarlama ve ayrı eşik belgeleri kullanır; yolu değiştiremez. Mevcut API skoru kalibre olasılık diye sunmaz. Eşik aramasında görülen bir alt sınır, çok sayıda eşik arasından seçim ve veri varsayımları ayrıca incelenmeden Türkçe genelinde doğruluk garantisi değildir.

P27, donmuş P21 puanlarına komşu POS/işlev geçişlerinden ileri–geri marjinal katkısı ekledi; tam cümleyle eğitilmiş sinirsel bağlam kodlayıcısı değildi. P33 de A3'ü değil, mevcut A2 kanıtlarının çiftli sıralama kaybını sınadı. Bunları yeniden isimlendirip yeni yöntem diye sunmamalıyız. P150 ise tanıda 2 seçim kazancı/2 gerileme, doğal DEV'de sıfır seçim kazancı ve net 2 doğru kabul kaybı verdi. Harf skorlarını karıştırma yolu bırakılmalı; tam yol ölçümü korunmalı.

## Birincil kaynaklardan ne alıyoruz?

| Yöntem | Kaynakta doğrulanan özellik | Projemiz için karar |
|---|---|---|
| Perceptron + Viterbi | Zemberek kaynak kodu, Sak ve arkadaşlarının çalışmasına dayanan üçlü analiz özellikleriyle cümle yolu çözümler. | Ucuz, güçlü bir yapısal karşılaştırma; uzak ilişkileri tek başına çözmez. Zemberek adayları P21'e aktarılmaz. [Kod](https://raw.githubusercontent.com/ahmetaa/zemberek-nlp/master/morphology/src/main/java/zemberek/morphology/ambiguity/PerceptronAmbiguityResolver.java) |
| Bağlam ve analiz kodlayıcıları | Shen ve arkadaşları kök karakterlerini, morfolojik etiketleri ve yüzey bağlamını LSTM'lerle temsil ederek mevcut analizleri karşılaştırır. Türkçe de değerlendirilir. | P21 sözleşmesine en doğrudan uyan araştırma dayanağı. [COLING 2016](https://aclanthology.org/C16-1018/) |
| Morfolojiye duyarlı ağ + Viterbi | Yıldız ve arkadaşları kök/özellik temsillerini pencere tabanlı evrişimsel bir ağ ve Viterbi ile birleştirir. | Sinirsel puan + yapı birlikte kullanılabilir; bunu BiLSTM modeli diye yanlış tanımlamıyoruz. [Makale](https://arxiv.org/pdf/1702.03654) |
| Transformer encoder–decoder | Transmorph karakter ve alt sözcük girdilerini karşılaştıran bir üretici mimari kullanır. | Doğrudan aktarım yerine yalnız aday puanlamasına uyarlanması gerekir; ilk düşük maliyetli adım değil. [TÜBİTAK, 2022](https://journals.tubitak.gov.tr/elektrik/vol30/iss5/15/) |
| Önceden eğitilmiş Türkçe kodlayıcı | DBMDZ kendi deposunda Türkçe BERT, DistilBERT, ELECTRA ve ConvBERT seçeneklerini belgeliyor. | Küçük model yetmezse donmuş bağlam özellikleri/öğretmen seçeneği; indirme ve çalışma maliyeti ayrıca ölçülür. [Geliştirici deposu](https://github.com/dbmdz/berts) |
| Gözetimsiz graf sıralaması | 2025 tarihli kurumsal kayıtta belirsiz analizleri sıralama ve PageRank kullanan yöntem açıklanıyor. | Tam yöntem/karşılaştırma koşulları burada doğrulanmadı; bunu en iyi yöntem veya ilk tercih ilan etmiyoruz. [Kurumsal kayıt](https://acikerisim.btu.edu.tr/items/8dba95a8-8b22-4b3c-b6f0-db95d4b5f559) |

Makale yüzdelerini bizim yüzdelerimizle karşılaştırmadım: aday üreticisi, etiket şeması, belirsiz/tüm sözcük paydası, veri ve bölmeler farklı. Güncel araştırma taraması yapıldı; kapsamlı bir güncel liderlik tablosu iddiası yok. TurkishMorpheus model kartına web aracından erişilemedi; mimarisi veya başarımı burada doğrulanmış kaynak olarak kullanılmadı.

## Seçilen araştırma yönü

**Donmuş P21 adayları + küçük bağlam ağı + adayın sıralı olay zinciri + modele özgü kabul kapısı.** Bu, proje için önerdiğimiz uyarlamadır; herhangi bir yayının hazır TürkTokenizer sonucu değildir.

```mermaid
flowchart LR
    X[Ham metin ve korunan sınırlar] --> A[P21 aday motoru: sabit]
    X --> H[Küçük cümle bağlamı kodlayıcısı]
    A --> G[Kök, türler ve sıralı olay kodlayıcısı]
    G --> S[A3: her mevcut adaya bir puan]
    H --> S
    S --> Q[Yeni A3 kimliğine bağlı A2]
    Q --> M[Mevcut fiziksel yol ile MORPH]
    Q --> B[Belirsiz veya güvensizse BPE]
```

İlk aday için küçük, iki yönlü LSTM ailesi seçiyorum. İç boyutlar, bellek ve süre bu araştırmada ölçülmedi; birkaç milyon parametre civarında bir tasarım hedefi var, donanım garantisi yok. 182M dil modelinin bütün dil üretme görevini bu dar seçiciye taşımak zorunlu değil. Ufak Zeka pilotunun sonuçları da bu seçicinin başarı kanıtı sayılmaz.

Proje sözleşmesine yönelik somut tasarım:

- Aday girişi tam kanonik anahtar: kök karakterleri, kök türü, **sıralı `(ek işlevi, tür geçişi)` olayları** ve son tür. Tür geçişleri/örtük türetimler kaybolmaz. İç özellik embedding ID'leri fiziksel 345.127 ID sözlüğünden ayrıdır.
- Bağlam girişi ham sözcüklerdir; başlık biçimi bağlamda gözlenir. Kullanıcı metni küçük harfe çevrilmez. Gerçek ham/protected grupları aşılmaz; yeni segmentasyon yapılmaz. Cümledeki diğer sözcüklerin referans analizleri veya doğru özne etiketi çalışma zamanına verilmez.
- Mevcut `Scorer` sözleşmesi korunur. İlk kontrollü varyantta yerel P21 puanı sabit tutulup yeni ağın bağlam katkısı eklenir: `total = P21.total + delta`, `local = P21.local`, `context = P21.context + delta`. Yeni katkının son katmanı sıfırla başlatılarak ilk durum P21'e eşitlenebilir. Bu başlangıç eşitliği eğitim sonrası gerilememe garantisi değildir.
- Eğitim bütün mevcut adaylar üzerindeki koşullu kayıpla yapılır. Doğru tam yol erişilemiyorsa A3'e imkânsız hedef verilmez; bu örnekler A1 açığı ve A2 risk değerlendirmesinde ayrıca tutulur. Aday eleme/pruning ile hatalar saklanmaz.
- İlk modelde ayrı CRF veya öğrenilmiş parser eklemiyoruz. İki değişikliği birlikte yapıp hangi bileşenin etkili olduğunu belirsizleştirmeyeceğiz. Yapısal çözümleme sonra ayrı bir varyant olabilir.

Buradaki en önemli yenilik, daha fazla elle kural yazmak yerine tam cümle kanıtının tam adaylarla etkileşimini öğrenmektir. Bu daha iyi özne/nesne ayrımı öğrenebilir; gerçekten öğrendiği henüz gösterilmiş değil. Kullanım cümlenin tamamının verildiği çözümlemedir. Yalnız geçmiş tokenların erişilebilir olduğu akış üretiminde iki yönlü bağlam aynı şekilde kullanılamaz; o kullanım ayrı tasarım gerektirir.

## A2 ve yapısal çözümleme için iki sınır

[Guo ve arkadaşları](https://proceedings.mlr.press/v70/guo17a.html) sıcaklık ölçeklemesini güven kalibrasyonu için inceler. Tek pozitif sıcaklıkla bütün aday skorlarını ölçeklemek argmax sırasını değiştirmez: yanlış ek seçimini düzeltmez. Ayrıca doğru adayın eksikliğini veya yanlış referansı ortadan kaldırmaz. Bunu tek başına bir çözüm diye önermiyorum.

[Seçici sınıflandırma](https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html), kabul edilen örneklerde risk ile kapsamın birlikte ölçülmesini sağlar. Bizde gerçek soru, aynı risk düzeyinde daha fazla doğru tam yol kabul edip edemediğimizdir. Referans gürültüsü, belge bağımlılığı ve tekrar kullanılmış DEV nedeniyle yayındaki güvence rakamları bize taşınamaz.

Yeni A3'ün kendi tahminlerinden yeni A2 fit edilmelidir. Fit, eşik seçimi ve değerlendirme belge düzeyinde ayrılır. P150'de puanı değişmeyen birimlerde kabulün oynaması, sadece hedeflenen hata ailesini değil bütün doğru kabul kayıplarını raporlamamız gerektiğini gösterdi. Kalibrasyon desteği birkaç örnekle sınırlıysa bunu kabul artışı için yeterli kanıt saymayız. Eşik taramak yerine yeni bağlam kanıtının yararını ölçeriz.

Viterbi/CRF daha sonra denenirse ayrı bir mühendislik ayrıntısı var: bağımsız token marjinallerinin argmax'ları ortak en iyi cümle yolu değildir. P27 marjinal katkı kullandı. Yeni bir ortak yol çözücüsünü `a23/runtime.py`'ye bağlarken seçilen yol, raporlanan skor ve A2'nin gördüğü kanıt aynı model sözleşmesine ait olmalı; A2 seçilmiş fiziksel yolu değiştiremez. Sahte yüksek puanlarla bir yolu zorlamak kalibrasyonun yerini tutmaz.

## En düşük maliyetli deney sırası

1. **Tek mimari, tek veri tarifi:** önce cümle bağlamlı aday puanlayıcı. Aynı anda Transformer, CRF, çok sayıda kayıp/parametre taraması yok. Eski P21 hedefleri değişmeden kontrol karşılaştırması; P148/P149/P150 taslakları eğitim etiketi yapılmaz. Etiket iyileştirmesi istenirse ayrıca sürümlenir.
2. **Kullanıcının çalıştıracağı profil paketi:** küçük bir adım bütçesiyle süre, tepe VRAM ve aday/cümle uzunluğu dağılımı ölçülür. Tam eğitim süresi tahmin olarak raporlanır; birkaç milyon parametre varsayımıyla dakika veya bellek sözü verilmez. Bu turda böyle bir koşu başlatılmadı.
3. **Tek pilot ve eşlenmiş A2:** kaynaklar/hash/ayrımlar baştan sabitlenir. İç TRAIN belge ayrımı mimari kontrolü için kullanılır; kapalı TEST açılmaz. Önceden görülmüş DEV yalnız geliştirme/regresyon sonucudur. Yeni bağımsız iddia için ayrı değerlendirme gerekir.
4. **Rapor:** tam aday erişimi, erişilebilirken A3 seçimi, doğru/yanlış/belirsiz kabul, kaybedilen eski doğru kabuller, risk–kapsam, aile kırılımları ve gecikme. İyelik/belirtme, kişi adı/sıfat ve ancak karşı örnekleri ayrı görünür. Başarı, yalnız daha çok BPE'ye kaçmakla ilan edilmez.
5. Küçük ağ gerçekten yeni seçim kazancı verirse bunu tekrar doğrularız. Vermezse aynı düzene daha uzun eğitim basmak yerine hata/veri temsili incelenir; donmuş Türkçe kodlayıcıyla karşılaştırma sonraki ayrı seçenek olur.

Yeni kod/paket gerektiğinde BASLAT.cmd, kaynak makbuzu, süre/ilerleme ve sonuç dosyaları hazırlanıp kullanıcıya bırakılacak. Kullanıcı kısa koşuları bile kendisi çalıştırmak istiyor. Bu araştırma dosyası çalıştırılabilir deney paketi veya başarım sonucu değildir.
