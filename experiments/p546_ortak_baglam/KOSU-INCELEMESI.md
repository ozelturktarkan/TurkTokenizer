# P546 incelemesi · 484 kazanım korundu, 5 yeni eşleşme

**P185’in 388 DEV ve 96 web kazanımında hem kanonik çözüm hem de fiziksel kimlik dizisi korundu.** Öneriler altı konumda değişti. Beşinde kaynakla tam eşleşme sağlandı. “Ettiklerini” farklı bir uyuşmazlığa geçti. Önceden doğru bir çözüm kaybedilmedi.

Koşu sonucu (yerel kayıt) · Altı değişiklik (yerel kayıt) · 16 ana konum (yerel kayıt) · Kalan 11 konum (yerel kayıt) · 15 aday eksikliği (yerel kayıt) · [Denetim özeti](kosu_incelemesi.json)

| Panel | Eşleşme önce | Eşleşme sonra | Korunan | İçindeki benzer kontrol | Yeni eşleşme | Kayıp | Başka uyuşmazlık | Erişilebilir kalan | A1’de yok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV (412) | 388 | 390 | 388/388 | 22/22 | 2 | 0 | 1 | 10 | 12 |
| P225 web (103) | 96 | 99 | 96/96 | 3 | 0 | 0 | 1 | 3 |
| Toplam (515) | 484 | 489 | 484/484 | 25/25 | 5 | 0 | 1 | 11 | 15 |

Seçili panelde kaynakla uyum %93,98’den %94,95’e çıktı (+0,97 yüzde puan). 16 erişilebilir uyuşmazlığın 5’i kapandı. 11’i hâlâ açık, bunların 10’unda P185’in önerisi değişmedi. Diğer 15 konumda referans yolu A1’de yok ve seçim değişmedi.

## Altı değişiklik

| Grup | Bağlam | Gözlem |
|---|---|---|
| A · Sağ ad başı | kaybettiği pazarı, gönderdiğin Peygamberine, kazandığın şeyler | Üç ad okuması sıfat-fiile geçti. P185’in ikinci sıradaki adayları referansla eşleşti. Kimlikler aynı. |
| B · Kişi ve çoğul | elde ettiklerini … aldıklarını söylüyorlar | Üçüncü aday seçildi. Token dizisi değişti, ikinci sıradaki kaynak yoluna ulaşılamadı. |
| C · Kök ve türetme | her bakımdan yerindedir | Yer + iyelik + bulunma yerine yerinde sıfatı seçildi. Kaynakla eşleşti. Dizi beş kimlikten üçe indi. |
| C · Kök ve türetme | Katılmayan arkadaşlar da olabilir | Kat- ve edilgenlik yerine katıl- kökü seçildi. Kaynakla eşleşti. Dizi dört kimlikten üçe indi. |

A grubunda 3/3, B grubunda 0/4, C grubunda 2/6, D grubunda 0/3 yeni eşleşme var. D grubunda değişiklik yapılmadı. Kimlik karşılaştırması DEV’de referansın mevcut olduğu 400 konumda 389’dan 390’a, webde 103 konumda 98’den 99’a yükseldi. DEV’de adayın olası kodlamalarından herhangi biri kabul edilir. Webde kaynak dizisiyle birebir uyum aranır. Sadece iki kazanımda fiziksel dizi iyileşti.

## Koruma ne kadar sınandı?

484 kazanım (yerel kayıt) içinde 25 benzer kontrolün (yerel kayıt) tamamı dahil 90 konumda kurallar karşılaştırılabilir rakip buldu. Bunların 79’u DEV, 11’i web konumu. Kanıt yetersiz olduğu için hiçbiri değişmedi. Diğer 394 konumda uygulanabilir rakip yapısı yoktu. Her iki kümede de sonuç ve kimlik dizileri P185 ile aynı.

| Karşılaştırma dalı | Rakip bulunan koruma | Benzer 25 içinde | Değişen koruma |
|---|---:|---:|---:|
| A · Sağ ad başı | 0 | 0 | 0 |
| B · Kişi ve çoğul | 35 | 5 | 0 |
| C · Kök ve türetme | 48 | 11 | 0 |
| D · Cümle görevi | 13 | 13 | 0 |

Altı korumada B ve C birlikte çalıştı. Satırlar toplanmamalı. “Tutulmayan” edilgen okumasını korudu. A için korumalar arasında -DIK içeren 10 konum bulunsa da hiçbiri aynı yöndeki ad → sıfat-fiil karşılaştırmasını etkinleştirmedi. C içinde de “yerindedir” ile aynı değerlendirme yapısında bir koruma yoktu. Bu iki yapıda yeni doğru örnekler bulmak öncelikli.

## Açık sorular

Aşağıdaki yorumlar ajan değerlendirmesidir. Etiketler değiştirilmedi.

- “Ettiklerini” için P185 çoğul ad ve üçüncü çoğul iyelik, P546 ayrı çoğul eki olmadan üçüncü çoğul iyelik, kaynak ise çoğul ad ve üçüncü tekil iyelik istiyor. P250’de aynı cümledeki “aldıklarını” için kaynak çoğul ad ve üçüncü çoğul iyelik veriyor. Koşutluk iki yapının etiketinin aynı olacağını garanti etmiyor. Bu değişikliği kazanım sayma.
- “Vardıklarını” için koşutluk işareti boş. P250’de aradaki saat sayı olarak geçiyor. Ayrıca “FP ve DYP’den” içindeki “ve” P546’nın taramasını kesebilecek bir sınır. İz ilk durma nedenini göstermiyor. “Beklediklerini” ile kaynakların çoğul tercihleri de farklı.
- “İster … ister …” örneğinde iki öbeğin aynı hâli ve ayrı yüklem koşulu birlikte doğrulanmadı. P225’te ilk “İster” bağlaç, “kartınızdan” ayrılma hâlinde, “biriktirin” emir, “Hesabı’nızdan” ise BPE. Bu son kayıt A1’de aday olmadığını kanıtlamaz. P546 hangi komşu kanıtının eksik olduğunu kaydetmedi.
- “Sandıkları” için ilk olası ad “vadesi” seçildi. “Vadesi olmayan borçların” içinde daha uzaktaki “borçların” da incelenmeli. “O”, “kemerini”, “alanınızda” ve “Kırmızı” gibi örneklerde kaynak tercihine zorlamak dilsel açıdan riskli.

## P547 önerisi

Önce A ve C’de kazanım getiren üç karar biçimini sabit tutarak mevcut TRAIN arşivinde aynı yönde rakip taşıyan, özellikle ilk tercihi doğru olan örnekleri topluca bul. Daha önce görülmemiş kökleri ve farklı belgeleri ayrı göster. P546’nın 515 konumunu regresyon grubu olarak izle. Ek olarak “ettiklerini”, “vardıklarını” ve “ister” için ilk kesilme nedenini ve aynı aday üzerindeki kanıtları kaydet. Eğitim veya kalibrasyona geçmeden önce kazanım ve kayıpları ayrı say.

## Denetim kapsamı

20261223T042144430688Z koşusunun 331 kaynak ve 13 paket dosyası, 54 sınama kaydı, 11 çıktısı ve öneri makbuzu doğrulandı. 515 adres P545 ile yeniden karşılaştırıldı. Kapalı TEST kullanılmadı. P546 önerileri P185’in yanında incelendi. Yeni A2 kararı, eğitim, üretim değişikliği veya BPE’ye dönüş uygulanmadı. Bu iki panel geliştirme sırasında görüldü. Genel TürkTokenizer doğruluğu veya BPE karşısında dil modeli kazanımı ölçülmedi.
