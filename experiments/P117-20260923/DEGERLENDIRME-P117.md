# P117 — Arama içinde izinli kural listeleri

## Karar

**Aynı deneyde yeniden ölçülen P116'ya göre ilk geçiş süresi %1,24, tekrar süresi %2,70 azaldı.** Ön kayıtlı ilk ve sıcak kazanım koşulları birlikte geçti. Bu, aynı geliştirme metinlerindeki yerel mühendislik kazanımıdır; genel BPE üstünlüğü veya yeni doğruluk sonucu değildir.

P116'nın sabit ek planı iki kolda da açık tutuldu. Yeni müdahale, bir hedef sözcüğün araması içinde aynı sınıfa ait izinli kuralları tekrar hazırlamamak. Önbellek 4 MiB / 1.024 kayıt olarak kaldı; hedefler arasında yeni cevap veya liste saklanmıyor.

## Süreler

Altı taze süreç çifti, dönüşümlü AB/BA. Her süreç aynı 84 metni ilk kez ve üç tekrar geçişinde işledi. Tabloda süreç medyanları; karar hesabında eşleştirilmiş geometrik oranlar kullanıldı.

| Ölçüm | P116 referansı, bu deneyde | P117 |
|---|---:|---:|
| İlk 84 metin | 7,093 sn | 7,023 sn |
| Tekrar 84 metin | 6,668 sn | 6,494 sn |
| Açılış + init + ilk geçiş | 8,248 sn | 8,185 sn |

Önceki P116 deneyindeki mutlak süreler bu tablonun referansı değildir. Zaman içinde çalışma koşulları değişebilir; yeni müdahale aynı deneydeki eşleştirilmiş kollarla karşılaştırıldı.

50.000 eşleştirilmiş bootstrap örneği, sabit seed 1172026:

| Ölçüm | Aday/referans geometrik oranı | %95 aralık | Süre azalması |
|---|---:|---:|---:|
| İlk | 0,987558 | 0,978807–0,995143 | %1,24 |
| Tekrar | 0,973027 | 0,966406–0,980721 | %2,70 |
| Açılış + init + ilk | 0,989313 | 0,980360–0,996318 | %1,07 |

İlk süre azalmasının aralığı yaklaşık %0,49–%2,12; sıcak azalmanınki %1,93–%3,36. İlk geçişte altı çiftin beşi, sıcak geçişte altısının tamamı daha kısa. Bütün çiftler korundu; anlamlı sonuç aramak için ek koşu veya aykırı değer elemesi yapılmadı. OS önbelleği temizlenmedi. İlk panel kendi içindeki sözcük tekrarlarından yararlanabilir.

Ek taze süreçlerde tek “evlerimizden” çağrısının medyanı 4,449 → 4,356 ms oldu. Bu küçük tek-sözcük ölçümü betimleyicidir; ayrı bir genellenebilir ilk-kullanım başarısı olarak sunulmuyor.

## Ne değişti?

Her arama 26 sınıf ve bilinmeyen sınıf için boş alanlarla başlıyor. Dinamik sınıf seçimi ve PROPN/quote/NoQuote kontrolü eskisi gibi çalışıyor. Bir sınıfa gerçekten ilk erişimde, donmuş by_class ve mids sırasından izinli çift listesi hazırlanıyor. Aynı aramada sonraki ziyaretler bu listeyi kullanıyor; arama bittiğinde listeler bırakılıyor.

Kural/ek sırası ve tekrarlar korunuyor. Mantıksal skipped sayacı, gerçekten ziyaret edilen ve özel isim kontrolünden geçen her sınıfta reddedilen mid adedi kadar artırılıyor. Eski suffix_oracle derlemesinde özgün döngü ve elenen kuralları sınama sırası korunuyor.

Sıcak 84 metnin ayrı tanı koşusunda:

| İş | Adet |
|---|---:|
| Hedefe özgü arama planı | 5.642 |
| İlk erişimde kurulan sınıf listesi | 128.725 |
| Sınıf listesi kullanımı | 765.230 |
| Liste hazırlanırken taranan kural satırı | 3.735.299 |
| Üretilen izinli çift | 162.142 |
| Gerçek kural denemesi | 1.301.854 |
| Mantıksal atlanan mid | 27.056.068 |

Son iki sayı eski sürümle aynı. 27 milyon sayısı mantıksal muhasebedir; makine kodu/perf-counter analizi yapılmadığından bunu 27 milyon fiziksel CPU dalı, talimat veya dal hatası diye yorumlamıyoruz. Derleyici eski döngüyü de sadeleştirmiş olabilir. Ölçülen kazanım bütün müdahalenin yerel toplam süre etkisidir.

## Bellek ve hazırlama bedeli

- Yeni planın ana derlemedeki hesaplanan yığın alanı: **880 bayt**.
- Sıcak 84 metinde bir aramada tutulan listelerin en yüksek kapasite toplamı: **2.976 bayt**.
- 2.084 metinde aynı üst değer 3.264 bayt; ilave ham sınır vakalarıyla 3.744 bayt. Bunlar allocator üst yükü veya yeniden tahsis anındaki toplam tepe değildir.
- Çalıştırılabilir dosya: **+3.072 bayt / 3 KiB**.
- P116'nın 58.784 baytlık sabit ek planı iki kolda da aynı; P117'nin yeni bedeli olarak tekrar sayılmadı.

Altı çiftte son Rust WS farklarının medyanı **+0,551 MiB**, özel ayrılmış bellek farklarının medyanı **+0,375 MiB**. Farklar bazı çiftlerde ters yönde ve oynak; RAM tasarrufu iddiası yok. Grupların ayrı medyanları WS 75,590 → 75,527 MiB ve private 18,936 → 18,736 MiB; bunların farkı, eşleştirilmiş farkların medyanıyla aynı istatistik değildir.

Tanıda liste kurma aralığı yaklaşık 32,28 ms; bu aradaki tanı muhasebesi de dahil, saf kurucu zamanı değil. Liste erişimi ve son bırakma ayrıca izole edilmedi. Kurma/erişim/bırakma işlemleri birincil ölçümlerin içinde; tanı araçları ise birincil derlemelerde kapalı.

## Eşitlik

2.084 metinde ID/wire/UTF-8/geri açma; 484 tam analiz ve P116 analiz özeti eşleşti. 396 ham arama/bütçe ve önbellek sınırı/temizleme/çıkarma testleri geçti.

Gerçek 2.084 metinde kurulan **902.102 sınıf listesinin** çift sırası, çoğulluğu ve atlanan mid adedi bağımsız eski döngüyle aynıydı. İlave ham vakalarla 905.008 liste denetlendi. Değişmeyen eski maske referansıyla gerçek metinlerde 34.726.392 satır karşılaştırması da geçti.

258 sentetik maskede 26 sınıf, all-true/all-false, bilinmeyen ve boş sınıf, yeniden kullanım/yeni hedef sıfırlaması, yinelenen rid/mid ve boş mid dizileri kontrol edildi. Beş yeni liste testi, dört mevcut suffix testi ve altı profiler testi geçti.

Eski suffix_oracle yolu 48 ham arama/bütçe vakasında 32.953 elenmiş adımı özgün sırada ayrıca sınadı. Bu eski yol tek başına yeni listenin kanıtı sayılmadı; yeni yoldaki ayrı liste oracle'ı ve çıktı eşitliği birlikte kullanıldı.

24 ana geçişte önbellek ve eleme sayaçları iki kol ve P116 arasında aynı. Ayrı tanı çiftinin dört geçişinde bütün iş sayaçları P116 ile aynı; sekiz süre ağacı tutarlı. Kapalı TEST kullanılmadı. Kural, aday, bütçe, skor, ID ve f32 sözleşmesi korundu.

147 deney dosyası ve 183 dış dosya doğrulandı. Makbuz SHA-256: ff3681da961bc9c3b2bb816c1d028fcfa0823ae1a349011bb4d7c0b5e910fcf5.

Muhalif bu dosyaların tamamını ve freeze kaydını ayrıca doğruladı; altı çiftin üç bootstrap hesabını bağımsız yeniden üretti. 48 TürkTokenizer ve 12 BPE geçişi, 24 tarihsel önbellek/eleme karşılaştırması, sekiz tanı ağacı, dört P116 iş-sayacı eşitliği, 12 yeni sayaç alanı ve suffix-oracle kayıtları incelemeden geçti. İlk/sıcak yerel kazanım ve RAM tasarrufu yok hükmünü destekledi. Bu, aynı yerel verinin ayrı ajan denetimidir; yeni bağımsız veri kümesi veya insan morfoloji değerlendirmesi değildir.

## Kalan maliyet ve BPE

Ayrı tanı çiftinde kural döngüsü 2,340 → 2,261 sn; bütün arama 3,882 → 3,795 sn. Bunlar tek çiftin betimleyici değerleridir. Aday tanısında ek liste sayaçları vardır; yeni profil yükü kabulü veya bu alt süreler için güven aralığı yapılmadı. Kural döngüsü saf kural uygulama süresi değildir.

Aynı deneyde BPE tekrar medyanı 0,05239 sn, P117 6,494 sn: yerel arayüzde yaklaşık 124 kat süre farkı devam ediyor. TürkTokenizer'ın 15.940 birleşik sözcük/şablon konumu ile BPE'nin 18.310 düz ID'si eşit düz LLM sözlüğü/embedding işi değildir. Genel BPE üstünlüğü, yeni bağımsız morfoloji doğruluğu veya F1 artışı gösterilmedi.

Bir sonraki öneri, kural uygulamasının içindeki geçiş, yüzey oluşturma ve bağlam/koşul kontrolü maliyetlerini düşük oranlı örneklemeyle ayırmak. Her 1,3 milyon denemeye çok sayıda zamanlayıcı koymak ölçümü bozabilir; yeni tanının ek yükü ayrıca sınırlanmalı. Örnekleme yöntemi ve yorum sınırları çalışma başlamadan sabitlenmeli; baskın alt işlev varsayılmamalı.

Muhalif'in bu öneriye koşulları: rules::apply başka replay/command yollarında da kullanıldığı için yalnız search bağlamı örneklenmeli. Seçilen çağrının bütün alt aşamaları aynı seçim bayrağını kullanmalı; erken reddedilen çağrıların sonraki aşama katkısı sıfır olarak hesaba katılmalı. Sabit her N'inci çağrı kural sırasıyla hizalanabilir; ön kayıtlı seed ve süreçler arasında önceden belirlenmiş ayrı örnekler tercih edilmeli. Payda örneklenmiş apply toplamı olmalı; örnek süreleri bütün RULE_LOOP'a eklenip sahte ağaç eşitliği kurulmamalı. Genel ölçüm yükünün düşük olması küçük aşamaların tek tek hatasız ölçüldüğü anlamına gelmez; örnek sayısı ve süreçler arası tutarlılık raporlanmalı.

Bu sonraki tanı henüz uygulanmadı. P117 yerel geliştirme adayı olarak korunuyor; P21 seçimi ve P107/P111 konumları değişmedi. P118 başlatılmadı; otomatik devam kapalı.
