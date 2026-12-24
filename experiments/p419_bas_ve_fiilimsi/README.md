# P419 · Rakip başlar ve alternatif fiilimsi okumaları

[16 konumun incelemesi](INCELEME.md) · [Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Sonuç](SONUC.md) · [Paket makbuzu](preparation.json)

**BASLAT.cmd** dosyasını çift tıkla. Yerel Python ortamı kullanılır. Önce girdiler ve yapay sınamalar denetlenir. Ardından P418’in tamamlanmış koşusundaki 97 cümle ve 196 çift okunur. Aday üretimi, eğitim, model puanlaması ve P418’i yeniden çalıştırma adımı yoktur.

### Dört karşılaştırma

| Görünüm | Uygulama |
|---|---|
| P418 | Kayıtlı durum, kapsam engelleri ve varsayımlar aynen okunur. |
| R | Yalnız aynı tamlayanın rakip başları incelenir. |
| F | Yalnız alternatif fiilimsi yolları incelenir. |
| RF | R ve F aynı başlangıç kaydına birbirinden bağımsız uygulanır. |

**R** yalnız `multiple_heads` uyarısını kaldırabilir. İncelenen kenarda `inner_role` ve `opaque_gap` bulunmamalı. Aynı tamlayanın en az bir başka başı olmalı. Diğer başların her biri P418 kaydında bu iki kapsam engelini birlikte taşımalı. Gerçek bir rakip varsa uyarı kalır. Rakip kenarlar silinmez. F sonucuna bakarak rakiplerin durumu yeniden yorumlanmaz.

**F** yalnız `clause` uyarısını kaldırabilir. P418’in kayıtlı, kişi uyumlu aynı anahtar çiftinde her iki uçta da `VN_*`, `PART_*`, `CONV_*` veya `INF_MAK` taşımayan bir okuma aranır. Aradaki her sözcük ayrıca aynı koşulu sağlamalı ve P418’in basit sıfat, sayı ya da belirleyici rollerinden birine uymalı. Bir zarf ancak hemen ardından bu tür bir niteleyici gelebiliyorsa kabul edilir. Bu dar sınır, aradaki yalın ad veya zarf zincirini kendiliğinden çözmez. Birbiriyle eşleşmemiş iki uç birleştirilmez.

Başka bir kapsam engeli varsa çekimserlik sürer. Kapsam engelleri kalkarsa yeni durum yalnızca **koşullu varsayım** olabilir. P418’in zayıf kanıt uyarıları korunur. Olumlu işaret verilmez. P416’da bağ varsayılırsa hangi anahtarların kaldığı ayrıca izlenir.

### Sonuçlar

- [Bağ denetimi](kapsam.py) karar verirken hedef listesi, önceki taslak, beklenen tamlayan, doğru anahtar, kişi adı veya hedef kök listesi almaz. Kayıtlı P418 rol tanımları kullanılır.
- [Karşılaştırma](pilot.py) çift dosyası kapanınca 101 hedefi ve önceki tercihleri açar. 98 tekrarsız konumu, odak dışı 85 hedefi ve hedefler dışındaki yeni varsayımları ayrıca bildirir. “Tam eşleşme” açık tamlayan adreslerinin tamamının uyuşmasıdır.
- 7 ve 9 konumluk gruplar seçilmiş geliştirme örnekleridir. Eski beş varsayımın hem adresi hem anahtarının korunması, 12 fazla çiftin durumu, dört işaretli kontrol ve hedef dışı ilgeç örneği izlenir. Önceki 3 yazım ve 52 eski aday eksikliği kapsam dışıdır.
- Koşu dizini `runs/<kimlik>`, günlük `run.log`, ilişki izleri `baglar.jsonl`, hedefler `hedefler.json`, sayımlar `result.json` ve makbuz `receipt.json` içindedir. Başarıyla biten aynı paket yeniden başlatılırsa makbuzlu sonuç okunur.

P21, A2/A3, sözlük ve kaynak etiketleri değişmez. Kapalı TEST kullanılmaz. P418’de hiç oluşmamış bir çift P419’da eklenemez. Yeniden değerlendirilen konu var olan çiftlerin kapsamıdır.
