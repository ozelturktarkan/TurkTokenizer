# P115 — Aramanın içindeki maliyet

## Sonuç

**Ölçüm yükü koşulu geçti. Yeni ölçülen gruplar içinde kural döngüsü, altı sürecin tamamında arama süresinin yarısından fazlasını alıyor.** Böylece önceki geniş arama kapsamını daha somut iş gruplarına ayırdık.

Bu bir tanı deneyidir. Arama algoritması, adaylar, puanlar, fiziksel ID'ler, f32 işlemleri ve önbellek politikası değiştirilmedi. P114 sonrası 4 MiB / 1.024 kayıt referansı korundu; 8 MiB varsayılan yapılmadı.

## Arama süresi nerede geçiyor?

Altı taze tanı süreci; her süreçte aynı 84 metin üzerinde üç tekrar. Önce süreç içi, sonra süreçler arası medyanlar:

| Ölçülen iş | Süre | Arama içindeki pay |
|---|---:|---:|
| Kural döngüsü, çocuk durum üretimi dahil | **2,159 sn** | **%57,17** |
| Ziyaret edilen durumun kontrolü ve hazırlanması | 0,388 sn | %10,28 |
| Ek ön filtresini oluşturma | 0,323 sn | %8,57 |
| Analiz kaydı ve JSON içeriğini oluşturma | 0,323 sn | %8,55 |
| Sözlükten başlangıç adaylarını alma | 0,177 sn | %4,68 |
| Son uygunluk kontrolü | 0,079 sn | %2,08 |

**Payda bütün program süresi değil, `SEARCH_API` arama süresidir.** Toplam arama kapsamı yaklaşık 3,774 sn; tanı sürümünün bütün 84 metin tekrar süresi 6,436 sn. Arama kapsamı, aday alma aşamasının yaklaşık %65,92'sidir. Aday alma da analiz süresinin yaklaşık %89,54'ünü alır.

Kural döngüsünün içindeki çocuk durum üretme/yığına ekleme yaklaşık **0,229 sn / aramanın %6,06'sı**. Bu pay üstteki %57,17'ye zaten dahil; tekrar toplanmaz. Çocuk kapsamı çıkarılınca kural döngüsünün kendi süresi yaklaşık **1,929 sn / %51,12** kalıyor.

Bu kendi süre; sınıf ve kural yönlendirmesi, mevcut filtre kontrolleri, `rules::apply` çağrıları ve kalan döngü işlerini birlikte kapsar. **Saf `rules::apply` maliyeti olarak sunulamaz.** Henüz belirli bir kural veya alt işlevin bu sürenin tamamını oluşturduğu bilinmiyor.

Durum kontrolü `stack.pop` sonrasında başlar; seen anahtarı/ekleme, tekrar kontrolü, ziyaret ve bütçe kontrolü, node görünümünü hazırlama bu kapsamdadır. Bazı yığın işlemleri ve State/history/SeenSet temizliği aramanın kalan kendi süresindedir. Dokuz kapsam her küçük işi tamamen ayrı bir kutuya atamış sayılmaz.

## Ölçümün kendi maliyeti

Aynı kaynak iki kola aynı derleyici ve bayraklarla derlendi. Referansta tanı ekleri derleme dışında. Altı taze süreç çifti dönüşümlü sırada çalıştı. İlk ve sıcak süreler ayrı; 50.000 eşleştirilmiş bootstrap örneği, seed1152026.

Ön kayıtlı kabul koşulu: her iki ölçümde tanı/referans oranının %95 üst sınırı **1,05'i aşmamalı**.

| Ölçüm | Tanı / referans oranı | Bootstrap %95 aralığı |
|---|---:|---:|
| İlk geçiş | 1,019353 | 1,013179–1,025652 |
| Tekrar geçişi | 1,023011 | 1,018473–1,026951 |

İki koşul da geçti: yaklaşık **%1,94 ilk**, **%2,30 sıcak** ölçüm maliyeti. Bütün çiftler korundu; eşikler veya kapsamlar sonuca göre değiştirilmedi. Bu toplu sınır, her küçük kapsamın ayrı ölçüm hata sınırı değildir. Sürelerden tahmini maliyet çıkarılmadı; değerler yerel duvar saati ölçümüdür, saf CPU zamanı değildir.

84 metin tekrar medyanları: referans **6,286 sn**, tanı sürümü **6,436 sn**, aynı yerel Rust sürücüsündeki BPE **0,04779 sn**. Tanı sürümünün yavaşlaması ölçüm maliyetidir. Bu deney bir hız kazanımı veya BPE üstünlüğü göstermedi.

## Aynı işin yapıldığının doğrulanması

Her sıcak geçişte önceki P113 ile aynı iş ve önbellek sayaçları:

- 8.426 aday isteği; 2.761 hazır isabet, 5.665 yeniden aday üretimi.
- 183.493 durum kontrolü; 179.293 ziyaret. Aradaki **4.200**, daha önce görülmüş durumların elenmesidir.
- 179.293 kural döngüsü; 1.301.854 kural denemesi; 153.625 başarılı uygulama ve çocuk üretim çağrısı.
- 17.288 analiz çıktısı; önbelleğin kapasitesi ve davranışı aynı.

2.084 dokümanda fiziksel ID/wire/UTF-8/geri açma, 484 tam analiz ve önceki analiz akış özeti eşleşti. 396 normal ham arama/sınır durumu karşılaştırması, 32 aktif profil kökü altında ham arama ve üst sınır reddi geçti. Altı profiler testi, erken dönüş ve continue/break dahil kapanışları doğruladı.

24 ana profil geçişinde toplam kendi süreleri, ebeveyn-çocuk süre denklemleri, çağrı sınırları, mevcut referansla önbellek eşitliği ve P113'ün aynı geçiş konumundaki iş/önbellek eşitliği kontrol edildi. Sentetik ham arama kökünde farklı ağaç şeması kullanıldı; normal kodlama denklemleri bu testlere yanlış biçimde uygulanmadı.

15 kaynak eki geri çevrilince dört dosya P113'e tam döndü; kalan Rust kaynakları byte düzeyinde aynı. 114 deney dosyası ve 86 dış dosya makbuzla doğrulandı. Makbuz SHA-256: `9597885719d5f4459b1fc58238521fcdbb43c921132bb72b614329cf5739e58e`.

## Önerilen ilk somut optimizasyon hipotezi

Kural döngüsü büyük hedef olarak kalıyor. İlk dar uygulama adayı ise **ek ön filtresinin değişmeyen bilgilerini önceden hazırlamak ve aynı sorgu içindeki eşdeğer ek kontrollerini paylaşmak**. Bu, önceki sözcüklerin cevaplarını daha büyük önbellekte saklama müdahalesinden farklıdır; ilk aramada yapılan maskeyi üretme işini azaltmayı hedefler.

Mevcut `suffix_filter::mask`, her hedef sözcük için sabit kural satırlarını dolaşıyor. Sabit ek koşullarını yeniden kontrol ediyor; bazı şimdiki zaman biçimleri için değişmeyen ek varyantlarını metin olarak oluşturuyor. Ölçülen doğrudan kapsam yaklaşık 0,323 sn. Burada hangi satırın mümkün olduğunu söyleyen bool maskesi birebir korunabilir bir sözleşme sunuyor.

Muhtemel gruplama yalnız ek metnine göre yapılamaz: boş ek, `TAM_IMP`, `COP_PRESENT` koşulsuz geçişleri ve `VERB` çıktısı ile sonu a/e olan eklerin progressive koşulu korunmalıdır. Aynı ek metnine sahip iki satırın diğer bayrakları farklı sonuç üretebilir.

Olası sonraki deneyin sınırları:

1. Her hedefte bütün satırların eski/yeni bool maskesi birebir aynı olmalı. Aday azaltma, kabul/ret, sıra veya arama bütçesi değişmemeli.
2. Gerçek Rust normalleştirme ve apostrof işleme yolunda eski maske ile karşılaştırma yapılmalı; Python küçük harfe çevirme kuralı ikame edilmemeli.
3. Unicode, NUL, birleşen işaretler ve geniş karakterler; aynı progressive ek varyantları ve aynı alt metin arama anlamı korunmalı.
4. Sabit planın ilk oluşturulması, açılış/ilk sorgu zamanından gizlenmemeli. Ek model dışı bellek, tepe bellek ve dosya boyutu hesaba dahil edilmeli.
5. Aynı 4 MiB sınırıyla altı eşleştirilmiş ilk/sıcak ölçüm ve davranış eşitliği yapılmalı. Ön filtre kazancı, bütün aramanın aynı oranda hızlanması diye sunulmamalı.

Ön filtrenin bütün maliyetini kaldırmak bile bu ölçümlerde toplam sürenin ancak kabaca **%5'i** mertebesinde bir mekanik üst sınır verir. Gerçek kazanç daha düşük olabilir. Henüz bu değişiklik uygulanmadı veya hızlanma gösterilmedi.

## Muhalif'in ayrı incelemesi

Salt okunur çalışan Muhalif ajanı 114 deney dosyası, 86 dış dosya ve makbuz özetini ayrıca doğruladı. Altı çiftin bootstrap hesaplarını ve 32 kapsamın süreç/özet hesaplarını yeniden üretti. 24 profil geçişinin sekiz süre ağacı özdeşliği, kapsam/sayaç ilişkileri ve P113 iş/önbellek/çıktı eşitliği geçti. Kural döngüsü altı sürecin her birinde aramanın %57,101–%57,211'ini aldı.

İnceleme ön filtre hipotezini, satır başına birebir maske eşitliği ve başlangıç/bellek maliyetlerinin ölçülmesi koşuluyla destekledi. Bu, aynı yerel deney kayıtlarının ayrı ajan incelemesidir; yeni bağımsız veri kümesi, insan morfoloji değerlendirmesi veya genel BPE üstünlüğü kanıtı değildir. Muhalif dosya değiştirmedi ve yeni deney başlatmadı.

Kapalı TEST kullanılmadı; yeni bağımsız doğruluk, F1 veya LLM başarısı iddiası yok. TürkTokenizer'ın birleşik sözcük/şablon çıktısı ile BPE'nin düz ID çıktısı eşit LLM sözlüğü/embedding işi değildir. P21, P107 ve P111 konumları korunuyor. Otomatik devam kapalı; P116 başlatılmadı.
