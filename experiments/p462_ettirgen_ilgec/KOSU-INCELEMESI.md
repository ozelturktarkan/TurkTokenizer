# P462 · İki yeni ortak baş ve beş eski bağlantı

**İki yeni bağlantı da beklenen görevi ve başı buldu. Önceki beş bağlantının adresleri, görevleri ve aday yolları korundu.** Yedi bağlantının beşinde her iki adın ve ortak başın kaynak yolları birlikte desteklendi. İki fark, P317’den beri izlenen “günlükleri” örneklerinde kaldı. Hiçbir bağlantıda üç ögenin birden tek adayı kalmadı.

[Koşu sonucu](SONUC.md) · Yedi bağlantı (yerel kayıt) · İzler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt)

## İki ek koşulun katkısı

| Koşul | Öneri | Uyum | Fark | Erteleme | Üç kaynak yolu birlikte |
|---|---:|---:|---:|---:|---:|
| P461 | 0 | 0 | 0 | 2 | 0 |
| P461 ve ettirgenlik | 1 | 1 | 0 | 1 | 1 |
| P461 ve ilgeç | 1 | 1 | 0 | 1 | 1 |
| İkisi birlikte | 2 | 2 | 0 | 0 | 2 |

Her ek koşul yalnız kendi örneğinde öneri verdi. Beklentiler önceki TRAIN incelemesinden geliyor. Bu sayılar önceden görülmüş bağlantıların denetimini gösterir. Bağımsız ilişki başarımı ölçülmedi.

### “Sesin hızını, şiddetini veya aralığını değiştirebilirsiniz”

2.1.5387/7’de iki belirtili nesne aynı fiile bağlandı. P21’in “değiştirebilirsiniz” için sunduğu yedi aday arasından “değiş + ettirgenlik + yeterlik + geniş zaman + ikinci çoğul kişi” yolu kaldı. [P312 cümlesindeki](../p312_ekran_okuyucusu_archive/SONUC.md) fiil için yüzeyden “değiştir” kökü aramak gerekmiyor.

İkili bağlantıda “şiddetini” ve “aralığını” için ikinci ve üçüncü tekil iyelikli belirtme yolları ayrı ayrı kaldı. Koşullu aday sayıları **2 × 2 × 1**. Ek liste denetiminde “sesin” ilgi hâliyle, “hızını”, “şiddetini” ve “aralığını” üçüncü tekil iyelik ve belirtmeyle aynı yapıya uydu. Bu dar koşulda tamlayan ve her üye için birer kaynak yolu kaldı. Virgülün solundaki “hızını” listeye katıldı. Bu ek kanıt fiziksel adayları veya ikili bağlantının seçeneklerini silmedi.

### “Küme hizmeti hataları ve uyarıları için”

2.1.2928/11’de “için” ortak ilgeç olarak önerildi. “İç-” fiilinin ikinci çoğul emir adayı fiziksel kümede korundu. İlişkide yalnız ilgeç yolu kullanıldı. İki adın önerilen yollarında dış belirtme eki yok. [P319](../p319_uyarilari_archive/SONUC.md) ile [P320](../p320_hatalari_archive/SONUC.md) kayıtlarındaki çoğul ve üçüncü tekil iyelik yolları desteklendi.

Her iki ad için üç yol kaldı. Çoğuldan sonra üçüncü tekil veya üçüncü çoğul iyelik gelebiliyor. Ayrıca ayrı çoğul eki olmadan üçüncü çoğul iyelik yolu var. Koşullu aday sayıları **3 × 3 × 1**. İlişki sahibin sayısını belirlemedi. “Sistem günlüğünü denetlemek” ayrı bir nesne ve mastar öbeği olarak kaldı. Üç sözcüğün kaynak yolları desteklendi. “Günlüğünü” için dört yol hâlâ mümkün.

## Koruma ve kapsam

- [P461’in](../p461_paylasilan_bas/KOSU-INCELEMESI.md) iki “açın”, iki “ekleyin” ve bir “görüntüleyebilirsiniz” bağlantısı her koşulda korundu. Kaynak üçlüsü 3/5. İki “günlükleri” için [P317](../p317_gunlukleri_archive/SONUC.md) belirtme önerisi ile ikinci komutun ayrılma desteği sürdü. Kaynaktaki iyelik yolu fiziksel adaylar arasında.
- “Açabilir ve … görüntülerken” ayrı eylemlerde kaldı. “Birden çok günlük” sayılan ad kaydını korudu. P460’ın 11 ana ve sekiz karşılaştırma konumu, iki dış baş, üç ana ve 22 ek öneri ile altı sayı üçlüsü değişmedi.
- 20 “veya” ve 18 “ve” arasında iki yeni hedef, beş koruma bağlantısı ve bir ayrı eylem kontrolü var. Kalan 30 bağlaçta ek öneri çıkmadı. Yeni işlev 20’sinde ayrı öge, yedisinde uyumsuz baş, üçünde sınır bildirdi. Bu dağılım tüm retlerin doğru olduğunu göstermiyor. Hiçbir adreste iki mekanizma yarışmadı.

## Olumsuz çekimde bulunan eksik

[Ettirgenlik işlevi](bag.py) olumsuzluk için `NEG` bekliyor. Kayıtlı P21 adaylarında olumsuzluk `POLARITY_NEG` ile gösteriliyor. Kullanıcı koşusundaki 51 yapay sınama bu farkı yakalamadı. İncelenen yedi ortak başta olumsuz çekim yok. **Yedi bağlantının sonucu geçerli. Olumsuz ettirgenler için kapsam açık.**

Altı konumda kaynak yolunda ettirgenlik, yeterlik, olumsuzluk, geniş zaman ve üçüncü tekil kişi birlikte bulunuyor. İki “kapatamaz veya yeniden başlatamaz” kaydı aynı cümlenin tekrarı. Diğer çift “oluşturamaz veya değiştiremez”. Bu üç bağlantının iki yanında fiil var. P462, iki adın ortak başını aradığı için bu örnekleri hata saymak yanıltıcı olur. Olumsuzluk düzeltmesi önce kaynak fiil yolunun tanınmasıyla ölçülmeli. Tamamlanan paketin kodu ve makbuzu korundu.

## P463 önerisi

K18.1 yerel bağ için beş “yeniden” konumunu üç kalıp olarak ele alalım. “Kapatamaz veya yeniden başlatamaz” ve “kapanır veya yeniden başlarsa” ikişer kez geçiyor. Bu dört yerde “yeniden”in sağdaki fiile bağlanmasını sınayalım. “Yeniden başlamış veya kapanmışsa” örneğinde zarf soldaki “başlamış”a yakın. Kaynak bu sözcüğü sıfat-fiil olarak vermiş. Çekimli fiil adayları da bulunduğu için bağlantının yerini ve çekim kararını ayrı ölçelim.

“Veri Toplayıcı Grupları oluşturamaz veya değiştiremez” olumsuz ettirgen denetimi olsun. Burada “yeniden” yok. Üç çiftte altı olumsuz fiil yolunu ve bir yapay olumsuz ortak nesne örneğini ayrıca sınayalım. “Başlarsa” ve “kapanmışsa” kaynak yollarındaki `COP_COND` ile K09.3’ün istediği `TAM_COND` ayrı tutulmalı. Önceki yedi bağlantı koruma grubunda kalmalı. P463 başlatılmadı.

## Dal durumu ve denetim

[P438 ölçütlerine](../p438_dal_denetimi_archive/YONTEM.md) göre K18.2 için kısmi kanıt arttı. Bu dal P461’de sayılmıştı. 62 dalın **25’i kısmi, 37’si doğrudan sınama bekliyor**. Onunda yalnız sözdizimi, 19’unda hem sözdizimi hem anlam veya gönderge, sekizinde yalnız anlam veya gönderge gerekiyor. Tam doğrulanmış dal yok.

[Koşu makbuzu](runs/20261220T132623634442Z/receipt.json), 1.333 kaynak, 16 paket dosyası, altı çıktı ve 84 cümledeki 1.220 sözcüğün önceki izleri doğrulandı. İnceleme ajan taslağıdır. Koşu tekrarlanmadı. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

62 dal (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)
