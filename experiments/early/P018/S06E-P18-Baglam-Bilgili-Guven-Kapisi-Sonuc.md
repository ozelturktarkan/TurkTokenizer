# P18: bağlam bilgisini kullanan güven kapısı

**Canlı DEV'de doğru morfolojik kabul P16'ya göre +371, kabul uyuşmazlığı +2.** Doğru kapsam %80,76 → %82,34; belirsiz kabul 3 → 3. P14'e göre +240 doğru kabul ve -13 uyuşmazlık var. P18, P14'e göre iki ölçütü birlikte iyileştiriyor; P16'nın daha düşük uyuşmazlık sayısını koruyamıyor. Bu nedenle koşulsuz “hata artırmadan iyileşme” ilan edilmiyor ve varsayılan üretim seçimi değiştirilmedi. %90+ hedefi henüz tamamlanmadı.

## Tamamlanan değişiklik

P17'nin CE ile bağlam öğrenen seçicisi iç deneyde sabit tutuldu. Güven kapısına şu gözlenebilir bilgiler eklendi: seçilen yolun yerel ve bağlamsal puan üstünlüğü; bu iki grubun aynı yolu tercih edip etmediği; aynı kökte iyelik/durum rakipleri; başka kök/POS ve türetim rakipleri; adaylar arasındaki olasılık dağılımı; doğal öğrenme verisindeki sözcük-kök desteği. Doğru etiket, doğru komşu analizi veya altın sözdizim başı özelliklere verilmedi.

Bu ek bilgiler A1 adaylarını veya seçici ağırlıklarını değiştirmedi. 32.385 doğal sözcükte ve 216 yazılmış hedef bağlamında önceki P17 CE kararı, fiziksel yol, toplam puan, olasılık, fark ve ad güvenliği çıktıları birebir korundu. Yeni kapı bu aynı kararları değerlendirir. A1=P11; kök/ek ID sayısı 345.095; BPE kotası yok.

İki yeni kapı karşılaştırıldı. `evidence`, eski ve yeni risk özelliklerini birlikte lojistik modelde öğrenir (L2=.001). `anchored_evidence`, aynı fit belgelerinde öğrenilmiş CE temel kapısının logit puanını sabit başlangıç olarak kullanır; yalnız yeni özelliklerle bir düzeltme öğrenir (L2=.01). Daha güçlü ceza, başlangıçtaki güven davranışından hareketi sınırlar. Kontrol temel kapısı P17'nin ağırlıklarını ve bütün kabul sayılarını yeniden üretti. Ek özellikler için ayrı kök etiketi veya doğal frekansları artıran yazılmış veri kullanılmadı.

## TRAIN iç seçim

P17'nin aynı 17 güven eğitimi, 17 eşik, 17 değerlendirme belgesi kullanıldı. Seçici bu 51 belgeyle eğitilmedi. Bu belgeler ve 216 bağlam geliştirmede daha önce görülmüştür; bağımsız TEST değildir. Kapı eğitiminde yalnız doğal fit belgelerinin çözülebilen hedefleri kullanıldı. Standartlaştırma da yalnız fit grubundan gelir. Eşik, aynı tek taraflı Wilson alt skor ≥.99, z=1,6448536269514722, en az 300 kabul/5 belge kuralıyla 17 eşik belgesinde seçildi. Eşit puanlar bölünmez; belirsiz hedef kabulü başarı sayılmaz.

Ölçütler ve iki aday kol sonuçtan önce `experiment-freeze.json` ile sabitlendi. Yeni kolun doğal doğru kabulü hem P17 kontrolü hem CE kapısını geçmeli; uyuşmazlık+belirsiz kabul ikisini de aşmamalı. 216 yazılmış hedefte doğru kabul düşmemeli, aykırı kabul ve sonraki yükleme bağlanma karşı örneklerindeki aykırı kabul artmamalı.

| Kapı | Doğal doğru MORPH / 10.805 | Doğal uyuşmazlık + belirsiz | Yazılmış hedefte doğru kabul / 216 | Hedefe aykırı kabul |
|---|---:|---:|---:|---:|
| P17 CE kapısı | 8426 | 58 + 2 | 104 | 8 |
| Doğrudan ek bilgiler | 8573 | 57 + 2 | 133 | 10 |
| Mevcut kapıya sınırlı düzeltme | 8491 | 54 + 2 | 130 | 8 |

P17'nin bağlam eğitimsiz kontrolü 8.463 doğru, 61 uyuşmazlık ve 2 belirsiz kabul yapıyordu. `anchored_evidence` bütün koşulları geçti ve seçildi. Doğrudan ek bilgiler kolu daha fazla doğal doğru kabul sağlasa da yazılmış hedefte aykırı kabul 8 → 10 olduğu için elendi. Seçilen kolun 216 hedefte seçici doğru sayısı 184 olarak sabit; yalnız kapı değişti.

Seçim sonrası eşlenmiş tanı: seçilen kol CE temel kapısına göre 117 doğru kabul kazandı, 52 kaybetti; 3 yanlış/belirsiz kabul ekledi, 7 kaldırdı. P17'de kaybolmuş 39 doğru kabulün 27'si geri geldi. Bu, bütün eski retleri kaldırmak veya her tekil örnekte gerilememek anlamına gelmez.

## Tam eğitim ve CALIB

İç koşullar geçince seçici tüm düzeltilmiş P16/P15 doğal TRAIN üzerinde **sıfırdan** yeniden eğitildi. P17'nin yalnız 16 eğitim kökündeki yazılmış örnekleri CE ağırlığı .02 ile kullanıldı; eşli fark kaybı yok. Doğrulama köklerindeki yazılmış cümleler ve eski 13/32 tanı eğitime katılmadı. Doğal hedefler, A1 adayları ve ID'ler değişmedi.

Tam seçici 164 adımda yakınsadı, kayıp 1.291128 → 0.021247. Doğal TRAIN frekansları yeniden çıkarıldı. Temel güven modeli ve seçilen düzeltme aynı eski 24 CALIB fit belgesinde yeniden öğrenildi; eşik diğer 17 CALIB belgesinde seçildi. İç kapı ağırlıkları tam kapıya kopyalanmadı. Tam eşik 0.8763615895901209. İç fit yardımcısından kalan bazı iç artifact scope metinlerine rağmen tam temel kapının gerçek fit belgeleri CALIB'in 24 belgesidir; `full-audit.json` belge listelerini ve iç içe temel modelin birebir eşitliğini doğrular.

DEV üzerinde kapı türü, katsayı veya eşik yeniden ayarlanmadı. Bir sonraki tabloda kaynak sözcükleri seçiciye aynen verilir. Bu tablo gerçek tokenizer tablosuyla karıştırılmamalı.

| Sözcük düzeyi DEV, 23.478 sözcük | Doğru MORPH | Uyuşmazlık | Belirsiz | BPE |
|---|---:|---:|---:|---:|
| P14 | 19094 | 193 | 3 | 4188 |
| P16 | 18963 | 177 | 3 | 4335 |
| P18 | 19329 | 180 | 3 | 3966 |

Ara ilerleme mesajında P16 sözcük düzeyi 18.963 doğruya, canlı düzeydeki 180 uyuşmazlık eşlik ettirilmişti. Bu karışık karşılaştırma düzeltildi: P16 sözcük düzeyi uyuşmazlığı **177**, canlı uyuşmazlığı **180**. Geçerli karşılaştırmalar yalnız aynı tablonun satırlarıdır.

## Gerçek tokenizer sonucu

Her model 1.985 DEV cümlesini işledi. Kaynak tokenler tek boşlukla birleştirildi; özgün boşluk düzeni bilinmiyor. P14'ün önceki sonuçları yeniden birebir üretildi. P16'nın dondurulmuş canlı kararları aynı id/token/ham sözcük/hedef ve ortak P14 kararları üzerinden hizalandı.

| Canlı DEV, 23.478 sözcük | Doğru MORPH | Uyuşmazlık | Belirsiz | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P14 | 19091 (%81,31) | 195 | 3 | 4079 |
| P16 | 18960 (%80,76) | 180 | 3 | 4225 |
| P18 | 19331 (%82,34) | 182 | 3 | 3852 |

Üç sürümde de 110 kaynak sözcük, tokenizer'ın ayrı parçalara ayırması nedeniyle doğru kabul sayılmadı. P18'de bunların 88'inde bazı alt parçalar MORPH ID taşır (P14/P16: 87). Tam sözcük BPE sütunu ile bu bölünmeler ayrı kategorilerdir. Bu ölçüm kaynak işlev yolu uyumudur; insan tarafından doğrulanmış karakter sınırı/ek ID doğruluğu değildir.

P16 → P18 canlı karşılaştırmasında 428 doğru kabul kazanıldı, 57 kaybedildi: net +371. P14 → P18 karşılaştırması 319 kazanım, 79 kayıp: net +240. Kaynak referansları değiştirilmedi.

## Güven kapısı etkisi ile seçici etkisinin ayrılması

Tam P18 seçicisi üzerinde yeni düzeltmesiz temel kapı 18813 doğru, 166 uyuşmazlık ve 3 belirsiz kabul yapıyor. Seçilen düzeltmeyle bunlar 19.329 / 180 / 3 oluyor. Aynı seçiciye yeni kapının net etkisi **+516 doğru, +14 uyuşmazlık**: 534 doğru kazanım/18 kayıp; 25 uyuşmaz/belirsiz kabul ekleme, 11 kaldırma. Bu karşılaştırma sonradan yapılan tanıdır, DEV'e göre kapı seçmek için kullanılmadı. İç değerlendirmedeki risk iyileşmesi tam DEV'e bütünüyle taşınmadı.

P16 ve P18 kapı öncesinde aynı 21.061 doğru seçime sahip: 45 seçim düzeldi, 45 seçim geriledi. A1'de doğru kaynak yolu bulunan sözcük sayısı 21.620 olarak sabit. Dolayısıyla doğal metindeki kabul artışı, toplam seçici doğruluğunda artışla karıştırılmamalı.

## Bağlam tanıları, tam P16 → tam P18

| Küme | Beklenen doğru seçim | Beklenen doğru kabul | Hedefe aykırı kabul |
|---|---:|---:|---:|
| Eski 13 bağlam | 8 → 11 | 7 → 8 | 5 → 2 |
| Eski 32 bağlam | 17 → 27 | 13 → 15 | 12 → 4 |
| Sekiz kökte 216 bağlam | 95 → 180 | 80 → 138 | 83 → 19 |

216 bağlamın 72 sonraki yükleme bağlanma karşı örneğinde aykırı kabul 24 → 3. Bunlar ajan tarafından yazılmış geliştirme tanılarıdır; doğrulama kökleri doğal TRAIN'de bulunabilir. Özellikle “çekici” gibi birden fazla sözlüksel yoruma açık cümlelerde sayı, yazılmış amaçlanan hedefle uyumu ölçer. Her uyuşmazlık kanıtlanmış dilbilimsel hata sayılmaz. Dondurulmuş beklentiler/payda değiştirilmedi ve doğal kaynak etiketleri otomatik düzeltilmedi.

## Sözcük düzeyi ile canlı çalışma arasındaki fark

`runtime-context-audit.json`, P18 için 9 doğru kabul kazanımı, 7 kaybı ve 2 ek uyuşmazlığı kaydeder. Bölünmemiş sözcüklerde 8 seçilmiş anahtar değişmiştir. Ek iki uyuşmazlık:

- “Vergi dairesi denetimiyle ilgili olay **bu ...**” cümlesinde kaynak bağlamında üç nokta tek token; runtime bağlamında üç ayrı nokta. Kaynak hedefi bu/PRON; sözcük düzeyinde bu doğru öneri reddedilirken canlı çalışma bu/DET önerisini kabul etti.
- “Ardından **'' Tatlı Hayat ''** geldi ...” cümlesinde ikili tırnak kaynakta tek token, runtime'da iki tek tırnak. Kaynak hedefi Tatlı/NOUN; sözcük düzeyinde bu öneri reddedilirken runtime Tatlı/ADJ önerisini kabul etti. Özellikle başlıktaki sözcük türü kaynak hedefidir; burada etiketin insan tarafından doğrulanmış kesinliği iddia edilmez.

Bu örneklerde gözlenen komşu konumları değişiyor. Yine de P16 → P18 sözcük düzeyi uyuşmazlığı zaten 177 → 180 olduğundan bütün risk artışı runtime farkına bağlanamaz. Hem bağlam sözleşmesi hem kapının belge grupları arasındaki risk davranışı düzeltilmelidir. Bu iki DEV cümlesine özel kural yazılmadı.

## Kalan sınır ve sonraki uygulama

P18 sözcük düzeyi hata ayrımı: A1'de kaynak hedefi eksik 1678 (kabul 43); hedef varken yanlış seçim 559 (kabul 137); doğru seçildiği hâlde ret 1732; kaynak belirsiz 180 (kabul 3). Önceki P16'da 2.098 doğru öneri reddediliyordu; bu sayı 1.732'ye indi. Ancak kapı öncesi doğru kapsam hâlâ %89,71 olduğundan yalnız kapıyı gevşeterek %90 doğru kabul mümkün değil.

Sonraki sürümün ilk işi, eğitim matrisi, iç değerlendirme, CALIB ve gerçek runtime için **tek bağlam hazırlama işlevi** kullanmak olmalı. Noktalama/alıntı/bileşik kaynak tokenlerin nasıl bölündüğü bir kez tanımlanmalı; kaynak hedefi yalnız tam hizalanan sözcüğe verilmeli, bölünmüş parçaların üzerine aynı hedef kopyalanmamalı. Girdi byte'ları ve offset'ler korunmalı. Bu sözleşmeyle seçici ve kapı birlikte yeniden eğitilmeli; kapı kabulü CALIB ve iç değerlendirmede de gerçek runtime yolu üzerinden ölçülmeli. Koddaki mevcut yararlı tokenizer davranışını iki DEV cümlesine göre değiştirmek doğru bir deney olmaz.

Aynı yeni deneyde doğru kabul ve risk koşulları sonuçtan önce sabitlenmeli; yeni özellik/eşik seçimi DEV'e göre yapılmamalı. Yeni bağlamlara uyumu ve riskin belge grupları arasında değişmesini TRAIN iç belge kontrolleriyle izlemek gerekir. Ardından A1'de eksik hedefleri ve kök/türetim rakiplerini, kaynak kalitesini inceleyerek ayrı geliştirmek gerekir. 1.678 eksik kaynak yolu doğrudan 1.678 yanlış fiziksel bölümleme veya otomatik etiket düzeltme listesi değildir.

## Doğrulama ve kullanım

Dört test; 32.385 + 216 kararda birebir değişmezlik; üç yakınsayan iç güven eğitimi; 164 adım tam seçici; tam temel ve düzeltme kapısı eğitimi; 101 çeşitli metinde runtime kontrolleri; P14 ve P18'in 1.985'er cümlesinde gerçek decode, byte, offset ve span kontrolleri tamamlandı. BPE'ye reddedilen analizden morfolojik ID sızıntısı yok; kabul edilen her yorumun doğru olduğu anlamına gelmez. Bütün 345.095 ID aynı, P6 seçili giriş hâlâ yükleniyor. P9–P17 makbuzları doğrulandı. Kapalı TEST açılmadı.

Çalıştırılabilir deney: `s06e_p18.Tokenizer`. Tam model `results_architecture_p18/native-trained/model`, kapı `results_architecture_p18/admission-model.json`. Varsayılan üretim seçimi P6 olarak kalır. P18'in tam modeli, kontrolleri ve raporu inceleme için korunur; P16'ya karşı hata-artırmama koşulu geçmediği için otomatik yükseltme yok.
