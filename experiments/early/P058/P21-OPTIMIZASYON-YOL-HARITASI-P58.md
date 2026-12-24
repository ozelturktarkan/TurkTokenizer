# P58 — Optimizasyon önerilerinin değerlendirilmesi ve yol haritası

11 Eylül 2026. Kapsam: kullanıcının `Optimize önerileri.txt` dosyasındaki altı öneri grubunu mevcut kod ve P56/P57 sonuçlarıyla karşılaştırmak. Dosyadaki talimatlar uygulanacak emir olarak alınmadı. Bu çalışmada inceleme ve küçük bir profil ölçümü yapıldı; optimizasyon uygulanmadı, model eğitilmedi, seçili paket değiştirilmedi.

**Önerim: önce aynı morfolojik çıktıyı daha az işlemle üreten bir çalışma katmanı; ardından morfoloji bilgisinin hangi görevde ek değer sağladığını sınayan sınırlı bir deney.** Rust/C++ ve sıkıştırılmış sözlük, ölçümün gerekçelendirdiği sonraki adımlar. Morph-BPE ve sık sözcükleri yeni tekil ID'lere dönüştürme ise ayrı temsil araştırması; P21 bakım işi değil.

Burada dört farklı kazanım var: daha hızlı çözümleme, daha az RAM, daha kısa model girdisi ve daha doğru/yararlı dilsel bilgi. Birindeki iyileşme diğerlerini kendiliğinden sağlamaz. Çıktısı aynı olan bir hız optimizasyonundan doğruluk artışı beklemiyoruz; amacı mevcut bilgiyi daha ucuza üretmek.

## 1. Önerileri değerlendirirken kullandığım gerçek başlangıç

| Ölçüm | Mevcut bulgu | Karara etkisi |
|---|---|---|
| P21 yükleme | Yaklaşık 8,5 sn | Örnek yeniden kullanımı önemli; ancak aşağıdaki ilk kodlama maliyetini açıklamıyor. |
| İlk karşılaşma, 14 metin | P21 54,23 sn; standart byte-BPE 0,01035 sn | Yükleme ayrı ölçüldü. Bu yalnız açılış sorunu değil. |
| Isınmış tekrar, toplam 28 çağrı | P21 3,2289 sn; standart BPE 0,0124 sn | Önbellek mevcut ve yararlı; buna rağmen bu ölçümde yaklaşık 260 kat uygulama maliyeti farkı var. |
| İşlem sonrası bellek | P21 yaklaşık 598 MiB; BPE 26,4 MiB | Bütün alt süreçleri kapsayan çalışma kümesi anlık ölçümü; tepe veya yalnız sözlük belleği değil. |
| Aynı 84 metnin token sayısı | P21 33.173; BPE 18.310; küçük BPE 33.970 | P21, standart BPE'den %81,17 uzun; kendi küçük BPE'sinden yalnız yaklaşık %2,35 kısa. |
| P56 duygu macro-F1 | P21 %80,75; BPE %79,08; küçük BPE %80,33 | P21−BPE farkı yaklaşık +1,66 puan; %95 aralık [-2,56; +5,89]. Güvenilir üstünlük gösterilmedi. |
| P57 ek kanal | BPE+morfoloji %80,75; BPE+küçük BPE %82,17 | Morfoloji−BPE +1,67 puan, aralık [-1,62; +5,05]. Küçük BPE ek kanalı da kesin kazanan değil. |

Kaynaklar: [P56 raporu](../P056/P21-BPE-KARSILASTIRMA-P56.md), [P57 raporu](../P057/P21-BPE-MORFOLOJI-EK-KANAL-P57.md). P56 hız ölçümleri dağıtılan uygulamalara aittir: P21 alt süreç iletişimi de içerir. Farkı yalnız programlama diline bağlayamayız. İlk geçiş 14, ısınmış toplam 28 çağrıdır; toplamları doğrudan birbirine bölüp bir optimizasyon kazancı sayamayız.

P56/P57, küçük bir duygu sınıflandırma görevi ve sparse lojistik model kullandı. Bunlar morfolojik doğruluk veya LLM zekâ artışı ölçümleri değildir. P57'de kullanılan 400 yorum P56'dan beri görülmüştür; artık geliştirme karşılaştırmasıdır. Güven aralığının sıfırı kapsaması yöntemlerin eşdeğer olduğunu da kanıtlamaz.

P55'in 84 metninde kayıpsız geri dönüş sağlanması, kök–ek seçiminin hatasız olduğu anlamına gelmez. AI taslak referanslarındaki uyuşmazlıkları bağımsız insan gold ölçümü gibi kullanamayız. Bu nedenle dosyadaki “hatasız” ifadesini benimsemiyorum.

## 2. P58'de yaptığım küçük profil: sorun nerede?

Ölçümden önce seçilen, zaten görülmüş üç P55 metni kullanıldı: 1 (kod/URL), 3 (sıradan Türkçe), 7 (sohbet). Kurulmuş P54 paketinin gerçek, kilit doğrulamalı P21 motoru doğrudan profillendi. Yalnız IPC bekleyen üst süreç profillenmedi. Önce yükleme, sonra üç metnin ilk geçişi, ardından aynı üç metnin tekrarı yapıldı.

Yükleme ayrı ve profilsiz yaklaşık 7,77 sn; profiler açıkken ilk geçiş yaklaşık 31,09 sn, tekrar yaklaşık 0,99 sn. **Bunlar yeni hız başarımı veya P56'nın yerine geçen ölçümler değildir.** Üç metin temsilî bir dağılım değildir; profiler ek yük getirir ve bu çalışmada dış API iletişimi yoktur. Python belgeleri de profiler'ın kıyaslama için kullanılmaması gerektiğini belirtir. [Python 3.11 profil belgesi](https://docs.python.org/3.11/library/profile.html)

| Aşama / işlem | Profilde görülen | Çıkarım |
|---|---:|---|
| İlk geçiş: ham aday araması | 29,96 sn; encode çağrı ağacının yaklaşık %96,4'ü | İlk kez görülen sözcüklerin maliyeti esas olarak bu bölümde. Aşağıdaki manifest ve geçiş süreleri bunun içindedir. |
| İlk geçiş: `_transition` zinciri | Üst yönteme 1.266.046 çağrı; yaklaşık 16,00 sn | Aynı geçişin revizyon katmanlarından geçmesi ve çok sayıdaki kural denemesi somut çalışma alanı. |
| İlk geçiş: `manifest()` | 268 çağrı; yaklaşık 5,11 sn, %16,4 | Yeni sözcük başına değişmeyen kayıtların/dosya özetlerinin tekrar hazırlanması gereksiz iş adayı. |
| Tekrar: fiziksel/işlevsel aday hazırlama | Yaklaşık 0,547 sn, %55,3 | Ham arama önbellekte olsa da yol oluşturma, kopyalama ve geçişleri yeniden doğrulama sürüyor. |
| Tekrar: A3 seçimi | Yaklaşık 0,366 sn, %37,0 | Tekrar metinlerde bağlamsal özellik hazırlama daha görünür oluyor. |

Tablodaki süreler **iç içe çağrı süreleridir; toplanmaz.** Yüzdelerin paydası ilgili geçişteki encode çağrısının kümülatif süresidir. İlk geçişte 340 aday isteğinden sonra ham analiz önbelleğinde 268 kayıt vardı. İkinci geçişte kayıt sayısı değişmedi; özellik önbellekleri de isabet aldı. Dolayısıyla “önbellek yok” teşhisi yanlış.

Altı çağrının tamamında eski P56 ID listesi birebir korundu ve UTF-8 geri dönüşü doğrulandı. Hem çalışma alanında hem kurulu pakette 166 kilitli dosya doğrulandı. P56/P57 makbuzları ve seçili sürüm değişmedi.

Ölçüm dosyaları: profil özeti (yerel kayıt), ilk geçiş (yerel kayıt), tekrar (yerel kayıt), çalıştırılan betik (yerel kayıt). Protokol işlem başlamadan yazıldı; `.prof` kayıtları aynı sonuç dizininde saklandı.

## 3. Mantıklı öneriler: uygularsak ne elde ederiz?

| Öneri | Kararım | Beklenen kazanım | Sınır / maliyet |
|---|---|---|---|
| Önce profil çıkar | Yapıldı; sonraki deneyi belirliyor | Yanlış bölümü optimize etmekten kaçınırız. | Üç metinlik tanı; kapasite testi değil. |
| Sabit manifest bilgisini örnek başına bir kez hesapla | İlk küçük deney | İlk kez görülen sözcüklerde tekrar özetleme maliyetini azaltır. | Yükleme sırasındaki kilit/model doğrulaması korunmalı; yalnız sabit ve doğrulanmış durum yeniden kullanılmalı. |
| Tam aday sonucunu güvenli önbelleğe al | İkinci küçük deney | Tekrar sözcüklerde yol hazırlama ve typed doğrulama tekrarlarını azaltır. | Son analiz değil, bağlamdan bağımsız bütün adaylar saklanır. Sınırlı kapasite, ham yazım ve sözleşme kimliği gerekir. |
| Sürekli çalışan tokenizer örneği | Pakette zaten var | Her istekte yaklaşık 8,5 sn yüklemeyi tekrar ödemeyiz. | Her metinde yeniden `load_selected()` çağrılırsa avantaj kaybolur. Yeni hız buluşu olarak sayılmaz. |
| Sürüm bağlı tam metin / veri kümesi önhesabı | Çevrimdışı kullanım için mantıklı; P56/P57'de kısmen yapıldı | Aynı eğitim metinlerini her epoch/deneyde yeniden çözmeyiz. | İlk hesap bedeli, disk ve yeni metin maliyeti kalır. Veri/test izolasyonu korunur. |
| Sadece ID isteyen çağrıda gereksiz tanı çıktısını hazırlamama | Düşük öncelikli, profil sonrası | Kopya listeler, JSON ve span raporu maliyeti azalabilir. | A3/A2'nin kullandığı dilsel alanlar silinmez. Profil ilk sorunun son çıktı hazırlama olmadığını gösteriyor. |
| Sıkıştırılmış indeks, tamsayı tablolar, paylaşılan sabit kayıtlar | Bellek dağılımı ölçüldükten sonra | Python nesnelerinin RAM yükünü ve bazı yükleme maliyetlerini azaltabilir. | 598 MiB'nin ne kadarının hangi nesnelerde olduğu henüz ölçülmedi. ID eşlemesi ve sıralama aynı kalmalı. |
| Trie/DAWG ve mmap | İhtiyaca göre küçük karşılaştırma | Özellikle sabit anahtarların kompakt saklanması ve dosya verisinin süreçler arasında paylaşılması mümkün. | Bütün morfoloji işlemini O(1) yapmaz. Rastgele disk erişimi gecikmeyi artırabilir. |
| Rust/C++/Cython | Tek bir sıcak bölüm için koşullu | Aynı kuralları yürütmenin Python çağrı/nesne yükünü azaltabilir. | Bütün motoru baştan yazmak pahalı. Arama sayısını kendiliğinden düşürmez; bağlama bağlı seçim aynı kalmalı. |
| Toplu API / az sayıda işçi süreç | Çevrimdışı veri hazırlamada koşullu | İletişim maliyeti azalabilir; toplam iş hacmi/saniye artabilir. | Tek istek gecikmesi aynı oranda düşmez. Windows işçileri ayrı Python açar; RAM ölçülmeden işçi sayısı büyütülmez. |
| Hata ayrımı ve gerçek örnekler | Mevcut kayıtlarla mantıklı | Morfolojinin yaradığı/zarar verdiği durumları ve fazla tokenın hangi türlerden geldiğini ayırırız. | Örnekler saklı gerçek çıktılardan seçilir. Aynı değerlendirmede yeni hipotez üretildiği açıkça yazılır. |

MARISA belgelerindeki yüksek sıkıştırma oranı **dize verisi ile Python sözlüğü karşılaştırmasına** aittir; bütün P21 sürecinin 20–30 MiB olacağını söylemez. Mmap için de arama gecikmesi uyarısı bulunuyor. [MARISA açıklaması](https://marisa-trie.readthedocs.io/en/latest/), [mmap belgesi](https://marisa-trie.readthedocs.io/en/latest/tutorial.html#memory-mapped-i-o)

Windows/Python 3.11'de `fork` ile kopyala-yaz paylaşımı önerisi bu ortama doğrudan uygulanamaz; multiprocessing burada `spawn` kullanır. Özel paylaşılan bellek veya mmap başka bir tasarımdır. [Python süreç başlatma belgesi](https://docs.python.org/3.11/library/multiprocessing.html#contexts-and-start-methods)

### Önbellekte kritik ayrım

`ham sözcük → bütün doğrulanmış adaylar` saklanabilir; A3 aynı adayları her gerçek bağlamda yeniden puanlar, A2 o seçime yeniden karar verir. Örneğin aynı yüzeyin farklı cümlelerde farklı çözümü olabilir. Bu nedenle dosyadaki `sözcük → nihai ID listesi` veya `sözcük → A3 puanı` önbelleği doğrudan uygulanamaz.

Mevcut kodda ham analiz önbelleği `surface_search_p11.py` içinde; descriptor ve hash önbellekleri `path_ranker_p21.py` içinde. Buna karşılık `surface_candidates_p21.py` adayları tekrar kuruyor, `typed_candidates_p21.py` yeniden doğruluyor. Yeni önbelleğin hedefi bu ayrım olmalı.

Aday önbelleğinin anahtarı ham yazım + sabit aday/temsil sözleşmesidir; büyük harf veya kesme işareti kaybedilmez. Sonuçlar değiştirilemez tutulmalı veya çağıran tarafa güvenli kopya verilmelidir. Negatif sonuçlarda da `search_complete` gibi alanlar korunur. Mevcut sınırsız ham analiz sözlüğü için kapasite sınırı, uzun çalışan süreçte bellek büyümesini sınırlamak açısından ayrıca değerlidir; gerçek iş yükünde isabet oranını düşürebilir.

Tam sonuç saklanacaksa anahtar bütün ham metin/bağlam + tokenizer, A3, A2 ve seçenek kimliklerini kapsar. Hash anahtarı kullanıldığında ham içerik eşleşmesi de doğrulanır. “100 bin sözcük bütün metnin %90'ını çözer” gibi oranlar bu projede ölçülmüş değil.

### Sayısal kazancı nasıl dürüstçe tahmin edeceğiz?

Bir bölüm toplam sürenin `f` payını alıyorsa ve o bölüm `s` kat hızlanırsa, diğer maliyetler aynı kaldığında toplam hızlanma `1 / ((1-f) + f/s)` olur.

- Bu küçük profilde manifest yükü yaklaşık %16,4. Bu maliyetin tümü kaybolsa bile yalnız bu değişimin tavanı yaklaşık **1,20 kat**; “10–50 kat” değil.
- Tekrar geçişinde bütün aday hazırlama maliyeti yaklaşık %55,3. Bunun tamamının ücretsiz olduğunu varsayan gerçekçi olmayan üst sınır yaklaşık **2,24 kat**. Güvenli önbelleğin arama/kopyalama maliyeti ve önbellek kaçırmaları nedeniyle gerçek kazanç daha düşük olabilir.
- İlk geçişte geçiş zinciri yaklaşık %51,5. Yalnız bu bölümün 10 kat hızlanması, aynı dağılım varsayımıyla toplamda yaklaşık **1,86 kat** eder; bütün motoru 10 kat hızlandırmış olmayız.

Bunlar **profildeki paylardan türetilen örnek sınırlar**, üretim tahmini veya uygulanmış kazanç değildir. İlk ve tekrar geçişlerindeki paylar farklıdır; bu sayılar çarpılarak tek bir vaat üretilmez. Asıl öncesi/sonrası ölçüm profiler kapalıyken yapılır.

## 4. Faydalı olabilecek ama ayrı deney isteyen öneriler

| Öneri | Ne elde edebiliriz? | Önkoşul / karar |
|---|---|---|
| BPE ana dizi + morfoloji ek kanalı | Ana dizi kısa kalırken kök/ek bilgisi ayrı özellik olur. | P57'de zaten denendi. Dizi uzamıyor fakat canlı P21 maliyeti sürüyor; duygu görevinde güvenilir ek yarar gösterilmedi. Aynı deneyi yeniden adlandırıp tekrar yapmayalım. |
| BPE + küçük BPE ek kanalı | P21 çözümlemesi olmadan iki parçalama ölçeğini kullanabiliriz. | P57'de umut verici nokta tahmini var; görülmüş 400 yorumda kazanan ilan etmeyelim. Ucuz karşılaştırıcı olarak tutulmalı. |
| Yalnız seçilen metinlerde morfoloji çalıştır | Bütün metinleri P21'den geçirmek yerine ortalama çalışma miktarı azalabilir. | Byte-BPE'de UNK yok. TRAIN sıklığı veya BPE parça sayısı gibi ucuz sinyaller kullanılabilir. A3'e gerçek cümle bağlamı verilmeli; tek sözcük cümleymiş gibi çözülmemeli. |
| Morfoloji bilgisini öğrenci modele damıtma | Başarılı olursa canlı kullanımda P21 motorunu kaldırıp öğrenilmiş bilgiden yararlanabiliriz. | Önce bilginin faydasını gösterelim. Öğrenci, BPE'yi kullanan modeldir; BPE birleştirme algoritması kendiliğinden dilbilgisi öğrenmez. P21 hataları güvenilir insan etiketleri gibi aktarılmaz. |
| BPE sözlük büyüklüğü / ek kanal sadeleştirmesi | Dizi uzunluğu, parametre ve görev yararı arasında daha uygun denge bulunabilir. | Geniş bir tarama yerine önceden sınırlanmış az sayıda karşılaştırma. TRAIN içinde film gruplu doğrulama; görülmüş 400 yorumda puan kovalamama. |
| Morph-BPE: morfem dizilerini yeniden birleştirme | Modelin gördüğü dizi kısalabilir. Açılım tablosuyla alttaki morfem zinciri geri kazanılabilir. | Yeni dış ID/sözlük ve tüketici modeli gerekir. P21'in 345.127 ID sözleşmesine sessizce eklenmez. İlk morfolojik analiz bedelini de kaldırmaz. |
| Sık sözcükleri tek token olarak saklama | Yeni bir temsil tasarımında daha kısa dizi ve bazı durumlarda daha az analiz. | Yeni ID verip bağlamsal analizi atlamak kalite/temsil değişikliğidir. Aynı sözcüğün adaylarını önceden hazırlamak ise yukarıdaki güvenli önbellek yaklaşımıdır; ikisi karıştırılmaz. |

Seçici çağrı için kaba maliyet hesabı `BPE maliyeti + yönlendirici maliyeti + çağrılan metinlerin P21 maliyeti` olmalı. Çağrılan metinler daha zor/uzunsa, çağrı oranını ortalama süreyle çarpmak yanıltabilir. P21 sürekli yüklüyse çağrı sayısını azaltmak RAM'i aynı oranda azaltmaz. Asenkron yürütme veya çevrimdışı hesaplama da toplam işi yok etmez; ne zaman ödendiğini değiştirir.

Üretken dil modeli hedefi için ayrıca bir mimari konu var: P21 A3 sağ ve sol bağlam kullanıyor. Tam metni görerek seçilen tokenlarla soldan sağa üretimin eğitim/çalışma tutarlılığı ayrıca ele alınmalı. Rust, cache veya daha kısa dizi bu konuyu çözmez. P56/P57 bir Transformer veya otoregresif model deneyi değildir.

## 5. Doğrudan benimsemeyeceğim iddialar

| Dosyadaki iddia / yöntem | Sorun | Doğru yaklaşım |
|---|---|---|
| “54 sn büyük olasılıkla açılış/deserialization” | P56 yüklemeyi ayrı ölçtü; P58 de ilk sözcüklerin arama yükünü gösterdi. | Açılış, yeni metin, aynı metin tekrarı ayrı izlenir. |
| “Cache eklemek kesin 20–50 kat kazandırır” | Cache zaten var; hit oranı ve hangi katmanın saklandığı belirleyici. | Güvenli cache katmanı ve boyutu ölçülür. |
| “Trie/FST her şeyi O(1), tüm RAM 20–30 MiB” | Anahtar uzunluğu, aday üretimi, model ve nesneler yok sayılıyor. | Anahtar indeksi ile morfolojik durum araması ayrı ölçülür; toplam süreç RAM'i doğrulanır. |
| “Rust'a geçince 54 sn → 0,05 sn” | Ölçülmemiş bin katlık vaat; algoritmanın yaptığı işi de hesaba katmıyor. | Tek sıcak bileşenin eşdeğer prototipi ve profilsiz uçtan uca ölçüm. |
| “Dilbilgisi metadata'sını sil” | Seçici/güven kapısı/işlevsel ID anlamı bu alanlara bağlı. | Yalnız kullanılmayan tanı kopyalarını ayır; karar için gereken bilgiyi tut. |
| “%81 fazla token, üç kat toplam Transformer maliyeti demek” | P56'da Transformer yok. Yoğun dikkat terimi için karesel ilişki, bütün model maliyeti değildir. Toplam token oranının karesi de belge bazlı maliyet hesabı değildir. | Gerçek tüketicide uzunluk dağılımı, truncation/padding, bellek ve süre ölçülür. |
| “Fazla token doğrudan yanlış parçalama” | Boşluk, büyük harf/yüzey varyantı, sıfır yüzeyli ek ve bilinçli morfem ayrıntısı da sayılıyor. | ROOT/AFFIX/BPE/layout katkısını mevcut ID akışlarından ayrıştır. |
| “UNK olan sözcüğü P21'e gönder” | Kullanılan byte-BPE tam byte alfabesine sahip; bu anlamda UNK üretmiyor. | TRAIN'e göre nadirlik, parçalanma ve görev ihtiyacı gibi gözlenebilir sinyaller. |
| “Bütün 2.000 yorumda değerlendirme yap” | 1.600'ü eğitim verisi; test gibi saymak sızıntı olur. | Ayrımlar korunur. Yeni bağımsız sonuç için önceden ayrılmış yeni değerlendirme. |
| “Bootstrap yapılmamış; p=0,42 / p<0,001 ekleyin” | Film-kümeli eşli bootstrap zaten yapıldı. Dosyadaki p-değerleri hesaplanmış sonuç değil. | Mevcut puan farkları ve aralıkları raporlanır; örnek p-değerleri kullanılmaz. P21−küçük BPE aralığı da P56 kayıtlarında mevcut. |
| “Cohen's d yaklaşık 0,2; fark ihmal edilebilir” | Bu sayı hesaplanmamış; üç hash tohumu bağımsız metin örneklemi değil. Belirsizlik eşdeğerlik kanıtı değil. | Eşli görev farkı ve film birimleriyle belirsizlik; pratik yarar kullanım maliyetiyle birlikte yorumlanır. |
| “10–30 seed veya beşli CV sorunu çözer” | Daha çok tohum bağımsız veri sağlamaz. Bütün 2.000 metni katlara bölmek geçmiş EVAL'in bağımsızlığını geri getirmez. | Gerekirse yalnız TRAIN içinde gruplu CV; son karar için ayrı veri. |
| “Focal loss / padding ayarı / greedy decoding / seq2seq ONNX” | Güncel deney dengeli, sparse lojistik model; P21 de seq2seq değil. | Mevcut bileşende gerçek karşılığı olan darboğaza odaklanılır. Nicemleme A3 puanını değiştirirse ayrı A3/A2 deneyidir. |
| “Beam, Viterbi, aday sayısı sınırı ile hızlandır” | Arama sınırları zaten var; yeni budama/arama düzeni adayları, sıralamayı ve kabulü değiştirebilir. | P21 performans bakımı olarak uygulanmaz. Ayrı mimari hipotez ve kayıt gerekir. |
| “Normalize ederek belleği/diziyi küçült” | Ham yazım, özel ad seçimi ve kayıpsız geri dönüş bozulabilir. | Ham metin korunur; indeksleme için kullanılan dönüşüm ile yayımlanan metin ayrılır. |
| “Yan kanal BPE hızı ve RAM'iyle aynı olur” | Canlı metinde P21 hâlâ çalışır. | Ön hesap / seçici çağrı / damıtma maliyetleri ayrı ve uçtan uca ölçülür. |
| “P21 üretimde imkânsız” | Tek bir pilot her kullanım biçimini dışlamaz. | Genel amaçlı ana tokenizer olarak ek maliyetini bu görevde gerekçelendiremedik; çevrimdışı dilsel analiz değeri ayrıca sınanabilir. |

Dosyadaki örnek hata tabloları, donanım bilgileri, model dosya adları ve maliyet ağırlıkları gerçek deney kayıtları değildir. Bunları rapora sonuç olarak taşımayacağız. Özellikle “gösteremediklerimizden P21'de tek token” örneği mevcut çıktı ölçümü değil. Eski P56 raporunu yeniden adlandırmak/değiştirmek yerine bu yeni kayıt oluşturuldu.

Altı grubun kısa değerlendirmesi: Gemini 3.6/3.8'deki kompakt veri yapısı ve yerel dilde çekirdek fikirleri koşullu olarak değerli, kazanç vaatleri dayanaksız. Next-N2.5-Pro'nun profil, ucuz kontrol ve koşullu damıtma sıralaması daha kullanılabilir; UNK ve istatistik ayrıntıları düzeltilmeli. GLM/Sonnet'in açılış ve önbellek yokluğu varsayımları mevcut koda uymuyor. Nemotron'un gerçek örnek ve maliyet raporlaması önerisi yararlı; örnek p-değerleri ve varsayımsal çıktılar kullanılmamalı.

## 6. Önerdiğim uygulama sırası

### Adım 1 — Küçük, çıktısı eşdeğer çalışma katmanı deneyi

İlk aday **manifest tekrarını kaldırmak**. İkinci aday **bütün doğrulanmış aday sonucuna sınırlı önbellek**. Bunlar önce ayrı kollarda, sonra yalnız ikisi de işe yararsa birlikte ölçülmeli. Böylece kazancın ve bir hatanın nereden geldiği görülebilir.

P21 referansı ve kilitli dosyaları yerinde değiştirmeden, ayrı bir deney katmanı oluşturulur. Aday kümesi, fiziksel yol, sıra/eşitlik çözümü, A3 puanları, A2 kararı ve ham sınırlar korunur. Manifest için yüklemedeki doğrulama kaldırılmaz; sabit nesne durumu bir kez hesaplanır ve mutasyon engellenir. Yeni katmana ait kimlik/makbuz kaydedilir; P21 kilidi yeniden üretilmez.

**Elde edeceğimiz:** değişmeyen çözümleme sonucunun daha düşük maliyetle üretilebildiğini gösteren ilk somut sonuç. Doğruluk veya token sayısı artışı hedeflenmez. Manifest kazancı sınırlı fakat kapsamı dar; aday cache'i özellikle tekrar sözcüklerde yararlı olabilir.

**Doğrulama:** saklı 84 metin ve 2.000 yorum artık regresyon girdileridir. ID ve ham UTF-8 eşitliği; bağlamı değişen aynı sözcüklerde ayrı seçim; büyük harf/kesme/bileşik/kod/URL sınırları; cache dolması/boşalması ve yeniden yükleme. Karar içeriği de karşılaştırılır; yalnız son metnin geri gelmesi yeterli değildir. Tekrarlı büyük veri üzerinde belleğin kararlı düzeye gelip gelmediği ölçülür. Eski kapalı TEST açılmaz.

### Adım 2 — İlk kez görülen sözcüklerin maliyetini ve RAM'i azalt

Adım 1'in ardından ayrı bir bellek ölçümüyle sözlük/codec indeksleri, kayıt nesneleri, modeller ve önbellekler ayrıştırılır. Profildeki milyonlarca geçiş için, **aynı arama sırası ve aynı denemeleri** daha ucuza yürüten tek bir bileşen prototipi seçilir. Yeni dil kuralı veya budama eklenmez.

Önce ortak sabit kayıtların tekrar saklanması ve derlenmiş indeks maliyeti ölçülür. Sonuç gerektiriyorsa yalnız sıcak geçiş bölümünün Cython/Rust/C++ eşdeğeri denenir. Aday sırası ve arama bütçesine bağlı davranış korunmadan “aynı algoritma” denmez. Kayan nokta toplama sırası değişirse A3/A2 sınır kararları ayrıca denetlenir; hız adına toleransla karar değişikliği saklanmaz.

**Elde edeceğimiz:** cache'e girmemiş sözcüklerde daha iyi süre ve ölçülmüş RAM azalması. “50 MiB” veya “100 kat” hedefi bu aşamada garanti değil. Native taşımanın kazancı bakım/dağıtım maliyetini karşılamıyorsa genişletmeyiz.

### Adım 3 — Morfoloji bilgisinin ne işe yaradığını daralt

Mevcut P57 tahminlerinden, BPE'nin doğru/morfoloji kolunun yanlış ve bunun tersi olan durumlar çıkarılır. Gerçek token akışında ROOT/AFFIX/BPE/layout maliyeti ayrıştırılır. Ardından **yalnız iki yeni sade ek kanal** önceden belirlenebilir: kök+tür ve ek işlevleri. Mevcut tam kanal, yalnız BPE ve BPE+küçük BPE kontrol olarak tutulur. Bu bir P21 yeniden eğitim işi değildir; yalnız tüketici karşılaştırmasıdır.

**Elde edeceğimiz:** katkının kökten mi ek işlevinden mi, yoksa yalnız farklı parçalama ölçeğinden mi geldiğine ilişkin daha iyi geliştirme kanıtı. Pozitif fark garantisi yok. Duygu pilotunda fayda bulunmazsa aynı 400 yoruma tekrar tekrar özellik eklemek yerine bu görev için pahalı morfolojiyi zorlamayız.

Morfoloji ağırlıklı başka bir görev değerlendirilecekse, görevi ve referansını baştan seçeriz; AI çıktısını doğru etiket kabul etmeyiz. Kullanıcının kök+ek doğruluğu hedefiyle duygu sınıflandırma başarımını birbirinin yerine koymayız.

### Adım 4 — Yalnız değer gösteren kullanım için maliyeti taşı veya kaldır

Çevrimdışı kullanımda sürüm bağlı önhesap; canlı kullanımda ucuz yönlendiriciyle seçici çağrı; yeterli öğretici fayda bulunursa öğrenci modele damıtma. Üçü aynı anda başlatılmaz. İlk tercih, kullanımın gerçekten ihtiyaç duyduğu seçenek olur.

**Elde edeceğimiz:** önhesapta tekrar maliyetinden kaçınma; seçici çağrıda ortalama P21 iş yükünü azaltma; başarılı damıtmada canlı P21 gereksinimini kaldırma. Bunlar farklı kazanımlardır. Seçici çağrı/öğrenci tüketici modeli, eksik veya hatalı morfoloji bilgisiyle nasıl davranacağını eğitimde de görmelidir.

### Adım 5 — Sabit kararın tek bağımsız doğrulaması ve paket kararı

Deney seçenekleri ve ölçütler sabitlendikten sonra, eğitim/geliştirme ile örtüşmeyen değerlendirme yapılır. Metin/film gibi gruplar ayrılır; örnek sayısı sabit “1.000 yeter” kuralıyla değil görmek istediğimiz farkın belirsizliğine göre seçilir. Kaynak aşamasını yeniden bürokratik engel haline getirmeyiz.

Sıradan Türkçe, sohbet, teknik metin, özel ad/marka, yabancı sözcük, kod/URL ve bileşikler aynı toplam içinde kaybolmaz. Morfolojik kabul kapsamı ve kabul edilenlerin doğruluğu ayrı; kayıpsız geri dönüş ayrı; görev başarımı ayrı raporlanır. Zaman için açılış, yeni metin ve tekrar; yeterli sayıda örnekle p50/p95 ve toplam iş hacmi; RAM için bütün süreç ağacı ve tepe değer kullanılır. Üç veya on dört metinden güvenilir p99 sonucu çıkarılmaz.

**Elde edeceğimiz:** hangi paket/kullanım yolunun hangi maliyetle fayda sağladığını söyleyebileceğimiz bir karar. %90 kabul kotası, %10 zorunlu BPE tavanı veya görülmüş geliştirme puanını geçene kadar sonsuz deneme yok.

Morph-BPE ve yeni bütün-sözcük ID'leri bu beş adımın önkoşulu değildir. Dizi uzunluğu tüketici modelinde hâlâ temel engelse ayrı bir temsil sürümü olarak ele alınır; P21 referansı korunur.

## 7. Bu turdaki teslim ve devam sınırı

Tamamlananlar: altı öneri grubunun ayıklanması, P56/P57 ve kaynak koduyla kontrolü, değişmeyen kurulu motorun üç metinde profillenmesi, altı ID/UTF-8 eşitlik kontrolü ve yol haritası. Optimizasyon/eğitim/dağıtım uygulanmadı.

**Önerilen ilk uygulama:** ayrı bir çalışma katmanında manifest tekrarını kaldıran küçük karşılaştırma; ardından bağlamdan bağımsız tam aday önbelleği. A1 aday kapsamını veya dil kurallarını genişletme döngüsü yeniden açılmayacak. Çıktı eşitliği korunamayan bir değişiklik performans düzeltmesi diye sunulmayacak.

İncelenen dosya: `V:\TurkTokenizer\reviewer-A\Yeni klasör\Optimize önerileri.txt`.
SHA-256: `e6eed17b05c4298004564586a385c91185caa93e0f6cbc9337462015f1abe6b2`.
