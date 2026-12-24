# P115 — Ölçüm öncesi Muhalif incelemesi

Kullanıcı tek derin arama tanısını yetkilendirdi. P114'ün sıcak hız kazancı belirsiz kaldığı için 4 MiB / 1.024 kayıt referansı korunuyor. Arama algoritması değişmiyor.

## Ön kayıtlı sınırlar

- Dokuz kapsam: mevcut ön filtre, seed uygunluğu, ilk durum, ziyaret edilen durumun işlenmesi, son uygunluk, tüm kural döngüsü, çocuk oluşturma+yığına ekleme, sonuç haritasına ekleme, sıralama.
- Sayaç yoğunluğunu azaltmak için stack.pop/seen/node_reuse ayrı ayrı ölçülmedi; durum ziyaretinde tek grup kullanıldı. Kural/predicate başına saat konulmadı.
- Altı eşleştirilmiş ilk/sıcak süreçte toplam ölçüm yükü sınanır; iki bootstrap üst sınırı da 1.05'i aşmamalı. Başarısızsa süre atfı geçici; aynı deneyde kapsam azaltma veya aykırı koşu çıkarma yok.
- RULE_LOOP kendi süresi yönlendirme/filtreleme/apply/kalan döngü maliyetidir; saf rules::apply olarak adlandırılmaz.
- STATE_VISIT stack.pop sonrası başlar. Bazı State/history/SeenSet/stack temizliği ve diğer ölçülmeyen işler SEARCH_API kendi süresinde kalır. Dokuz kapsam tüm aramayı eksiksiz alt işlevlere ayırmış sayılmaz.
- FOUND_INSERT çağrıları benzersiz nihai analizlerle karıştırılmaz. SEED_ALLOWED çağrısı erken bütçe kesilirse seed_entries'den az olabilir. STATE_VISIT yinelenen durumları da kapsar.
- İç içe dahil süreler toplanmaz; tam ağaç ve toplam self eşitliği doğrulanır. CHILDREN_PUSH, RULE_LOOP'un çocuğudur. Yeni doğrudan arama kapsamlarının çoğunluk paydası SEARCH_API'dir.
- Mevcut pasif ham testlere ek olarak32 küçük sorgu explicitROOT altında sınanır; normal encode önbellek denklemleri yerine ROOT→SEARCH_API şeması kullanılır. Üst limit reddi ve açık guard kalmaması kontrol edilir.
- Test derlemesi gerçek engine/lib.rs üzerinden, candidate_profile::tests:: filtresi ve unwind ile yapılır. Altı test erken return/continue/break ve checked aritmetiği sınar.
- Model/indeks, kurallar, aday/puan/ID/f32 sözleşmesi, eski makbuzlar ve kapalı TEST korunur.

## Bağımsız ajan ön incelemesi

Muhalif dört dosyadaki15eki bellekte geri alarak P113'e tam dönüşü, kalan Rust kaynaklarının byte eşitliğini doğruladı. Guard yerleşimi, aktifroot test ağacı ve çağrı sınırları için somut engel bulmadı. Bu ayrı ajan incelemesidir; gerçek derleme/koşu veya bağımsız insan doğrulamasının yerine geçmez.

Tek P115 sonrası sonuç incelenir, raporlanır ve kullanıcı beklenir. P116 otomatik başlatılmaz.

Son finish.py incelemesi: iki yük sınırı, altı çift bootstrap, arama paydası, CHILDREN_PUSH dışlama ve eski sayaç/makbuz kontrolleri doğru. Çoğunluk ölçütü yeni eklenen sekiz doğrudan arama kapsamına uygulanır; dış kapsamların SEARCH_API paydalı oranı aramanın parça payı değildir. Somut başlatma engeli bulunmadı.
