# P102 — JSON dizgilerinde toplu UTF8 kopyalama

P100 temelinde yalnız json.rs string parser içindeki kaçışsız dal değişti. Her Unicode scalar için chars().next()/push yerine, tırnak/backslash/kontrol karakterine kadar aynı bayt aralığı tek push_str ile kopyalanır. Bu sınırlayıcılar ASCII olduğu için geçerli UTF8 dizgesinin ortasında durulmaz. Kaçış/surrogate/hata, sayı/kapsayıcı ve JSON yazma kodu aynı; aday/rule/features/ranking/gate/runtime/numeric/f32 ağırlıkları hash-identical. Seçili P21 korunur.

P101 tanısında provider_json_parse yaklaşık48ms ilk14metin ve741ms panel tekrar ortancasıydı. İç içe zamanlar toplanmaz ve kazanç tahmini değildir. Ana çeşitli-metin maliyeti hâlâ arama genişletmesidir; bu deney, ayrıştırmada doğrudan görülen tekrar kopyalama maliyetini sınar.

7062 geçerli JSON değerinde14124 kompakt/boşluklu bayt eşitliği ve14124 roundtrip;270geçersiz JSON örneğinde P100 ile aynı hata metni doğrulandı. C0kontrolleri, geçersiz kaçış/surrogate, kesilmiş çokbaytlı metin, tekrar anahtar, sayı ve derinlik sınırı kapsandı. Serializer zaten değişmedi; bu çıktı eşitliği aynı parse değerlerini denetler. Kapasite toplamları dump çıktısına aittir, parsed String veya süreç RAM ölçümü değildir.

2084 encode-only wire/ID ve full ID/wire/kayıpsızlık/P84 açılım;484tam aday/puan/karar;48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite/tahliye ve Send+Sync geçti. Aynı donmuş sınıflandırıcı olasılıkları1e-5 içinde korundu. Kapalı TEST kullanılmadı; yeni bağımsız kalite iddiası yok.

| Kol (baseline=P100) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 46.675 | 46.531 | 1.735 |
| fast | 46.735 | 46.470 | 1.713 |
| bpe | 8.407 | 8.231 | 0.147 |

3taze süreç/kol;ilk+20sıcak;ilk3=9 ve son6=18 ölçüm ortancası. Kollar seri ve dönüşümlü, ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi.
P100/P102 sıcak hız oranı 1.001;P102/BPE süre oranı 5.646.
84metin P100 ilk/tekrar 11.007/10.925s;P102 10.875/10.637s. Tekrar hız oranı 1.027.

14metin sıcak native RSS/private: P100 39.375/11.082MiB;P102 39.332/11.023MiB.
84metin tekrar native RSS/private: P100 78.059/18.891MiB;P102 77.199/18.184MiB.
Host bellekleri ayrı JSON alanlarında. Tek bellek farkı genel RAM üstünlüğü değildir.

69eşleştirilmiş ölçümde candidate cache istatistiklerinin/payload hesaplarının tamamı eşit: True. Sayım kodu ve4MiB/1024 sınırları değiştirilmedi; parsed String kapasitesinin değişmesi mümkün olduğu için bu ayrıca kaydedildi.
84tekrarda P100 hit/miss 2761/5665;P102 2761/5665. Bütün panel wire hashleri aynı:15940konum/77913byte.

P101, kaynakları değiştirmeyen tanı deneyi olarak korunur; P102 üretim davranış referansı P100'dür. P101 iç süreler, ham süreç kontrolleri ve makbuz doğrulaması results/previous-assessment.json içindedir. Daha az konum daha az toplam byte veya daha yüksek doğruluk anlamına gelmez. Genel BPE üstünlüğü kanıtlanmadı.

Gerçek süreç bitişi completion-controller-v1 ile aynı göreve devam mesajı üretir. Teslim kanıtı ayrı events/P102-20260917.json içindedir; rapor teslimi varsaymaz. Eski heartbeat PAUSED; aynı kapsam için yeniden onay gerekmez.
Sonraki adım: Assess P102 against contemporaneous P100 on first, steady, panel and memory, including exact candidate-cache equality. Keep only useful measured changes. P101 still identifies search expansion and state/provider work as the dominant diverse-text cost; investigate one such substantial cost next while preserving candidate/rule/score/ID/f32 contracts. No overall BPE claim from reused data. Continue through completion controller.
