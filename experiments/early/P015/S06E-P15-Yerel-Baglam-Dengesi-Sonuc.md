# P15: yerel/bağlam dengesi kontrolü ve yanlış kaynak hedefleri

Yerel sözcük/yol ağırlıklarını daha güçlü sınırlama hipotezi bu deneyde reddedildi. İki düzenlileştirme kolu da önceden sabitlenen TRAIN iç kontrolünü geçemedi; tam seçici eğitimi, güven kapısı eğitimi ve yeni DEV ölçümü yapılmadı. %90+ doğru morfolojik kabul hedefi tamamlanmadı. Son canlı P14 ölçümü hâlâ 19.091/23.478 doğru kabul (%81,31), 195 kabul uyuşmazlığı ve 3 belirsiz kabuldür; P15 için yeni canlı başarı oranı yok.

Aynı çalışma sırasında kaynak veride 21 ek bağlam hatası doğrulandı; bir bozuk/yorumu belirsiz kayıt karantinaya alındı. Bu 22 değişiklik ayrı, çalıştırılabilir bir TRAIN örtüsüne ve doğrulanmış dışa aktarıma işlendi. Sürmekte olan dört kollu deneyin P14 etiketleri değiştirilmedi. Yeni etiketlerle henüz model eğitilmedi.

## Kontrollü eğitim deneyi

P14 kaynak örtüsü, P11 A1 adayları, fiziksel ek yolları ve 345.095 ID korundu. Yerel özellikler kök/yol/ham sözcük/büyük harf/son karakterler; bağlam özellikleri gözlenen komşu sözcüklerdir. Yeni anlamsal özellik, komşunun doğru etiketi veya sentaktik baş bilgisi eklenmedi.

Orijinal model 524.288 ortak hash ağırlığı kullanır. Ayrılmış modelde yerel ve bağlam için ayrı ayrı 524.288 ağırlık vardır. Bütün 938848 aday satırında iki grubun birleşimi P14 özelliklerini birebir yeniden üretti; 209791 örnekte etiketler ve aday sırası aynı kaldı. Bu kontrol veri kaymasını dışlar. Ancak ayrılmış modelin toplam parametre alanı iki kattır; olumlu fark yalnızca grupları ayırmanın nedensel kanıtı sayılamaz. Aynı toplam boyutta ortak hash alanı kontrolü ayrıca gerekir.

P13'te kullanılan belge ayrımı yeniden kullanıldı: 188902 öğrenme örneği, 20875 ulaşılabilir ve belirsiz adaylı doğrulama örneği; iç gruplar arasında tekrarlanan 14 örnek dışarıda. Bu daha önce kullanılmış geliştirme doğrulamasıdır, bağımsız TEST veya bütün sözcükler üzerinde başarı ölçümü değildir.

Her kol sıfırdan başladı. Bağlam L2=1e-6; yerel L2 çarpanları 1/4/16. En fazla 250 L-BFGS-B adımı, ftol=1e-9, gtol=1e-5. Dört optimizer da kendi yakınsama ölçütünü karşıladı. Seçim kuralı sonuçtan önce sabitlendi: split4 veya split16 hem original hem split1 toplam doğru sayısını geçmeli ve iyelik/durum alt grubunda gerilememeli.

| Kol | Doğru seçim / 20.875 | Orijinale fark | İyelik/durum doğru / 4.606 | İterasyon |
|---|---:|---:|---:|---:|
| original | 20086 | +0 | 4315 | 148 |
| split1 | 20132 | +46 | 4333 | 166 |
| split4 | 19862 | -224 | 4236 | 197 |
| split16 | 19372 | -714 | 4070 | 235 |

split4, original karşısında 81 seçimi düzeltip 305 seçimi bozdu; net -224. split16, 103 düzeltme ve 817 gerilemeyle net -714. Bu ayarlar kullanılmadı. split1 kontrolündeki +46 toplam / +18 iyelik-durum farkı ayrı bir aday hipotezdir; dondurulmuş protokolde güçlü düzenlileştirme kolu değildir ve bu turda tam modele yükseltilmedi.

## Önceden görülmüş 13 kısa bağlam

Bütün kollar için aynı mevcut A1 adayları ve fiziksel ID tanıkları kullanıldı. Bu sonuçlar iç TRAIN modellerinin önerileridir; güven kapısı eğitilmediği için doğru MORPH kabul sayısı değildir. Tanı, kol seçiminden sonra çalıştı ve seçimde kullanılmadı.

| İç model | Doğru öneri / 13 |
|---|---:|
| original | 8 |
| split1 | 8 |
| split4 | 8 |
| split16 | 9 |

Bu cümleler daha önce geliştirmede görüldü ve ajan tarafından yazıldı; bağımsız veya insan tarafından uzlaştırılmış altın test değildir.

## Kaynağın öğrettiği çelişki

TRAIN'de büyük/küçük harf birleştirilerek sayıldığında kitabı 25 kez ve yalnız belirtme, kitabın 11 kez ve yalnız ilgi, evin 35 kez ve yalnız ilgi, evi 20 kez ve yalnız üçüncü kişi iyeliği hedefi taşıyordu. Bu dağılımın bir bölümü doğal; cümleler okununca bir bölümü açıkça yanlış çıktı. Kaynak okuyucu yanlış sütun seçmiyor: yerel SOURCE-README ilk analizin hedef olduğunu açıkça belirtiyor. Aynı kaynak kendi yarı otomatik etiketlerinin doğruluğunu %95,56 olarak bildiriyor; bu P15 için ölçtüğümüz bir doğruluk değildir.

Örnek düzeltmeler:

- “şu yazarın kitabı var”: kitap + üçüncü kişi iyeliği, yalın durum. Kaynak belirtme diyordu.
- “her dinin peygamberi ve kutsal kitabı var”: aynı iyelik/yalın düzeltmesi.
- “Çalışma Kitabı sekmesi”, “bir futbol kitabı olarak”, “bir çocuk kitabı değildir”: isim tamlamasının iyelikli ögesi. Bunları belirtme hedefiyle öğretmek, bileşik/tamlama bağlamını da bozuyor.
- “evi değiştirdiler”, “Ankara Tandoğan’daki evi ... aldım”: ev + belirtme. Kaynak üçüncü kişi iyeliği diyordu.
- “Marmaris’teki evi tamamını ... yaptırdım”: bozuk/konuşma aktarımı nedeniyle tek hedef dayatılmadı; bu tam kayıt belirsiz bırakıldı.

Beş sözcük biçiminin toplam 94 TRAIN kullanımı incelendi; 21 düzeltme, 1 karantina, 72 değişmeden bırakılan kayıt. Bu seçilmiş örneklem bütün korpus hata oranı değildir. İnceleme ajan tarafından yapıldı; insan altın veri iddiası yok. Her değişiklik belge/cümle/token/ham sözcük/eski etiket/kaynak satırı/tam bağlam SHA ile bağlı. 21 yeni hedefin her birinde mevcut A1 + codec üzerinden yürütülebilir kök/ek yolu, fiziksel parça ve ID tanığı var. Genel sözcük listesiyle etiket değiştirme kuralı yok.

Çalıştırılabilir yeni veri girişi: `training_controls.architecture_p15.repaired_corpus.partition_records`. Ayrı dışa aktarım: `results_architecture_p15/repaired-train.jsonl.gz` (27512 cümle, noktalama dahil 364498 token). Orijinal kaynak ve P14 etiketleri saklanır. DEV/CALIB kayıtlarının bütünü birebir aynı kalır. Örtü bağlam veya eski etiket değişirse hata verir; aynı yüzeyi başka cümlede otomatik düzeltmez.

## Sonraki adım için somut girdi

`remaining-source-review-queue.json` içinde 617 sık biçim ve 16770 kullanım var: en az 10 gözlem, tek kaynak etiketi, aynı kök/türetimde alternatif iyelik/durum yolu. Bu yalnız inceleme sıralamasıdır. “tarafından”, “hakkında” gibi sözcüklerin bütün kullanımları aynı okumada olabilir; otomatik yanlış etiketi veya BPE gerekçesi sayılmaz.

Yeni sürümde önce bu düzeltilmiş TRAIN girişi kullanılmalı. Bilinen 22 çelişkili/belirsiz konum eski etiketleriyle eğitime geri alınmamalı. Ardından eşit toplam boyutlu ortak hash kontrolü ile split1 karşılaştırılmalı; güçlü yerel L2 ayarları tekrarlanmamalı. Seçici iyileşirse güven kapısı aynı ayrılmış CALIB protokolüyle yeniden eğitilmeli. Kalite kararı yalnız yarı otomatik kaynak uyumuna değil, bağlamı gözden geçirilmiş ek işlevi/sınırı örneklerine de dayanmalı.

## Doğrulama ve durum

8 test geçti: özellik eşdeğerliği, yerel/bağlam ayrımı, iyelik/durum alt grubu; 22 tam kaynak konumu, eski verinin korunması, değişen bağlamın reddi, başka cümlede aynı sözcüğün değişmemesi, bütün DEV/CALIB kayıtlarının aynılığı ve kapalı verinin erişilemez kalması. Bütün eğitim matrisinde ek eşdeğerlik kontrolü yapıldı. Eski P9–P14 makbuzları doğrulandı. Kaynak aktarımı hash ile sabitlendi. Kapalı TEST açılmadı.

P15 yalnız deney ağırlıkları içerir; yeni seçilmiş tokenizer/güven kapısı yok. Üretim girişi P6 ve mevcut P14 deney modeli korunuyor. Bu turda çalışma zamanında kabul edilen yanlış morfolojik ID sayısının azaldığı iddia edilmiyor.
