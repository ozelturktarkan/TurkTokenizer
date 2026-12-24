# P425 · Koşu incelemesi

18 Aralık 2026 · Koşu sonucu (yerel kayıt) · 1.845 bağın tablosu (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json)

**Yapısal süzgeç üç aday bıraktı.** Cümleleri okuduğumda iki bağı makul, birini yanıltıcı buldum. Üçünde de rakip morfolojik yollar var. Bunlar ajan değerlendirmesi. Hiçbir bağ otomatik kabul edilmedi.

## Üç adayın bağlamı

| Adres | Önerilen bağ | Cümledeki kanıt ve değerlendirme |
|---|---|---|
| 3.156.16/0 → 1 | Bizim → düşüncemiz | “Avrupa’da ve Amerika’da” iki bulunma hâlli yer adı. “Bizim” ile “düşüncemiz” birinci çoğul kişide uyumlu. İlişki makul, başın kökü için iki yol açık. |
| 3.255.43/3 → 4 | teröristlerin → liderlerini | “ABD’den ve Irak’tan” ayrılma hâlli iki yer adı. “Liderlerini” nesne olarak okunabiliyor. İyelik ilişkisi makul, sayı ve kişi çözümü tekilleşmiyor. |
| 1.8.386/7 → 8 | için → başlarına | “Sefilliğe ve tekdüzeliğe” yönelme hâlli bir eşgüdüm. Fakat “dışa yansıtmadıkları için” neden bildiriyor. “Başlarına bir iş gelmemişti” ayrı bir yapı. “İç” adına ilgi eki getirerek kurulan bağ burada yanıltıcı. |

Son örnekte bağlacın tamlamanın dışında kalmasıyla yerel ilgi bağının doğruluğu ayrı sorular. Kayıtta altı uyumlu aday çifti var. Hepsi “iç” tabanını kullanıyor. P21 önbelleğinde “için”in ilgeç yolu da mevcut. [P420’nin ilgeç denetimi](../p420_tamlayan_turu_kisi/uyum.py) önceki sözcükte -mak / -mek, iki ucun bitişik olması ve başta belirli bir belirtme alternatifi arıyor. “Yansıtmadıkları için başlarına” bu kapsama girmiyor.

## Bağlaç engelinin etkisi

- 1.845 bağ, 1.821 tekrarsız bağ, 1.736 cümle kaydı, 1.712 farklı içerik, 249 belge ve 1.505 aday kök yazımı doğrulandı.
- Yalnız eşgüdüm engelinin kaldırıldığı koşullu hesapta TK 1.809, ZED 1.825, EK 1.824 bağı açık bırakıyor. Son durumda 21 bağ askıda. Bunların 15’inde mastar ve ilgeç, altısında yalın ad ve ilgi rekabeti var.
- İki ayrı tamlama olasılığı 6 bağda, ortak baş 32, ortak tamlayan 57, tamlama dışı eşgüdüm 4 bağda gözlendi. 11 bağda işaretler çakıştı. 1.735 bağda dar kurallar yeterli kanıt bulamadı.
- Dört dış eşgüdümden “iki veya üç paşanın türbesi” örneğindeki “paşanın → türbesi” önceki rakip baş uyarısı nedeniyle elendi. Kalan üçü yukarıdaki inceleme adayları. Tüm aday yollarının uyuştuğu örnek sayısı sıfır.
- Üç paralel tamlama çiftinin elenme nedenleri farklı. “Ayın başı veya ayın sonu” için ilk tarafta yalın ad uyarısı sürüyor. “Sütunun üstünde ve satırın sol tarafında” için sağda eski rakip baş var. “Onun Venüs’ü ile sizin Mars’ınız” için “ile” birden fazla türde okunabiliyor. Bu elemeler bağların hatalı olduğunu kanıtlamaz.

## Önceki kontroller

Dar gruptaki 21 hedefin 15’i yalnız engeli kaldırma hesabında açık, altısı askıdaydı. Hiçbiri yapısal aday olmadı. “Dizin hizmeti” 2.1.3367/0 → 1 için TK askıda, ZED açık, EK tekrar askıda. “Denetlemek isterseniz” ile ikinci çoğul kişi uyuşmazlığı koşullu hesapta tek karar değişikliğini oluşturdu. Ana grubun dışındaki 23 açık ve bir askıda bağ P424 ile eşleşti.

## P426 önerisi

“için” yazımının sol uç olduğu **143 bağlantıyı** aynı incelemede ele alalım. Bunlar 141 farklı içerikte ve 36 belgede. Mevcut ilgeç uyarısı koşullu hesapta 15’ini askıda tutuyor, 128’i açık kalıyor. Bu sayıların hiçbiri hata sayısı olarak yorumlanamaz.

Önce “açıklamak için”, “yeltenmemesi için”, “söylediğim için” ve “yansıtmadıkları için” gibi farklı fiilimsi yapılarını ayrıştıralım. Ardından “için”in ilgeç yolunun, ilgi veya iyelik taşıyan “iç” okumalarıyla nasıl yarıştığını sınayalım. Yalnız yazıma dayalı toplu engel koymayalım. Örneğin “İçin rahat olsun”daki iyelik ve “Su için”deki emir okumaları ayrı kontrol olarak kullanılabilir. P425’teki iki makul ilişkiyi koruma kontrolünde tutalım.

## Doğrulama

[Denetim betiği](kosu_denetimi.py) deney modüllerini çağırmadan P424 adreslerini, 186 kaynak ve 12 paket dosyasını, beş koşu çıktısını, TSV satırlarını, grup toplamlarını ve kontrolleri karşılaştırır. [Koşu makbuzunda](runs/20261217T234057424292Z/receipt.json) 65 yapısal sınama kayıtlı. [İnceleme makbuzu](kosu_inceleme_makbuzu.json) ayrı tutuldu.

Koşu yeniden başlatılmadı. Bu bir geliştirme incelemesidir. P21 ve modeller değişmedi. Eğitim yapılmadı, kapalı TEST kullanılmadı.
