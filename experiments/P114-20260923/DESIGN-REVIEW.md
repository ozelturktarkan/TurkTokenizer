# P114 — Ön inceleme

Kullanıcı bir sonraki tek 4→8 MiB kapasite deneyini açıkça yetkilendirdi; aramanın tekrarlanmamasını arama algoritmasının hızlanmasından ayırmamızı istedi.

## Muhalif'in itirazları ve karşılıkları

- Aynı Rust ikilisi, aynı 1.024 kayıt sınırı; yalnız mevcut byte-limit argümanı değişir. İkili SHA'ları P113 ile eşit. Derleme yok.
- P113'ün PREV bazlı indeks yolu P114'te yanlış olurdu. P111/data/lookup-index.bin açık yolu ve bilinen SHA korunuyor.
- Süre ve miss için süreç içindeki üç sıcak geçişin medyanı alınır. Her geçiş ayrıca saklanır; 8 MiB'de sıcak sayaçların hemen sabitlenmesi şart değildir.
- 8 MiB yük bütçesi gerçek RAM değildir. Rust PID working set, private commit ve süreç tepe değerleri; çift başına farklar ayrı raporlanır.
- Daha fazla kapasitenin yerel yararı, sabit 4 MiB'de sıkıştırılmış temsilin aynı yararı sağlayacağını kanıtlamaz. Çözme maliyeti ve 1.024 kayıt sınırı kalır.
- Kazanç çıkmaması genel olarak önbelleğin yararsızlığını değil, bu kapasite müdahalesinin ortak sınır altındaki sonucunu gösterir.
- Aynı kapasite/geçiş konumunda tanı ve ana süreç sayaçları karşılaştırılır; farklı sıcak geçişlerin aynı olması zorunlu tutulmaz.
- Mevcut 1.100 sözcüklük ID/1.024 kayıt çıkarma kontrolü 8 MiB için de açıkça çalıştırılır.
- İlk geçiş boş cache ile başlar fakat geçiş içinde isabetler olabilir. Miss başına ortalama arama süreleri farklı sözcük kümelerine ait olacağından algoritma hızlanması kanıtı değildir.

Muhalif'in betik ön incelemesi: runtime.exe+8388608 doğru; eski sabit 4 MiB ölçüm assert'i sızmamış; 2.084 çıktı doğrulaması 8 MiB, 484 audit karşılaştırması 4 MiB ile; profil/hafıza/hash çağrıları ana timer dışında. Bu ayrı ajan incelemesidir, gerçek koşunun veya bağımsız insan doğrulamasının yerine geçmez.

Ön kayıtlı karar: altı çiftin her birinde sıcak miss medyanı azalsın ve sıcak süre oranı bootstrap95% üst sınırı1'in altında olsun. İlk süre ayrı, bellek bedeli daima raporlanır. Tek deney sonrası incele/raporla/bekle; P115 otomatik başlatma.

Son inceleme: finish.py süre/miss medyanları, eşleştirilmiş bootstrap ve bellek farkları doğru. 8 MiB 1.100 sözcük sınır kontrolü eklendi. Altı doğrudan ebeveyn-çocuk ve birleşik arama/replay süre özdeşliği de tanı kontrolüne eklendi; P113 ham kayıtları üzerinde doğrulandı. Başlatmayı engelleyen ölçüm veya karar hatası bulunmadı.
