# P113 — %89'luk aday alma aşamasında ne oluyor?

## Sonuç

Bu yerel 84 metin panelinde aday alma aşaması, Rust analiz süresinin yaklaşık **%89,39'unu** alıyor. Bu aşamanın **%95,74'ü**, önbellekte bulunamayan sözcükler için aday üreten sağlayıcı çağrısında geçiyor. En büyük alt kapsam arama ve arama çıktısının oluşturulması.

Bu çalışma **tanıdır; hız optimizasyonu değildir**. P111 davranışı korunmuştur. Aynı tanının ilk girişimi P112, test girişindeki eksik `search_json` modülü nedeniyle ölçüm başlamadan derlenemedi. Başarısız kayıt korundu. P113 yalnız test derleme girişini düzelterek aynı hipotezi ve ölçüm eşiklerini tamamladı.

## Aday alma aşamasındaki süre dağılımı

Altı taze tanı süreci, her birinde üç tekrar. Önce süreç içi medyan, sonra süreçler arası medyan alınmıştır. Aşağıdaki seçilmiş kapsamlar birbiriyle iç içe değildir; ayrı medyanlar yaklaşık değerlerdir.

| İş | Süre | Aday alma içindeki pay |
|---|---:|---:|
| Arama ve arama çıktısını oluşturma | 3,743 sn | %65,26 |
| Bulunan yolları yeniden oynatıp doğrulama | 0,610 sn | %10,62 |
| Fiziksel/işlevsel aday yollarını oluşturma | 0,390 sn | %6,78 |
| Arama sonucunun JSON'unu çözme | 0,364 sn | %6,35 |
| Adayı önbellek için JSON'a yazma | 0,210 sn | %3,67 |

Bu yüzdelerin paydası bütün program süresi değildir. Arama kapsamının alt çağrılar çıkarıldıktan sonraki kendi süresi, aday alma aşamasının %55,18'idir. Bu kalan süre de normalleştirme, kurallar, graf dolaşımı, sıralama, ara veri işlemleri ve ölçüm maliyetini birlikte kapsar; saf bir işlevin CPU süresi olarak okunamaz.

## Tekrar hesaplama bulgusu

Altı sürecin 18 sıcak geçişinde sayaçlar aynı:

- 8.426 aday isteği: 2.761 hazır önbellek isabeti, 0 yalnız JSON isabeti, **5.665 yeniden aday üretimi (%67,23)**.
- Aramada 179.293 ziyaret, 1.301.854 kural denemesi, 153.625 başarılı kural uygulaması ve 17.288 analiz çıktısı.
- Sıcak geçiş başında ve sonunda 604 önbellek kaydı; son yük 4.137.293 bayt / 4.194.304 bayt sınırı.
- Son durumda JSON **2,194 MiB**, hazırlanmış adaylar **1,715 MiB** yer tutuyor. Bunlar önbellek yükü sayaçlarıdır; toplam süreç RAM'i değildir.

Her sıcak geçişte 5.665 yeni kayıt eklenip kayıt sayısı aynı kaldığından toplam 5.665 kayıt çıkarıldığı hesaplanır. Bunların 3.220'si doğrudan ölçülen birinci aşamada, kalan 2.445'i kaynak akışı ve kayıt dengesiyle ikinci aşamada çıkarılır. İkinci sayı doğrudan zamanlayıcı olayı olarak ölçülmemiştir.

Bu, tekrar hesaplama ve önbellekte kayıtların sürekli yer değiştirmesini gösterir. Ancak 5.665 isteğin hepsinin daha büyük önbellekle kurtulacağını kanıtlamaz. Ayrıca 4 MiB sınırına ek olarak 1.024 kayıt sınırı vardır; geçiş sonunda 604 kayıt görmek, panelin başka anlarında 1.024 sınırına hiç dayanılmadığını kanıtlamaz.

## Ölçüm güvenilirliği ve eşitlik

İki ikili aynı derleyici, optimizasyon ve P111 lookup indeksiyle üretildi. Referansta tanı kodu derleme dışında. 33 kaynak eki geri çevrilince özgün P111 kaynaklarına birebir dönüldü.

Ölçüm öncesinde kabul koşulu, hem ilk geçişte hem sıcak geçişte eşleştirilmiş süre oranının bootstrap %95 üst sınırının 1,05'i aşmamasıydı. Altı taze süreç çifti AB/BA sırasıyla çalıştı:

| Ölçüm | Tanı / referans oranı | Eşleştirilmiş bootstrap %95 aralık |
|---|---:|---:|
| İlk 84 metin | 1,004794 | 0,993493–1,017726 |
| Tekrar 84 metin | 1,005557 | 1,002382–1,010483 |

İki koşul da geçti. Sıcak koşuda yaklaşık %0,56 ölçüm maliyeti var. Bu pratik kabul, her alt kapsamın ayrı hata sınırı veya bağımsız genel başarım kanıtı değildir; tahmini düzeltme çıkarılmadı.

2.084 metinde fiziksel ID, wire ve UTF-8 geri dönüşü; 484 tam analiz kaydı; 396 ham arama/sınır durumu; önbellek uç durumları ve beş sayaç testi geçti. 24 zaman geçişinde referans ve tanı önbellek sayaçları eşit. Kapalı TEST kullanılmadı; doğruluğun arttığı iddia edilmiyor.

114 deney dosyası ve 37 dış dosya makbuzla yeniden doğrulandı. Makbuz SHA-256: `3c82146966a87d3f4b290ac7f49a3f0f3ee2a86ff7834a48548c4c1d6c817488`.

## BPE karşısındaki durum

Aynı yerel Rust sürücüsünde 84 metnin sıcak süre medyanı: P111 referansı **6,407 sn**, BPE **0,04813 sn**. Bu görev sınırında yaklaşık 133 kat süre farkı sürüyor. Tanı ikilisi 6,462 sn sürdü; bir hız kazanımı yok.

TürkTokenizer 15.940 konum / 77.913 bayt birleşik sözcük-şablon çıktısı, BPE 18.310 ID / 73.240 bayt u32 çıktısı üretiyor. Bunlar eşit düz LLM sözlüğü veya embedding işi değildir. Yeni F1, LLM veya bağımsız doğruluk ölçümü yapılmadı. Genel BPE üstünlüğü gösterilmedi.

## Önerilen tek sonraki adım

Önbelleğin **4 → 8 MiB** sınırını, mevcut ayarla ve kod/aday/puan/ID/f32 değişikliği olmadan karşılaştırmak. 1.024 kayıt sınırı aynı kalır. Yeniden üretim sayısı, ilk ve sıcak süre, gerçek Rust working set ve private commit birlikte ölçülür.

Bu, hemen daha çok RAM kullanan sürümü benimsemek anlamına gelmez. Amaç, tekrar hesaplamanın ne kadarının kapasiteyle önlenebildiğini ve bunun bellek bedelini ölçmektir. Belirgin fayda varsa aynı işi daha küçük aday temsiliyle elde etme hipotezi anlam kazanır; yoksa arama döngüsünün içindeki işler ayrıca daraltılır. JSON'u kaldırmak, tam analiz ve genel aday API'si için ayrıca tasarım gerektirir.

## Muhalif'in bağımsız ajan incelemesi

Muhalif, 114 deney dosyasını ve 37 dış dosyayı; 24 geçişin sayaç/çıktı/önbellek eşitliğini; iç içe sürelerin muhasebesini; 23 kapsam özetini ve iki bootstrap aralığını ham verilerden yeniden doğruladı. Somut ek engel bulmadı. Bu ayrı ajan incelemesidir; bağımsız insan doğruluğu kanıtı sayılmaz.

İtirazı: “Büyük zaman aramada geçiyor, doğru. Ama aramayı hızlandırmakla aynı aramayı tekrar yapmamayı birbirine karıştırmayalım.” Önbellek kapasitesi tanısını destekliyor; JSON'u kaldırmanın tek başına hız sorununu çözeceği sonucunu desteklemiyor.

P21 kararlı sürüm, P107 araştırma temeli ve P111 bellek adayı korunuyor. Otomatik devam kapalı; P114 başlatılmadı.
