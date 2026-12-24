# P546 · Ortak bağlam ve P185 önerileri

515 konumda 6 alternatif. 16 erişilebilir uyuşmazlıkta 5 yeni kaynak eşleşmesi. 484 kazanımın 484 tanesi korundu. 0 kayıp var.
25 benzer kontrolün 25 tanesi korundu. 15 eksik yolda 0 değişiklik var. A1’de bulunmayan yollar sıralama hatası sayılmadı.

**Koruma hedefi sağlandı.**

P185’in mevcut kabulü ve deney önerisi karşılaştırıldı. A2 yeniden kullanılmadı. BPE’ye yönlendirme yapılmadı. Yeni model, kalibrasyon veya üretim değişikliği yok.

## Paneller ve koruma

| Kapsam | Konum | Önce | Sonra | Kazanım | Kayıp | Başka uyuşmazlık | Yalnız anahtar değişti | Kimlik değişti |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV · Hepsi | 412 | 388 | 390 | 2 | 0 | 1 | 1 | 2 |
| DEV · Referans var | 12 | 0 | 2 | 2 | 0 | 1 | 1 | 2 |
| DEV · Koruma | 388 | 388 | 388 | 0 | 0 | 0 | 0 | 0 |
| DEV · Benzer kontroller | 22 | 22 | 22 | 0 | 0 | 0 | 0 | 0 |
| DEV · A1’de yok | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P225 · Hepsi | 103 | 96 | 99 | 3 | 0 | 0 | 2 | 1 |
| P225 · Referans var | 4 | 0 | 3 | 3 | 0 | 0 | 2 | 1 |
| P225 · Koruma | 96 | 96 | 96 | 0 | 0 | 0 | 0 | 0 |
| P225 · Benzer kontroller | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| P225 · A1’de yok | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hepsi | 515 | 484 | 489 | 5 | 0 | 1 | 3 | 3 |
| Referans var | 16 | 0 | 5 | 5 | 0 | 1 | 3 | 3 |
| Koruma | 484 | 484 | 484 | 0 | 0 | 0 | 0 | 0 |
| Benzer kontroller | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 |
| A1’de yok | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

25 benzer kontrol 484 kazanımın içindedir. Erişilebilir örnekler, eksikler ve korumalar ayrık kümelerdir.

## Önceden belirlenmiş inceleme grupları

| Kapsam | Konum | Önce | Sonra | Kazanım | Kayıp | Başka uyuşmazlık | Yalnız anahtar değişti | Kimlik değişti |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A · Sağ ad başı | 3 | 0 | 3 | 3 | 0 | 0 | 3 | 0 |
| B · Kişi ve çoğul | 4 | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| C · Kök ve türetme | 6 | 0 | 2 | 2 | 0 | 0 | 0 | 2 |
| D · Cümle görevi | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| E · Kök yok | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| F · Kök türü yok | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G · Ek zinciri yok | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Bu gruplar yalnız değerlendirmede kullanıldı. Bir sözcükte birden fazla türde rakip bulunabilir. Çalışan kurallar ve gerekçeler konum tablosunda ayrı sütunlarda.
1.813 aday incelendi. 106 konumda karşılaştırılabilir rakip bulundu. 0 konumda öneriler çatıştı, 0 konumda fiziksel kodlama tekil değildi.

## Morfolojik çözüm ve fiziksel kimlikler

| Panel | Kanonik son eşleşme | Kimlik karşılaştırılabilir | Kimlik önce | Kimlik sonra |
|---|---:|---:|---:|---:|
| DEV | 390 | 400 | 389 | 390 |
| P225 | 99 | 103 | 98 | 99 |

DEV’de tam eşleşme kanonik anahtardır. DEV’de kimlik denetimi yalnız referans adayı sunulduğunda yapılır ve olası kodlamaların tümünü dikkate alır. P225 web panelinde tam eşleşme için hem anahtar hem arşivdeki fiziksel dizi aranır. Aynı kimlikli bir tür düzeltmesi token dizisini değiştirmez.

## 16 konum ve diğer değişiklikler

| Panel | Sözcük | İnceleme | P546 sırası | Sonuç | Kimlik farklı | Dayanak veya çekince |
|---|---|---|---:|---|---|---|
| DEV | vardıklarını | B | 1 | Aynı uyuşmazlık | hayır | rakip kişi doğrulanmadı  /  çoğul ayrımı belirsiz |
| DEV | o | D | 1 | Aynı uyuşmazlık | hayır | bağımsız zamir olası |
| DEV | kemerini | B | 1 | Aynı uyuşmazlık | hayır | çekim kök türünü ayırmıyor  /  rakip kişi doğrulanmadı |
| DEV | ettiklerini | B | 3 | Farklı uyuşmazlık | evet | koşut yan cümle ve tek olay |
| DEV | Karşımızda | C | 1 | Aynı uyuşmazlık | hayır | çekim kök türünü ayırmıyor |
| DEV | yerindedir | C | 2 | Yeni eşleşme | evet | değerlendirme bildiren yüklem |
| DEV | alanınızda | C | 1 | Aynı uyuşmazlık | hayır | kendi ve ad |
| DEV | sandıkları | B | 1 | Aynı uyuşmazlık | hayır | ad başı olası, çoğulu ekleme |
| DEV | Kırmızı | D | 1 | Aynı uyuşmazlık | hayır | büyük harf tek başına yetmez |
| DEV | atıklarla | C | 1 | Aynı uyuşmazlık | hayır | çekim kök türünü ayırmıyor |
| DEV | kaybettiği | A | 2 | Yeni eşleşme | hayır | sağda ad başı |
| DEV | mükellefin | C | 1 | Aynı uyuşmazlık | hayır | çekim kök türünü ayırmıyor |
| P225 | gönderdiğin | A | 2 | Yeni eşleşme | hayır | sağda ad başı |
| P225 | kazandığın | A | 2 | Yeni eşleşme | hayır | sağda ad başı |
| P225 | Katılmayan | C | 2 | Yeni eşleşme | evet | kişi başı ve etkin katılım ipucu |
| P225 | ister | D | 1 | Aynı uyuşmazlık | hayır | bağlaç çifti eksik |

Bu paneller P21’in BPE’ye bıraktığı ve P185’in kabul ettiği seçilmiş geliştirme konumlarıdır. Kaynakla eşleşme dilsel doğruluğu veya bağımsız genellemeyi kanıtlamaz.

515 karşılaştırma (yerel kayıt) · 16 inceleme (yerel kayıt) · 15 eksik (yerel kayıt) · 484 koruma (yerel kayıt) · 25 benzer (yerel kayıt) · Değişiklikler (yerel kayıt) · Öneriler (yerel kayıt) · [Sonuç verisi](runs/20261223T042144430688Z/sonuclar.json) · [Makbuz](runs/20261223T042144430688Z/receipt.json)
