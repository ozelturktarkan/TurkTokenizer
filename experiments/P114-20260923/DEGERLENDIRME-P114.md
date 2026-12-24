# P114 — Daha az arama yapmak ile aramayı hızlandırmak

## Karar

**4 → 8 MiB önbellek müdahalesi tekrar hesaplamayı azalttı; birincil sıcak hız kazanımı doğrulanmadı.** Önceden belirlenmiş kabul koşulu geçmedi. Daha büyük önbelleği yeni varsayılan olarak benimsemiyoruz.

Arama algoritması değiştirilmedi. İki kolda aynı P113 referans Rust ikilisi, aynı P111 lookup indeksi, aynı model ve aynı 1.024 kayıt sınırı kullanıldı. Değişen tek değer mevcut önbellek bayt bütçesi argümanıydı. İlk/sıcak sonuçları ve bellek bedeli ayrı tutuldu.

## 84 metin paneli

Altı taze süreç çifti, dönüşümlü 4/8 ve 8/4 sırası. Her süreçte ilk geçiş ve üç tekrar; sıcak özet önce süreç içinde medyan alınarak hesaplandı.

| Ölçüm | 4 MiB | 8 MiB |
|---|---:|---:|
| İlk 84 metin, süre medyanı | 6,973 sn | 6,747 sn |
| Tekrar 84 metin, süre medyanı | 6,362 sn | 6,198 sn |
| Tekrar geçişinde yeniden aday üretimi | 5.665 | 5.266 |
| Hazır aday önbelleği isabeti | 2.761 | 3.160 |
| Geçiş sonundaki kayıt sayısı | 604 | 1.024 |
| Geçiş sonundaki kayıtlı yük | 3,946 MiB | 7,239 MiB |

Altı çiftte de 8.426 isteğin yeniden hesaplanan bölümü **399 istek, yani %7,04** azaldı. Bu sayılar bağımsız süreçlerde ve ayrı tanı süreçlerinde doğrulandı. Ancak 8 MiB kolunda bile 5.266 istekte yeniden aday üretimi gerekiyor.

8 MiB kolu geçiş sonunda 1.024 kayıt tavanına ulaşıyor; 797.841 bayt bütçe kullanılmamış durumda. Bu son durum kayıt sınırının etkin olduğunu gösterir. Panelin bütün anlarında bayt sınırının etkisiz olduğunu veya kayıt sınırını artırmanın ne kazandıracağını kanıtlamaz.

## Hız sonucunun belirsizliği

Karar için kol medyanlarının oranı değil, aynı çiftteki süreçlerin oranlarından geometrik ortalama ve 50.000 eşleştirilmiş bootstrap örneği kullanıldı. Seed: 1142026. Bunlar altı yerel çifte ait aralıklardır; bağımsız genel başarım kanıtı değildir.

| Ölçüm | 8 / 4 MiB süre oranı | Bootstrap %95 aralığı | Ön kayıtlı sınıf |
|---|---:|---:|---|
| Sıcak geçiş — birincil | 0,982831 | 0,945999–1,032390 | Belirsiz |
| İlk geçiş | 0,938948 | 0,860186–0,989784 | Yerel iyileşme |
| Hazır olma + init + ilk geçiş | 0,947676 | 0,877991–0,991956 | Yerel iyileşme |

Sıcak süre için nokta tahmini yaklaşık %1,72 azalma; aralık yaklaşık %5,40 azalmadan %3,24 artışa uzanıyor. Bu nedenle hız kazancı güvenilir biçimde doğrulanmadı. İlk geçiş sonuçları olumlu; ancak önceden birincil belirlenen sıcak kararın yerine geçirilmedi.

Çift 3'te zamanlar belirgin dalgalandı: 8 MiB tekrarları yaklaşık 6,156 / 8,233 / 8,393 sn; ardından 4 MiB ilk geçişi 8,851 sn, tekrarları 8,925 / 7,515 / 6,315 sn. Dalgalanma Rust'ın iç duvar saati ölçümlerinde de görülüyor. Nedeni bu kayıtlardan kanıtlanamıyor; Python sürücüsüne veya belirli bir işletim sistemi nedenine atfedilmedi. Koşu sonradan çıkarılmadı, kabul eşiği değiştirilmedi, uygun sonuç gelene kadar yeniden ölçüm yapılmadı.

İlk geçiş boş aday önbelleğiyle başlar fakat metinler işlenirken önbellek isabetleri oluşabilir. İşletim sistemi dosya önbelleği temizlenmedi; bu ölçüm diskten tamamen soğuk açılış deneyi değildir.

## Gerçek bellek bedeli

Üçüncü tekrar sonunda, her çift için 8−4 farkı alındı; sonra bu altı farkın medyanı hesaplandı:

| Native Rust sayacı | Eşleştirilmiş fark medyanı |
|---|---:|
| Working set / yerleşik bellek | **+3,861 MiB** |
| Private commit / özel ayrılmış bellek | **+3,984 MiB** |
| Süreç tepe working set | **+3,975 MiB** |
| Süreç tepe private commit | **+3,990 MiB** |

8 MiB, gerçek RAM tüketimi değil önbellekte tutulan yükün sınırıdır. Son kayıtlı yük farkı 3,293 MiB; süreç RAM farkları ayrıca ölçüldü. Tek tek kol medyanlarının farkı ile eşleştirilmiş farkların medyanı aynı hesap değildir. Python dış sürücünün belleği Rust PID sayaçlarına dahil edilmedi. Burada dosya/sayfa bazlı bellek muhasebesi tekrarlanmadı.

## Azalan işin doğrulanması

Ana hız ölçümünden ayrı üçer tanı sürecinde, sıcak iş sayaçlarının süreç medyanları:

| İş | 4 MiB | 8 MiB |
|---|---:|---:|
| Arama ziyaretleri | 179.293 | 169.750 |
| Kural denemeleri | 1.301.854 | 1.243.195 |
| Başarılı kural uygulamaları | 153.625 | 145.976 |
| Yeniden üretilen analiz çıktıları | 17.288 | 16.036 |
| Yeniden oynatma kural denemeleri | 41.947 | 40.166 |

Bu, daha az iş yapıldığını gösterir. İki kapasitede yeniden hesaplanan sözcük kümeleri değiştiği için süreyi miss sayısına bölerek aynı aramanın hızlandığı sonucuna varamayız. Aynı arama kodu çalışmaktadır.

4 MiB'de sıcak geçiş başına doğrudan sayılan ilk aşama çıkarma sayısı 3.220; ekleme ve başlangıç/son kayıt dengesinden hesaplanan toplam 5.665, ikinci aşama çıkarma sayısı 2.445. 8 MiB'de ilk aşama 5.266, hesaplanan toplam 5.266, ikinci aşama sıfır. İkinci aşama sayıları doğrudan olay sayacı değil, kaynak akışıyla desteklenen kayıt dengesi çıkarımıdır.

## Eşitlik ve koruma

- 8 MiB adayında 2.084 dokümanın fiziksel ID, wire, UTF-8 geri dönüşü ve geri açması donmuş referanslarla eşleşti.
- 484 tam analiz kaydı aynı ikilinin 4 MiB koluyla eşleşti; analiz akış özeti P113 ile aynı.
- 8 MiB uç durum/bağlam/temizleme kontrolleri ve 1.100 sözcükle 1.024 kayıt sınırı doğrulandı.
- 48 ana TürkTokenizer geçişinde aynı çıktı ve doğru bütçe; ayrı 24 tanı geçişinde tam süre ağacı ve önbellek muhasebesi kontrol edildi.
- BPE ayrıca üç taze süreçte ölçüldü; ID ve geri dönüşü donmuş BPE32k ile eşleşti.
- 61 deney dosyası ve 85 dış dosya makbuzla yeniden doğrulandı. SHA-256: `ca2661bb34692873b77b96d4a1bf3c0edcf83681976bb62998acb688d25bb516`.

Kapalı TEST açılmadı. Yeni sınıflandırıcı/F1/LLM veya bağımsız morfolojik doğruluk iddiası yok.

## BPE ve sonraki yön

Aynı yerel Rust sürücüsündeki BPE sıcak medyanı **0,04937 sn**. 4 MiB TürkTokenizer 6,362 sn, 8 MiB TürkTokenizer 6,198 sn. BPE karşısındaki süre farkı sürüyor. TürkTokenizer'ın birleşik sözcük/şablon çıktısı ile BPE'nin düz ID çıktısı eşit LLM sözlüğü/embedding işi değildir; genel üstünlük gösterilmedi.

Bu deneyden otomatik olarak daha fazla RAM veya daha yüksek kayıt sınırına geçmiyoruz. **Önerilen sonraki tek tanı: 4 MiB referansta aramanın içindeki işi bir kademe daha ayırmak.** Düğüm/durum yönetimi, kural döngüsü ve çocuk durumların oluşturulması gibi kapsamlar; aynı arama işi ve çıktı eşitliği korunarak, ölçüm yükü yeniden sınanarak ölçülebilir. Mevcut veriler henüz belirli bir kural veya ayırıcı satırını darboğaz ilan etmeye yetmiyor.

## Muhalif'in bağımsız ajan incelemesi

Muhalif, 61 deney dosyası ve 85 dış dosyanın özetlerini; 48 TürkTokenizer ve 12 BPE ana geçişini; 24 tanı geçişinin süre ağacı, önbellek ve iş denklemlerini yeniden doğruladı. Özetin altı çift üzerinden bootstrap, miss ve bellek hesapları bağımsız yeniden hesaplamasıyla eşleşti. Bu ayrı ajan incelemesidir; bağımsız insan doğruluğu kanıtı değildir.

Önemli itirazı: Yeniden hesaplama sayısı %7,04 azalırken kural denemeleri yaklaşık %4,51 ve ziyaret sayısı %5,32 azalıyor. Bir arama çağrısı sabit miktarda iş değildir. Dolayısıyla daha az çağrıdan aynı oranda süre tasarrufu beklenemez.

Makbuzlu REPORT.md içindeki miss ve süre azalmasının birlikte etkiyi desteklemesi açıklaması genel karar yöntemidir. **Bu deneyde iş miktarı azaldı; ön kayıtlı sıcak hız koşulu geçmedi.** Bu sonuç kapasitenin hiçbir etkisi olmadığı anlamına gelmez ve sıcak hızın doğrulandığı şeklinde de okunmamalıdır.

Kararlı P21, araştırma temeli P107 ve bellek adayı P111 korunuyor. Otomatik devam kapalı; P115 başlatılmadı.
