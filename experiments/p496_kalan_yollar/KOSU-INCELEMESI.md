# P496 · 12 adreste bağlam ve tercih maliyeti

**Bağlamı koruyalım.** 12 adreste toplam 40 yol 25’e indi. Yedi adreste küme daraldı. İkisinde tek yol kaldı, beşinde birden çok yol canlı, diğer beşinde seçenekler aynı. “Kayıplarımız” iki pakette olduğundan 13 iz 12 adresi temsil ediyor.

| Görünüm | Tek | Çoklu | Kaynak desteği | Kök ve ilk türetim | P484 desteği |
|---|---:|---:|---:|---:|---:|
| P495 sıfat | 0 | 12 | 7 | 12 | 11 |
| Bağlam | 2 | 10 | 7 | 12 | 11 |
| Son etikette CONV_KEN | 4 | 8 | 7 | 12 | 6 |
| Doğrudan gövde | 7 | 5 | 5 | 8 | 11 |
| Türetim | 7 | 5 | 7 | 10 | 9 |

P484 için 11 soru var. “Kapatırken” bu grubun dışında. Bağlam görünümünde P484 ile beş yol kümesi tam eşleşiyor. 11 sorunun her birinde en az bir P484 yolu korunuyor.

## Tek yol kalan iki adres

- “Aşağı doğru hiç inmeyeyim” için yön ve birinci tekil istek, in- fiilini destekliyor. Kaynakta aynı kökten eylem adı, yönelme, ek fiil ve kişi var. Ayrım kip ve ek dizisinde.
- “Gereksinimlerinin karşılanmadığı ve karşılanamayacağı ortamlar” içinde iki fiilimsi aynı çoğul adı niteliyor. Karşıla- ve edilgenlik korundu. Öneri sıfat, kaynak ad ile bitiyor.

İki kaynak yolu da önceki kümenin dışındaydı. Bu iki adresi otomatik doğru veya düzeltilmiş etiket saymıyorum.

## Kalan 10 adresi neden koruyoruz?

Beş durumda (yerel kayıt) “çocuk” için ad, “küçük” için sıfat, “yaşındayken” için üçüncü kişi iyeliği desteklendi. Üç büyük harfli örnekte özel ad ayrıca duruyor. CONV_KEN zorlanırsa beş P484 desteği kayboluyor. Başka iki “kapatmadan”, bir “kapatırken” ve bir “bulunmadan” kaydında gövde ile çatı yarışıyor. “Kayıplarımız”da doğrudan ad P484’e, adlaşmış sıfat kaynağa uyuyor.

Doğrudan gövde tercihi “kapatırken” ve “kayıplarımız” için tam kaynak desteğini, iki “kapatmadan” için kısmi gövde desteğini kaybettiriyor. Türetme tercihi “inmeyeyim” ve “kayıplarımız” için P484 desteğini, “inmeyeyim” ve “bulunmadan” için gövde desteğini kaybettiriyor. Kayıp tablosunda (yerel kayıt) aynı adresteki kayıplar bir satırdadır.

## Bir sonraki denetim

P495 sıfat görünümü taşındığında 5.966 ayrı adreste 293 dolu öneri, bunların içinde 283 tek ve 10 çoklu öneri bulunuyor. Bu 283 sayısı bağımsız doğruluk ölçüsü değildir. 389 sorunun yedisi daraldı, 382’si aynı. 24 çiftte ayrışma yok. İki hareket ve beş erteleme dahil 60 kontrol değişmedi.

P497’de 26 eski dalı (yerel kayıt) kayıtlı kanıtlarıyla ortak ölçüme taşıyalım. Aynı adresteki farklı görevlerin adaylarının uyuşup uyuşmadığı ayrı ölçülsün. Eski 539 kaydın 310 adresini ve 3.532 bağlantıyı birbirine ekleyerek başarı sayısı üretmeyelim. P496’daki 10 çoklu öneri ve altı açık ilişki (yerel kayıt) koruma grubunda kalsın.

12 adres (yerel kayıt) · [Koşu](runs/20261220T220311156450Z/receipt.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json) · Yol haritası (yerel kayıt)

20261220T220311156450Z koşusunda 2.839 kaynak, 15 paket dosyası, 11 çıktı ve 38 yapay sınama kaydı doğrulandı. Deney tekrarlanmadı. TRAIN üzerindeki bu ajan incelemesi P21’i veya etiketleri değiştirmedi. Eğitim, kalibrasyon, üretime geçiş ve kapalı TEST kullanımı yok.
