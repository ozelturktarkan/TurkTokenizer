# P112 — Ölçüm öncesi eleştirel inceleme

Kullanıcı tek P112 aday alma tanısını yetkilendirdi; otomatik devam kapalıdır.
Ayrı Muhalif ajanı aynı model düzeyinde salt okunur tasarım ve kod incelemesi yapmıştır; bu bağımsız insan doğrulaması değildir.

## Uygulanan itirazlar

- %89 saf CPU veya yalnız arama demek değildir: phase1 duvar saati aralığı cache/provider/JSON işlerini kapsar.
- Hazır-cache miss, serializedJSONhit olabilir. Üç yol ayrı sayıldı ve JSON-only/oversize örnekleri doğrulama betiğine eklendi.
- İç içe inclusive süreler toplanmaz. Self süre yalnız doğrudan çocuk toplamını çıkarır; checked arithmetic ve sabit32frameyığın kullanılır. Aynı label tekrarında depthtoken ile LIFO korunur.
- Her kural/predicate başına saat yok; mevcut arama iş sayaçları Stats çıkışında bir kez alınır. Scope başına heap/textkopyası yok.
- SEARCH_API/REPLAY_API JSON çıktı üretimini içerir; record/çıktı/Stats alt kapsamları ayrıca ölçülür. Kalan self süre saftekalgoritma değildir.
- Altı taze çift, ilk/sıcak ayrı; her iki pairedbootstrap üst95%sınır<=1.05. Başarısızsa süre atfı geçici, sayaç/çıktı eşitlikleri geçerli.
- cache_insertions/cache_evictions sadecephase1serializedadmission; phase2preparedadmissionevictionlar dahil değildir.
- Kaynak ekleri birebir geri çevrilince P111'e dönülür; eski makbuzlar korunur. P111indeksi aynıSHA ile iki kolda kullanılır.

Muhalif'in ilk kod incelemesi: somut compile/borrow/RAII engeli yok; RefCell borrow spanboyunca tutulmuyor, guard !Send, scope izole, rootphase2öncesikapanıyor. Audit[0]/[9]attempt/pass kullanımı kaynakla doğrulandı.
Sonuç: Tanı deneyini sınamak uygundur; optimizasyon, doğruluk artışı veya BPEgenelüstünlüğü vaat edilmez.

## P113 — Aynı tanının derleme düzeltmesi
P112 test girişinde json.rs dolaylı search_json modülü unutuldu; ölçüme geçilmeden derleme başarısız. Başarısız kayıt korundu. P113 aynı testleri gerçek engine/lib.rs üzerinden --test ile derler. Runtime ölçüm kodu, hipotez, eşikler ve model değişmedi. Ayrı yeni optimizasyon değildir. Muhalif finish/protokol incelemesinde ek engel bulmadı; inceleme gerçek derleme yerine sayılmadı.

Muhalif ek kontrolü: tam lib.rs test derlemesi mevcut P86 çevre isteyen testleri de içerir. Çalıştırma filtresi candidate_profile::tests:: ile yalnız beş yeni tanı testi seçilir; tam kaynak modül ağı derlenir, unwind korunur.
