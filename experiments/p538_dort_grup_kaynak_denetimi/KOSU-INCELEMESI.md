# P538 · Dört grupta aday seçimi ve kaynak denetimi

**Ortak koşul 31 eşleşme kazandı, iki eşleşme kaybetti ve 6.966’ya ulaştı.** 6.937 eski eşleşmenin 6.935’i korundu. Kayıpsız koruma hedefi açık kaldı. Sonraki karşılaştırma için `ek38` koşulunu öneriyorum. Geniş koşulun toplamı dört daha yüksek, ancak ortak koşula göre 11 ek kaybı var.

[Sonuç raporu](SONUC.md) · [Makbuz](runs/20261222T225603178064Z/receipt.json) · 31 kazanım (yerel kayıt) · İki kayıp (yerel kayıt) · 59 karar (yerel kayıt) · 6.966 eşleşme (yerel kayıt)

## Sonuçların kapsamı

Kullanıcının 20261222T225603178064Z koşusunda 89 yapay sınama geçti. Önceki başarısız koşu ayrı duruyor. 47 çıktı, 18 paket dosyası ve 4.883 kaynak kaydının özetleri doğrulandı. P537’nin aday kararlarıyla konum düzeyinde karşılaştırma yapıldı. Bu incelemede tarama tekrarlanmadı.

| Koşul | P537’den korunan | Yeni eşleşme | Kayıp | Net | Ana dallarda eşleşme | Etkin iki dalda açık |
|---|---:|---:|---:|---:|---:|---:|
| P537 ortak | 6.937 | 0 | 0 | 0 | 6.937 | 310 |
| P538 dar | 6.936 | 13 | 1 | +12 | 6.949 | 298 |
| P538 ortak | 6.935 | 31 | 2 | +29 | 6.966 | 281 |
| P538 geniş | 6.924 | 46 | 13 | +33 | 6.970 | 277 |

Dört ana dalda puanlanabilen 7.632 tek önerinin kaynakla uyumu %90,89’dan %91,27’ye çıktı. 295.907 uygun TRAIN konumunun tamamında tek önerisi puanlanabilen 8.817 konumun 7.805’i kaynakla eşleşti. Bu sayımlar, daha önce kural tasarımında kullanılan TRAIN verisine aittir. Bağımsız doğruluk veya görülmemiş sözcüklere aktarım ölçülmedi.

Ortak koşulda 33 değişimin 31’i odakta, ikisi koruma grubunda. Hiçbir yanlış başka bir yanlışa dönüşmedi. Dört dalın dışındaki 284.294 konumda değişim yok. P537’nin 19 kazanımı, içlerindeki 16 ek kazanım ve daha önceki altı kontrol korundu. 18 aday eksiği puan dışında kaldı. 100 çelişkinin adresleri değişmedi. Kişi, zarf ve risk sayaçları P537 ile aynı. Zarf panelindeki 10 eski uyuşmazlık sürüyor.

## İlk 310 konum

| Grup | Konum | Önceden işaretli | Ortak kazanım | Açık |
|---|---:|---:|---:|---:|
| Önceki seçim | 16 | 4 | 6 | 10 |
| İnceleme önerisi | 91 | 77 | 1 | 90 |
| K02.2 öneri dışı | 124 | 44 | 17 | 107 |
| K04.2 öneri dışı | 79 | 27 | 7 | 72 |
| Toplam | 310 | 152 | 31 | 279 |

152 kaynak şüphesi (yerel kayıt) üç P538 koşulunda da değişmedi. Bu gözlem etiketlerin hatalı olduğunu kanıtlamaz. Diğer 158 konumdan 31’i ortak koşulda eşleşti, 127’si açık. Geniş koşul bu 127 konumun 15’ini daha eşleştirdi. Kaynağı belirtme olan 88 konumun 87’sinde rakip üçüncü tekil iyelikti. Ortak koşul yalnız “Aldığın görevi hatırla” örneğini kazandı.

İlk 310’dan kalan 279 konuma iki yeni kayıp eklendi. Böylece K02.2’de 114, K04.2’de 167, toplam 281 uyuşmazlık var. K16.2’de 379 ve K15.3’te 6 uyuşmazlıkla dört dalın toplamı 666. Eski 373 kontrol bu sayılara dahil.

## Kaynakla bağlamın ayrıldığı kararlar

Aşağıdaki yorumlar ajan taslağıdır. Kaynak etiketleri, paydalar ve P21 yolları korunmuştur.

- **“Bütün büyüklüğüyle göründü”** (1.7.153/5) ifadesinde kaynak “büyük + lük” türetimini, ortak seçim “büyüklük” adını kullanıyor. İyelik ve araç hâli iki yolda da aynı. “Bütün varlığıyla hissediyor” (1.2.450/3) ile aynı kural bir kazanım ve bir kayıp üretti. İkisinde de bağımsız adın çekim desteği 3. Bu sayı tek başına kök sınırını ayırmıyor.
- **“Vereceğin kararı bekleyeceğim”** (3.307.59/15) ifadesinde “vereceğin” nesneyi niteliyor. “Kararı” için belirtme okuması güçlü. Kaynak üçüncü tekil iyelik veriyor. Olası kaynak sorunu olarak ayrıca izlenmeli. “Aldığın görevi hatırla” (1.9.117/1) aynı türde olumlu kontrol. Sırf kaynağa uymak için bu bağlantıyı engellemek riskli.
- **“Kovanın üstünü de … örttükten sonra”** (1.15.537/10) örneğinde “üst + iyelik + belirtme” seçimi kaynakla eşleşti. Ancak kayıttaki tek yakın eylem tanığı “de” sözcüğünün emir okuması. Burada “de” bağlaç görevinde. Bağı, sağdaki “örttükten” ve açık tamlayan üzerinden de doğrulamak gerekir.
- **“Futbolcularının kilidi … çözdüğünü”** ve **“Türksat’ın işi … taşıdığını”** örneklerinde geniş koşul belirtme seçti. İlkinde kaynak iyelik, ikincisinde belirtme. “Bir küre biçiminde” ve “bir kola siparişinin” örneklerinde de kaynak yönelme, geniş koşul eksiz ad veriyor. Bu üç geniş kayıp ayrıca kaynak denetimine değer.

## P539 önerisi

59 kararın (yerel kayıt) tamamını tek deneyde karşılaştır. Ortak koşulun 31 kazanımını ve iki kaybını, geniş koşulun bunlara eklediği 15 kazanımı ve 11 kaybı ayrı izle. Dar koşulda değişen tüm adresler bu 59’un içindedir. 26 ek değişimin (yerel kayıt) 11’i eski eşleşmeyi kaybettiği için geniş koşulu doğrudan temel almak riskli.

Kural düzeyinde önce iki çiftin kök ve nesne bağlarını, “de” gibi bağlaçların eylem sanılması riskini ve sağdaki iyelikli başın hâl seçimindeki etkisini karşılaştır. Dokuz örnek (yerel kayıt) bu 59 kararın içinde ayrıca işaretlendi. 6.966 eşleşmeyi adres düzeyinde izle. Önceki 152 kaynak şüphesini ayrı tutarak tüm 295.907 uygun TRAIN konumunda yan etkileri ölç. Eğitim, kalibrasyon, üretime aktarım ve etiket değişikliği yapılmadı.
