# P87 — Bağlam ve CRC32 tekrarlarının kaldırılması

P86 motorundaki özellik hesabı aynı CRC32 özelliklerini üretecek şekilde düzenlendi. Sözcük, komşular ve uzak bağlam önekleri her adayda yeniden normalize edilmiyor; bir sıralama çağrısında ortak hazırlanıyor. CRC32 önek durumu devam ettirilerek geçici birleştirilmiş metinler azaltılıyor. Kanonik yol ikinci kez ayrıştırılmıyor. Ağırlıklar, özellik sırası, f32 toplama, aday motoru, kabul kapısı ve P85 wire aynı.

## Doğrulama

5037 sentetik/gerçek özellik örneği, 466439 tam CRC özelliği eski kaynakla birebir aynı; 7 hatalı girdi durumu aynı reddi verdi. 2.084 metinde fiziksel ID/P85 wire/P84 geri açma/UTF-8 eşitliği; 484 tam aday-puan denetimi; 48 smoke ve 56 ek önbellek denetimi geçti. Bu, bağımsız kalite ölçümü değil, davranış koruma kanıtıdır.

## Aynı oturumdaki 14 yorum kıyaslaması

Üç süreç/kol, ilk + üç sıcak geçiş, dokuz sıcak örneğin ortancası. Aynı donmuş P85 basit araştırma sınıflandırıcısı; HF BPE aynı NumPy altyapısı. P86'nın tarihsel rapor süreleriyle karıştırılmamalıdır.

| Kol | Sıcak uçtan uca ms | Açılış + ilk sn | RSS MiB |
|---|---:|---:|---:|
| P86 güncel referans | 128.781 | 3.598 | 41.08 |
| P87 | 94.660 | 3.578 | 40.82 |
| HF BPE | 7.933 | 0.136 | 40.72 |

P87/P86 sıcak hız oranı 1.360. P87 süresi BPE'nin 11.933 katı; hedef tamamlanmadı. İlk iki RSS satırı yalnız native Rust, BPE satırı NumPy modeli de içeren host sürecidir; bu sütun tek başına adil toplam bellek kıyası değildir. Ayrıntılı host/native değerler benchmark JSON dosyalarında. Eşlenmiş dosya sayfaları RSS içinde; sistem toplam RAM farkı ölçülmedi.

İşletim sistemi önbelleği temizlenmedi; ilk geçiş uygulama aday önbelleği boş demektir. 84 metinlik yeni hız iddiası yapılmadı. Bütün 2.084 wire girdisi P85 ile aynı olduğundan model girdileri korunur; yeni öğrenme/kalite optimizasyonu yapılmadı.

## Yeniden üretim

Kaynak `src/engine`; arayüz `src/main.rs`, yürütücü `bin/fast.exe`. P86 ile aynı CLI argümanları. Derleme rustc 1.95.0, opt-level=3, panic=abort, tek codegen unit. `src/feature_oracle.rs` doğrudan eski ve yeni özellik kaynaklarını karşılaştırır. `scripts/run.py` pilot, davranış doğrulaması ve karşılaştırmayı seri yürütür; sonuç dosyaları üzerine yazmayı reddeder. `pre-validation-freeze.json` ölçülen kaynakları sabitler. Eski sürümler değişmedi.

Kullanıcının sürekli deney talimatıyla sonraki aşamaya devam edilir. Ara rapor kullanıcıya sunulmaz; bu dosya araştırma kaydıdır.
