# P529 · Yöntem ve sayım

## Karar ve ölçümün ayrılması

Temel, P528’in 20261222T180443265856Z koşusundaki ek kararıdır. Hazırlık, P528 inceleme makbuzunu, 23 çıktısını, kaynak ve paket özetlerini, alt grupların adres ve sütunlarını doğrular. Kullanıcı koşusu P21 kilidini doğruladıktan sonra yerel TRAIN kayıtları, P501 gözlemleri ve P508 adayları üzerinden önceki kararları yeniden hesaplar. Her cümlenin uygun konumları ve bütün eski karar alanları P528 izleriyle karşılaştırılır.

Yeni karar işlevi P526 dar koşulunda K16.2 dalının fiil köklü, PART_FUT içeren ve sıfatla biten tek önerisi bulunan bütün konumlara uygulanır. Etkinlik, P527’nin rakipleri ayırdığı 1.014 konumla aynıdır. Yeni işlevin girdileri ham komşular, donmuş adaylar, izinli yollar ve önceki kararların kanıtlarıdır. Kaynak etiketi, inceleme adresi, kaynak grubu ve seçici sonucu bu işleve girmez. Grup listeleri hazırlık ile ölçümde kullanılır. P435 referansıyla karşılaştırma karar izleri kapandıktan sonra yapılır.

## Bir taramada beş koşul

| Koşul | Ölçülen karar |
|---|---|
| ek28 | P528 ek önerisi |
| kapali29 | P528’in iyelikli tamlayan ve bulunma hâli gerekçesi kapalı. Yalnız bu gerekçeyle değişen konumlar P527 ek yoluna döner. |
| bag29 | Aynı gerekçeye edilgenlik, iyelikli eylem adı ve ardından gelen sıfat-fiil koşulu eklenir. |
| dar29 | Bağ koşuluyla birlikte daha güçlü sayılan öbek ve yargı işaretleri sınanır. |
| ek29 | Dar kararlar korunur. Daha belirsiz bağlamlar da rakip yollarla karşılaştırılır. |

Kapalı koşul bağımsız bir karşılaştırmadır. Diğer üç koşul P528 ek temelinden başlar. İki bulunma örneğinde P528’in değişim gerekçesi önce yalıtılır. Solda üçüncü kişi iyeliği ile ilgi aynı ad yolunda, sağda bulunma hâli ad yolunda doğrulanır. Bağ koşulu, edilgen gövdeyi izleyen bulunma hâlindeki addan hemen sonra üçüncü kişi iyeliği alan bir -ma/-me eylem adı ve sonraki sözcükte -an/-en sıfat-fiili arar. Araya noktalama veya bağlaç girdiğinde zincir kurulmaz. P527’nin adlaşmış yoluna dönüş, yalnız izinli ve özgünse mümkündür.

- “Günlük verilerinin depolanacağı sürücüde bulunması gereken…” örneği P528’deki tek kayıptır. “Konseptinin olacağı projede” aynı gerekçeyle geri kazanılan eştir. Hedef, birinciyi geri alırken ikinciyi korumaktır. İkisi de daha önce incelendiğinden bu karşılaştırma bir geliştirme sınamasıdır.
- Diğer konumlarda P526 penceresiyle solda üç, sağda beş sözcüğe kadar ilk ad, çekimli yüklem ve fiilimsi izlenir. Grup ve bitişiklik sınırları aşılmaz. Hemen sağdaki bağlaç yalnız sınır işaretidir. Aynı sözcükteki rakip okumalar ikinci bir konum sayılmaz.
- Dar koşulda özel adla başlayan yeni öbek, birinci tekil kişi ile işaret öbeği, türemiş iyelikli baş, eylem adı, kişi işareti ile sağdaki ikinci yüklem gibi kanıtlar sınanır. Ek koşulda kişi ve genişleyen öbek, bağlaçta biten olası yargı, sonraki fiilimsi veya yüklem ve soru parçacığı da karşılaştırılır.
- Soru parçacığı üzerindeki kişi bilgisi tek başına sıfat-fiil kanıtı değildir. Açık özneyle uyumlu parçacık bulunduğunda sıfat-fiile dönüş yalnız ek koşulda sınanan bir varsayımdır. “Sen de gelecek misin?” ve araç adı okumaları kaynak incelemesinde ayrıca görünür. Etiket değişmez.
- Öneriler P526 sıfat-fiili ve P527’nin ayırdığı özgün çekimli, adlaşmış veya başka köklü rakiplerle sınırlıdır. İlgili kişi, kök ve ek zinciri aynı yolda aranır. Yeni aday üretilmez. Tek rakip bulunamazsa veya kişi kısıtı geçişi engellerse temel öneri sürer. Yeni kayıplar saklanmaz.

## Gruplar ve sayaçlar

| Ayrık ana gruplar | Konum |
|---|---:|
| Önceki uyuşmazlıklar | 455 |
| Etkin koruma | 557 |
| Etkin kök eksikliği | 2 |
| Sabit koruma | 6.127 |
| Diğer ana konumlar | 4.472 |
| **Dört dal** | **11.613** |
| Dış karşılaştırma | 284.294 |
| **Uygun TRAIN** | **295.907** |

1. 455 hedefin 285’i çekimli, 151’i adlaşmış, 18’i başka köklü ve biri sıfat-fiil kaynak yoluna sahiptir. Aynı 455 konum geçmiş kayıtlar bakımından 433 önceki hedef, P528’de açık kalan 15 ve yedi eski çoğul baş kaybıdır. Bu iki dağılım ayrı ayrı toplanır.
2. Net değişim 455 hedefteki düzeltmelerden 6.684 korumadaki kayıplar çıkarılarak hesaplanır. Önceki yanlış yolu sürdürme, farklı yanlış, doğruya dönüş ve yeni kayıp ayrı sayılır. “Depolanacağı” 455’in, “olacağı” 557’nin içindedir. İki kök eksiği puan dışıdır. 6.127 sabit eşleşmede ve 284.294 dış konumda değişiklik tutarsızlık sayılır.
3. 14 çoğul baş ve 14 kaynak inceleme örneği ayrı tablolarda izlenir. 100 çelişki, 17 eski risk, 1.834 kişi, 41 zarf, 257 seçici eşleşmesi, dokuz eski kaynak örneği, sekiz etiket farkı, beş eski eksik, 33 açık ve 452 diğer eski yanlış da denetlenir. Örtüşen kontroller genel sayılara eklenmez.
4. 25 çıktı makbuzda doğrulanır. Tüm koşullar `etkin_1014.tsv`, `odak_455.tsv`, `koruma_6684.tsv` ve `bulunma_2.tsv` içinde karşılaştırılabilir. `degisimler.tsv` ve `kayiplar.tsv` ek koşula aittir. Kural, gerekçe ve kanıt alanları yeni bağlam kararını açıklar. Kapalı karşılaştırma ayrı yol sütununda ve gerekçe özetinde yer alır.

Ana referans 7.632 puanlanabilir tek öneride 6.684 kaynak eşleşmesidir. 295.907 sayısı tarama kapsamıdır. Daha önce görülmüş TRAIN üzerindeki oranlar bağımsız model başarımı ölçmez. Eğitim, kalibrasyon ve kararlı sürüme aktarım yapılmaz.
