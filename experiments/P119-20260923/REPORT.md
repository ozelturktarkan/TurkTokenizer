# P119 — Durum geçişlerinde sabit alan adlarını paylaşma
**Mühendislik PASS. İlk ve sıcak süre için birlikte yerel kazanç koşulu: True.**
P118 tanısında en büyük ölçülen aşama TRANSITION idi; örneklem toplamı payı yaklaşık32%, tüm programın payı değil. Bu değişiklik o aşamadaki anahtar kopyalarını hedefler; aşamanın tamamını açıklamaz.
## Müdahale
Yalnız rule_transition içindeki alan yazımları ve fs başlangıçları yeni helpera gider. Alan adı &'static str olduğunda yeni kaydın anahtarı Cow::Borrowed; değer sahipli Val olarak aynen üretilir. Mevcut anahtar güncellenince Cow türü korunur, yalnız ilk eşleşmenin değeri değişir. Sıra, yinelenen anahtarlar, bütün değerler ve bayt serileştirmesi aynı. Başka bileşenlerin public ps/put işlevleri değişmedi. Ek interning tablosu veya cevap cache'i yok.
Derleyici bayrağı kapalı referans eski put/ps/fs ifadelerini kullanır. İki ana kolda lookup_index+suffix_plan+allowed_rules açık, rule_sample/profiler/audit/oracle kapalı. Tek ana fark transition_keys. Etki sonraki Out/State kopyaları ve yıkımlara da yayılabilir; yalnız TRANSITION alt-süresine kazanç atfedilmedi.
## Altı eşleştirilmiş süreç
84yeniden kullanılan gelişim metni,ilk+3sıcakgeçiş;6taze AB/BA çift,3taze BPE. Cache4MiB/1024; aynıRPC. OS cache temizlenmedi, hiçbir çift atılmadı. Hash/stats/PIDbellek zamanın dışında.
| Kol | İlk sn | Tekrar sn | Açılış+init+ilk sn | Son WS MiB | Son private MiB |
|---|---:|---:|---:|---:|---:|
| baseline | 6.75627 | 6.27185 | 7.90351 | 75.635 | 18.986 |
| candidate | 6.46299 | 5.91518 | 7.59843 | 76.008 | 19.225 |
| bpe | 0.04877 | 0.04757 | 0.44351 | 7.223 | 4.430 |

Geometrik aday/referans oranları: {"first": {"paired_ratios": [0.959592717221195, 0.9204373174147644, 0.9416701042985548, 0.9828963533635126, 1.0009620076536587, 0.9390450113582298], "geometric_mean_ratio": 0.9570440889853415, "bootstrap95": [0.9367891144204783, 0.9800591067683403], "local_gain": true}, "warm": {"paired_ratios": [0.9495712894177822, 0.9851527830366388, 0.9381986845175958, 0.9734881432079833, 0.9438667000294553, 0.9511194327407766], "geometric_mean_ratio": 0.9567542384274574, "bootstrap95": [0.9443801419454841, 0.9705051817928065], "local_gain": true}, "ready_init_first": {"paired_ratios": [0.9669441831300261, 0.9310180617307519, 0.9478216641569599, 0.9853470248080111, 1.0005637813970398, 0.945703268734892], "geometric_mean_ratio": 0.962599954346459, "bootstrap95": [0.9446240639390029, 0.982298405235001], "local_gain": true}}.
50.000 eşleştirilmiş bootstrap seed1192026. İlk ve sıcak için üst95<1 birlikte gerekli; koşul geçmezse belirsiz veya kısmi sonucu birleşik kazanç sayma. Eski P118 tanı zamanları hız referansı olarak kullanılmadı; yeniden araçsız baseline ölçüldü.
## Gerçek iş ve bellek
Ayrı tanı sürecinde sıcak geçiş başına: {"put_calls": 1174460, "new_keys": 1108320, "replacements": 66140, "initializer_calls": 23435, "initializer_fields": 40275, "oracle_checks": 0, "direct_key_copy_bytes_avoided": 7548260}.
new_keys+initializer_fields eski yolda her biri bir yeni anahtar String'i üretirdi; bu sayılar doğrudan kaldırılan kopya noktalarıdır. Sonraki clone tasarrufu sayılmadı. direct_key_copy_bytes_avoided bu noktaların mantıksal UTF8bayt toplamıdır; tepe veya kalıcıRAM tasarrufu değildir, allocator metaverisi içermez.
Eşleştirilmiş son native sayaç farkı medyanı: {"rss_mib": 0.31640625, "peak_rss_mib": 0.16796875, "private_commit_mib": 0.005859375, "peak_private_commit_mib": 0.12109375, "page_faults": -1516.0}. Python dış sürücü; yalnızRustPIDölçüldü. Exe: {"baseline": 1393152, "candidate": 1395200, "profile": 1411584, "baseline_profile": 1409024, "oracle": 1400320, "suffix_oracle": 1393152}.
## Kalite ve sözleşme
2084ID/wire/UTF8/unfuse,484tam audit,396raw/bütçe,cachekenarları,mask/listoracle ve 48 suffixoracle vakası geçti.24ana cache/filter eşitliği ve4tanı geçişinde eski çalışma sayaçları birebir.
Ayrı gerçek2084metin oracle'ı her değiştirilmiş alan yazımı/başlangıcını eski owned-key işleviyle karşılaştırdı: [6864853, 6534243, 330610, 135162, 234995, 7000015, 44481107]. Bunlar performans verisi değildir.
Birim testleri eksik/mevcutOwned/mevcutBorrowed/duplicatefirst, bütünValtürleri,Unicode,aynıCtxbaytları,Eq/Hash ve kopya bağımsızlığını kapsar.
Aday,kurallar,sıra,bütçe,skor,ID,f32 ve temsil aynı; kalite korunumu bu eşitlik ve kaynak kapsamına dayanır. Yeni bağımsız F1/morfoloji başarısı iddiası yok. Kapalı TEST açılmadı.
TT15940konum/77913wirebayt,BPE18310düzID/73240u32bayt eşitLLMişi değildir. BPEgenel üstünlüğü doğrulanmadı. P21kararlıvarsayılanı değiştirilmedi. Bu sonucun Muhalif incelemesi ardından kullanıcıya rapor ver; otomatikP120yok.
