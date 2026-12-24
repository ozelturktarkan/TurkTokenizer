# P79 — Rust araması ve tipli yol denetimi

## Sonuç
Kullanıcının kararı uygulandı: **4 MiB yoğun f32 ağırlıkları ve bütün hesapları değişmedi; bit paketleme veya yeniden birleştirme yapılmadı.**
**Doğruluk kontrolleri geçti, fakat bu sürüm performans iyileştirmesi olarak kabul edilmedi.** Kelime analizi medyanda %19.45 daha uzun sürdü ve %19.11 daha fazla CPU kullandı. Native süreç belleği de P78 gözlemlerinden yüksek. Kararlı yükleyici değişmedi.

DFS arama yığını, görülmüş durumlar, bütçe duruşları, bulunan analizlerin sıralanması, ham analiz/iz/kimlik üretimi ve tipli replay döngüsü Rust'a taşındı. Replay, seçilen ek dizisini kurallardan yeniden geçirerek olay dizisini doğrular.

Dallar ortak geçmişi paylaşır. Tam yerel kural kontrolünden sonra, geçmiş bağlamında sonraki/son denetimlerin kullandığı alanlar tutulur. Görülmüş durum anahtarı özgün motorunkiyle aynıdır; hash çakışması eşitlik kontrolünü atlamaz. Satır/MID/çıktı sırası ve bütçe eşitsizlikleri korundu.

## Doğruluk ve kapsam
- 537 JSON kaçış/SHA-256 kontrolü; 86 tam ham analiz.
- 288 farklı alt bütçe karşılaştırması, bunların 184'ünde duruş. Seçili 20.000 düğüm/256 aday/20 adım sınırları değişmedi; bu kontroller ayrı referans nesnesinde yapıldı.
- 242 replay yolu ve 189 eksik/geçersiz girdi kontrolü.
- 12 pilot; **2.084 mevcut regresyon belgesi, 67.594 aday çağrısı** geçti.
- 193.977 aday vektörü / 581.931 skor; 3.263.952 A2 özellik değeri / 61.584 logit eşit.
- 26.064 tam ham analiz / 758.372 ziyaret / 0 bütçe durması eşit; **70,760 tipli replay** karşılaştırması geçti.
- 121.161.329 kural denemesi ve 69.710.768 yüzey adımı dahil bütün aşama sayaçları P78 kaydıyla eşit.
- Taşınmış Python yardımcılarına geri dönüş **0**; işlem sonunda canlı geçmiş düğümü **0**.
- Aynı Rust sürecinde bütün bileşenler ısındıktan sonra 69 ham metin stres planı geçti.
- Tam sonuç, aday/puan/karar, token ID ve UTF-8 karşılaştırmaları özgün P59 referansıyla eşit. Bunlar geliştirme/regresyon verileridir; kapalı TEST açılmadı, yeni bağımsız doğruluk ölçümü yapılmadı.

## CPU ve süre: yalnızca kelime morfolojisi
64 mevcut yardımcı sözcük, her örnekte iki tur; 5 çift ölçümde çalışma sırası değiştirildi. Süreçler ısıtıldı, referans ham analiz önbelleği her kelimeden önce temizlendi. Referans, derlenmiş geçiş yardımcısını kullanan optimized_p68'dir. Eşitlik kontrolleri zamanlama dışında yapıldı.

| 128 kelime çağrısı için medyan | Python referans | Rust + Python iletişim katmanı |
|---|---:|---:|
| Geçen süre, saniye | 3.636690 | 4.343928 |
| Toplam CPU, saniye | 3.515625 | 4.187500 |

Bu örneklerde Rust geçen süreyi %19.45, toplam CPU süresini %19.11 artırdı. Geçen süre oranı **0.84×**, CPU oranı **0.84×** (referans / Rust). Rust sütunu alt süreç CPU'suna Python iletişim katmanını, boru iletişimini, JSON çözümlemeyi ve sayaçları dahil eder. Bütün örnekler performance-v1.json içindedir.

**Bu ölçüm bütün tokenizer hızını veya yükleme süresini göstermez.** A3/A2 puanlama, aday projeksiyonu ve cümle sonucu kurma zamanlamaya dahil değildir. Ağırlık temsili zaten değişmedi; bu hız oranı ağırlık optimizasyonu değildir.

## Bellek
| Rust alt süreci | MiB |
|---|---:|
| Regresyon yükleme | 7.937500 |
| Regresyon son RSS | 11.730469 |
| Regresyon tepe RSS | 12.371094 |
| Bütün sabit v1 kontrollerindeki tepe | 12.371094 |
| Regresyon son özel bellek | 7.910156 |

P78'de Rust son RSS 9,44921875 MiB, bütün kontrollerde tepe 10,0546875 MiB idi. P79 daha fazla işi bu sürece aldı. Bu ayrı koşuların bellek değerleri tek başına kontrollü bir bellek kazancı/kaybı ölçümü değildir. Çalışma kümesi kırpılmadı; 4 MiB ağırlık dosyasının tamamı yüklendi. Yeni kaynak/binary boyutu RSS ile aynı şey değildir. Salt okunur PE incelemesi exe boyutunda 106 KiB artış ve ek bcryptprimitives.dll yüklemesi gösterdi; bu DLL için eşlenen imaj boyutu 688 KiB ölçüldü. Bu değer RSS ayrıştırması değildir. Ayrıntı: reporting/BELLEK-INCELEMESI.md.

Yerel denetimi geçip geçmişe eklenen adımlardaki 21,257,548 bağlam alanının 1,728,678 tanesi geçmişlerde tutuldu (%8.13); bu bir bayt/RSS tasarruf oranı değildir. En fazla 22 canlı geçmiş düğümü, 17 bekleyen arama/replay durumu ve 281 görülmüş durum ölçüldü.

**Tam tokenizer için 10 MiB altı hedefi henüz tamamlanmadı.** Bu tabloda Python referans/doğrulayıcı, kalan aday projeksiyonu, cümle/API nesneleri yoktur. Son tam motor ölçümü P70: son 91,05078125 MiB; tepe 102,5390625 MiB. Başlangıç referansı 228,734375 MiB idi.

## Koruma ve devam
P70–P78/P69 makbuzları ve C üzerindeki 323 korunan dosya doğrulandı. P21 sözlük/kuralları, 345.127 ID, BPE, ham sınırlar, A1 sözleşmesi, A3 modeli ve A2 modeli aynı. Genel turktokenizer.load_selected değiştirilmedi. Bu binary seçili P21 yapılandırmasının deney uygulamasıdır.

Geliştirmede iki hata kaydı korundu: Rust olay listesi için tür çıkarımı düzeltmesi; alt bütçe testinin donmuş model korumasını tetiklemesi. İkincisinde koruma gevşetilmedi, ayrı düz referans Analyzer kullanıldı. Ardından v1 donduruldu ve bütün sürüm kontrolleri geçti.

Öncelik, bu kopyalama/ayırma maliyetini ayrı profilleme ile azaltmak ve önce aynı bileşen ölçümünde sınamaktır; yalnızca Rust diline taşımak hız kazancını garanti etmedi. Kaynak inceleme notları reporting/SONRAKI-PARCA.md içindedir ve ölçülmüş darboğaz iddiası değildir.

Bundan sonra kalan parça: ham analizlerden adayların parça/olay/anahtar dizilerini üretme; apostrof, birleşik kök, ad okuması ve yazım kökeni açıklamaları; tipli aday filtreleme ve önbelleği. Ardından cümle sonucu ve genel çalışma zamanı/API kalır. Yeni aday veya model değişikliği yapılmadan taşınmalı. Ağırlık paketleme önerisi kapalıdır.

Tüm yeni deney/derleme/veri/geçici dosyalar V diskindedir.
Kayıtlar: protocol-v1.json, binary-v1.json, results/*-v1.json, reporting/source-audit.json, summary.json ve release-receipt.json.
