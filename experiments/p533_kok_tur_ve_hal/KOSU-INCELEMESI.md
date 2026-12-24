# P533 · İki koşul 6.812 eşleşmeye farklı seçimlerle ulaştı

**Ekli kök koşulunu (ekli33) P534 karşılaştırmasının başlangıcı olarak öneriyorum.** Ortak koşulla aynı toplamı, 45 daha az eski eşleşme kaybederek elde etti. Hiçbir yeni koşul 6.766 eski eşleşmenin tamamını korumadı. P532 kararları, ekli kök ve ortak koşul ayrı ayrı saklanmalı. Bu inceleme hiçbir kararı üretime aktarmadı.

[Koşu raporu](SONUC.md) · 260 karar (yerel kayıt) · Ekli kökte 6.812 eşleşme (yerel kayıt) · 28 sağ komşu (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

## Yedi koşul

| Koşul | Kazanım | Kayıp | Başka yanlış | Puan dışı değişim | Eski korunan | Net | Eşleşme / 7.632 |
|---|---:|---:|---:|---:|---:|---:|---:|
| P532 | 0 | 0 | 0 | 0 | 6.766 | 0 | 6.766 |
| Eksiz kök | 26 | 15 | 2 | 0 | 6.751 | +11 | 6.777 |
| Ekli kök | 98 | 52 | 9 | 1 | 6.714 | +46 | **6.812** |
| Tür | 15 | 12 | 4 | 0 | 6.754 | +3 | 6.769 |
| İyelik ve belirtme | 7 | 18 | 3 | 0 | 6.748 | −11 | 6.755 |
| Dar ortak | 62 | 36 | 5 | 0 | 6.730 | +26 | 6.792 |
| Ortak | 143 | 97 | 16 | 1 | 6.669 | +46 | **6.812** |

Ana alanda kaynak adayı bulunan 7.632 tek öneride uyum %88,65’ten %89,26’ya çıktı. Ekli kökte K02.2 net +35, K04.2 net +11. Ortak koşulda K02.2 net +47, K04.2 net −1. İki koşul da iki dalda 435 uyuşmazlık bırakıyor. Ortak koşulda 481 eski uyuşmazlığın 338’i sürüyor ve 97 yeni kayıp var. Ekli kökte bu sayılar 383 ve 52. Bunlara ayrı tutulan 373 gelecek konumu ve kalan 12 uyuşmazlık eklenince ana alanda 820 yanlış tek öneri var.

| P532 ile kaynak arasındaki fark | Konum | Dar ortak düzeldi | Ortak düzeldi | Ortak başka yanlış | Ortak aynı yanlış |
|---|---:|---:|---:|---:|---:|
| Kök ve eksiz yol | 135 | 22 | 25 | 3 | 107 |
| Kök ve ekli yol | 185 | 26 | 97 | 10 | 78 |
| Tür | 39 | 7 | 14 | 0 | 25 |
| Ek zinciri | 122 | 7 | 7 | 3 | 112 |

Dört satır kaynakla ilk farkı gösteriyor. Tek başına ekli kök kuralının 98 kazanımı ile ortak koşulun ekli kök grubundaki 97 kazanımı farklı ölçümlerdir.

## Kararları ayıran kanıt

- **Türetme ve sözlükteki ad** için ekli kök koşulunda -ış/-iş ailesinde 38 kazanım ve 7 kayıp, -ma/-me ailesinde 36 kazanım ve 16 kayıp var. “Bu açıklamayı” için kaynak açıkla + ma + yı yoluyla eşleşti. “Bu düğmeyi tıklatın” örneğinde aynı yaklaşım düğme kökünü düğ + me olarak böldü. Altı “düğmeyi” kaybı ve beş “deyişle” kaybı yinelenen bağlamlar içeriyor. Bunları bağımsız kanıt olarak saymamak gerekir.
- **Sıfattan -lık ile ad** önerisi 24 eşleşme kazandırdı, 26 eşleşme kaybettirdi. “Değişiklikler” için değişik + lik + ler yolu eşleşti, “özellikler” için kaynak özellik + ler yolunu veriyor. Kaynakların kök sınırı tercihleri ayrıca incelenmeli. “Sorumluluğu” (3.154.13/10) için kaynak türü adaylarda bulunmadığından bu tek değişim puan dışında.
- **Sağdaki fiilimsi olasılığı** 28 iyelik ve belirtme kararının tamamını tetikledi. Yalnız geniş zaman sıfat-fiili üzerinden kanıt bulunan dokuz sağ komşunun hepsinde doğrudan ad yolu da mevcut. Bir kazanım, altı kayıp ve iki başka yanlış var. “Onun isteği üzerine” örneğinde “üzerine” için üz- kökünden bir sıfat-fiil adayı, “isteği” seçimini yanlışlıkla belirtmeye çevirdi. “Al’ın kamyonu sürmesini” örneğinde ise “sürmesini” için iyelikli eylem adı adayıyla “kamyonu” belirtme yoluna geçerek kaynakla eşleşti. “Sürmesini” için de ad adayı bulunduğu için her ad rakibini engel saymak bu kazanımı tehlikeye atar.
- **Etiket belirsizliği** bulunan sekiz eski konum puanlamada kaldı. Ortak koşul bunların yalnız “İşinin ehli” örneğini değiştirdi ve kaynakla uyuşmadı. “Firmanın talebi üzerine” ile “onun isteği üzerine” için kaynak farklı hâller seçiyor. Bu örneklerde kaynakla uyum ile dilsel doğruluğu ayrı değerlendirmek gerekir. Etiket değişmedi.

## P534 önerisi

P533’te en az bir kuralın rakip önerdiği 260 konumu (182 ayrı yazım) birlikte inceleyelim. Üç alt küme ayrıktır.

| Ekli kök ile ortak koşul | Konum | Gözlem |
|---|---:|---|
| P532’den aynı yola geçtiler | 159 | 97 kazanım, 52 kayıp, 9 başka yanlış, 1 puan dışı |
| Farklı yol seçtiler | 98 | Yalnız ekli kök 46, yalnız ortak 46 eşleşme. Altısında ikisi de uyuşmadı |
| Ortak koşul eşit kanıtla P532’yi korudu | 3 | “tahta”, “arama”, “ilke” |
| **Toplam** | **260** | 97 eski eşleşme, 162 eski uyuşmazlık, 1 puan dışı |

Ekli kök ve ortak koşulun her ikisinde eşleşen 6.766 adres, P532’nin 6.766 adresinden farklıdır. 6.669 eski doğruya 97 ortak kazanım eklendi. Eşit kanıt grubunda tek başına tür kuralı “arama” ve eksiz kök kuralı “ilke” için kaynakla eşleşti. “Tahta” seçiminde hiçbir koşul eşleşmedi.

P534’te sözlükte yerleşik adın çekim çeşitliliğini, türetimin bağımsız desteğini ve sağdaki fiilimsiyle yarışan doğrudan ad yolunu birlikte sınayalım. Kök sınırı ile son ekin görevini ayrı denetleyelim. 52 ortak kaybı geri kazanmayı, ekli kökün 6.812 eşleşmesini korumayı ve yalnız ortak koşulun kazandığı 46 adresi ayrıca izlemeyi öneriyorum. 260 konum ölçüm içindir. Karar sırasında adres veya kaynak etiketine göre koşul seçilmemeli. Aynı iki dalın 5.828 tek önerisini değerlendirip 295.907 uygun konumda yeniden denetleyelim.

## Kayıt denetimi

Koşu `20261222T193832352850Z` tamamlandı. 78 yapay sınama, 38 çıktı, 17 paket dosyası, hazırlık ve tarama özetleri doğrulandı. 27.512 cümlenin uygun konum dizileri ve 31.936 ayrıntılı kaydın P532 alanları eşleşti. 284.294 dış konum, 373 açık gelecek konumu ve 100 çelişkide değişim yok. 1.834 kişi kontrolünde kayıp yok. 41 zarf kontrolünde 10 fark ve 257 seçici eşleşmesinde iki eski risk devam ediyor.

295.907 uygun konumda iki en yüksek koşul da 8.817 puanlanabilir tek önerinin 7.651’inde kaynakla eşleşti (%86,78). 282.710 konumda bu kurallar sessiz kaldı. Bu bir TRAIN geliştirme karşılaştırmasıdır. Bağımsız genelleme ve görülmemiş kök başarımı ölçülmedi. Kayıtlar okunarak incelendi. Tarama tekrarı, eğitim, kalibrasyon, üretim değişikliği veya kapalı TEST erişimi yok.
