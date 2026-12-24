# P513 · İyelik için ek bağlam

**P513, ertelenmiş 12 konumun dokuzunda kaynakla aynı kişiyi önerdi.** P512’deki 51 uyum 60’a çıktı. Yeni uyuşmazlık yok. Önceki 10 uyuşmazlık hâlâ açık.

[Koşu raporu](SONUC.md) · 18 ana konum (yerel kayıt) · 11 ek ipucu (yerel kayıt) · [Denetim sayıları](kosu_incelemesi.json)

## 231 konumda sonuç

| Ölçüm | Kişi önerisi | Uyum | Uyuşmazlık | Doğrudan bağ yok | Çekimser |
|---|---:|---:|---:|---:|---:|
| Yakınlık | 79 | 63 | 11 | 5 | 152 |
| P512 | 63 | 51 | 10 | 2 | 168 |
| Yalnız ek ipucu | 11 | 11 | 0 | 0 | 220 |
| P513 | 72 | 60 | 10 | 2 | 159 |

Ek kuralın 11 ipucundan ikisi “misafirinin bunaklığından, zavallılığından” ve “hayatımızın sahteliğini, ikiyüzlülüğünü” örneklerindeki eski önerilerle örtüştü. Diğer dokuzu yeni. 213 karşılaştırmada kişi önerisi değişmedi. P513, P512’nin dolu önerilerini tasarım gereği koruyor. Bu hem önceki 51 uyumu hem de bulunma hâlindeki 10 uyuşmazlığı taşıyor.

**Yakınlık üç fazla uyum yakalıyor.** Buna karşılık yakınlıkta bir fazla uyuşmazlık ve doğrudan karşılaştırılamayan üç fazla öneri var. Erteleme grubu önceden yakınlıkla üçüncü tekilde uyuşan örneklerden seçildi. Ek ipucu yalnız üçüncü tekil üretiyor. 9/12 bu dar gruptaki geri kazanımı ölçer. Bağımsız başarı veya kişi ayrımı oranı olarak kullanılamaz.

## Hangi bağlamlar işe yaradı?

- İşaret zamiri ve yüklem birlikte üç yeni uyum sağladı. “Bunun gerekliliğini de biliyordu”, “bunun iyiliğini versin” ve “Bunun doğruluğunu da bilmiyoruz” örneklerinde öznenin kişisi değişse bile dış iyelik üçüncü tekil kaldı.
- “Fedakarlığın kutsallığını öne sürerek”, “kadının güzelliğine karşı koyamamış” ve “şairin saflığından doğan sonuçları” örneklerinde sağdaki eylem veya fiilimsi ipucu verdi.
- “Koltukların yumuşaklığını”, “Resmin parlaklığını” ve “müşterilerin memnuniyetsizliğinin de etkisiyle” örneklerinde sıralama ve tamlama yapısı ipucu verdi.

Üç konumda erteleme sürdü. “Havadisin asılsızlığına” ardından parantez açılıyor. “Satırın yüksekliğini” için ilgili eylem kayıtlı iki sözcüklük sağ pencerenin dışında kalıyor. “Basın düşüklüğünden” örneğinde “basın” yalın ad da olabiliyor. “Basınç” biçimine otomatik dönüşüm yapılmadı.

Dört bağlam kontrolünde yeni kişi önerisi yok. “Bilgisayarın … kapanmasını” ve “sözleşmesinin … sona erdiği” bağlarında “kendiliğinden” iyelik almadı. “Rus okuru için” ilgeç olasılığı ile “senin hayranlığına hatta bütün dünyanın hayranlığına” ikinci öbeğindeki kapsam belirsizliği korundu.

İki türetme örneğinde (yerel kayıt) son iki olay ve son tür eşleşti. “Güvenilirliğini” için güven ve güvenilir, “kaçınılmazlığından” için kaçın ve kaçınılmaz tabanları farklı. Kaynak anahtarları P21’de var. Doğrudan türetme bağlantısı bulunmadığı için ikisi de 60 uyumun dışında.

## Kayıt ve düzeltme

İlk koşu (yerel kayıt) 63 yapay sınamayı ve taramayı tamamladıktan sonra TSV denetiminde durdu. Üç dizi alanı Python metni olarak kaydedilmişti. P513’e özgü yazıcı artık `source_tail`, `via_roots` ve `matching_edges` alanlarını JSON biçiminde kaydediyor. Denetim üç alanı da kaynak kayıtlarla karşılaştırıyor.

İlk kayıt ve ilk hazırlık (yerel kayıt) korundu. Düzeltme kaydı (yerel kayıt) özgün koşu ile [yeni makbuzu](runs/20261221T221703690943Z-r1/receipt.json) ilişkilendiriyor. 13 çıktının 12’si bayt düzeyinde aynı. İki satırdaki üçer hücrenin yalnız yazımı değişti. İzler, sayaçlar, sonuçlar ve bütün anahtarlar aynı. Deney ve yapay sınamalar tekrar çalıştırılmadı.

752 TRAIN cümlesinde 807 adres, 89 öneri, 3.514 kaynak ve 17 paket dosyası denetlendi. 69 doğru seçimin (yerel kayıt) dördü ana, 21’i karşılaştırma grubunda ve 44’ü diğer adreslerde. Sekizinde kişi önerisi kaynakla uyumlu, 61’inde öneri yok. Eski anahtarlar sabit tutuldu. [P21](../early/P021/README-STABLE.md), eğitim etiketleri ve üretim değişmedi. P503 kararı (yerel kayıt) geçerli. Yeni eğitim, kalibrasyon, ağ sorgusu veya kapalı TEST kullanımı yok. Bu bir iç geliştirme incelemesi ve ajan taslağıdır.

## P514 önerisi

Kalan üç ertelemeyi koruyup ek ipucunu bu 807 adresin dışındaki mevcut TRAIN adaylarında topluca denetleyelim. Kapsamı ve yanlış üçüncü kişi yönelimini görmek için kaynakta ikinci tekil ve üçüncü tekil olan konumları ayrı raporlayalım. Aday çifti bulunmayanları ve kaynak yolu eksiklerini ayrı sayalım. Eski 231 kişi konumu ve 69 doğru seçim karşılaştırma için saklansın. Bu çalışma iç geliştirme verisiyle sınırlı kalır.
