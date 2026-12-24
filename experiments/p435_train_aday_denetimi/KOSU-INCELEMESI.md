# P435 · Aday eksikliği, öneri ve bağ bir arada

[Koşu makbuzu](runs/20261218T022834536004Z/receipt.json) · [Sonuç](SONUC.md) · Konumlar (yerel kayıt) · Bağ tablosu (yerel kayıt) · İki uç denetimi (yerel kayıt)

## Karar

**Tamlayan ve baş uyumunu tek başına zorunlu kural yapmayalım.** Daha önceki iç önerilerle iki uçtan karşılaştırılabilen 332 bağda, 40 kez hem sol hem sağ öneri kaynakla eşleştiği halde önerilen iki yol aynı tamlama çiftinde bulunmuyor. Bu çiftlerden birini zorla seçmek iki sözcükten en az birini referanstan uzaklaştırır. Karşı yönde ise altı bağda referans çifti mevcutken öneri çifti uyumsuz. Altısında da birden çok uyumlu çift var. Tek başına uyum şartı hangi çifti seçeceğimizi söylemiyor.

### Kaynak ve aday sınırı

306.349 kaynak sözcüğünden 300.059’u bire bir karşılaştırılabildi. Kalan 6.290 konumun 4.275’i morfolojik birim dışında, 863’ü bölünmüş, 59’u sınırda, 861’i etiketsiz ve 232’si desteklenmeyen temsilde. Karşılaştırılanların 287.390’ında (%95,78) kaynak anahtarı P21 adaylarında. Bu oran tam hizalı ve karşılaştırılabilir TRAIN alt kümesine koşulludur. Kabul oranı veya bağımsız başarı değildir.

Adayda bulunmayan 12.669 hedefin 4.619’unda küme boş. 2.749’unda farklı kökler, 4.427’sinde aynı kök ve farklı tür, 874’ünde aynı kök ve türle farklı yol var. Kaynak temsilini ve aday listesini uzlaştırmadan bunları tek bir sözlük sorunu olarak değerlendirmeyelim. P21'in iç öğrenme bölümündeki tarihsel 11.535 açığın 205’i zaten geri kazanılmıştı. Kalan 11.330 içinde 200 desteklenmeyen etiket ve 11.130 karşılaştırılabilir eksik yol var. İç geliştirme bölümündeki 1.539 eksikle birlikte 12.669’a ulaşılıyor.

### Eski eğitim örnekleri

P21'in 210.096 kayıtlı sıralayıcı örneği, 210.010 doğrudan eşleşmiş çok adaylı hedefle 86 izdüşümden oluşuyor. 944.360 aday satırı denetlendi. P20’nin fiziksel tanıklı 128 izdüşümünden 99’unun çekirdeği P424 sözcük önbelleğinde mevcut. Kalan 29 çekirdek için bu önbellek tek başına yeterli değil. Bunların 17’sinde ayrıca kayıtlı P21 örnek anahtarları var. 12’sinde bu ikinci kayıt da yok. 29 örnekte P20'nin tarihsel kaydı korundu, fiziksel yollar yeniden üretilmedi. Bunları boş aday gibi saymadım.

P21’in tam ve iç başvuru tablolarındaki 300.419 ile 269.104 hedefin sıklıkları yüzey ve anahtar düzeyinde birebir eşleşti. İlk sayı 300.059 doğrudan karşılaştırılabilir sözcüğe, 232 desteklenmeyen temsil ile 128 izdüşüm eklenerek elde ediliyor. Bu sırada P15'in 55 eski düzeltme kaydı korundu. Yeni etiket yazılmadı.

### İç öneriler ve P434 uyarıları

Önceden puanlanan 32.385 iç kayıtta 28.946 öneri kaynakla aynı. 746 öneri, referans yolu mevcut olmasına rağmen farklı. Ayrıca 1.539 aday eksikliği ile 1.154 kapsam dışı kayıt var. Bu sayılar seçicinin iç geliştirme önerilerine ait. A2'nin neyi kabul ettiğine bakılmadı.

[İki uç karşılaştırması](iki_uc_denetimi.py) P434'ün 3.532 bağında 343 kayıtlı iç öneri çifti buldu. 10 bağda bir uçta referans yoktu, bir bağda bir uç kapsam dışındaydı. Kalan 332 bağ 50 belgeden geliyor. Şu tablo iki sözcük için kayıtlı öneriler ile kaynak anahtarlarının P434 çiftleri arasındaki yerini gösteriyor.

| İki yolun aynı çiftte bulunması | İki öneri de kaynakla aynı | En az biri farklı |
|---|---:|---:|
| Kaynak ve öneri çiftleri kümede | 268 | 12 |
| Yalnız kaynak çifti kümede | 0 | 6 |
| Yalnız öneri çifti kümede | 0 | 4 |
| İkisi de kümenin dışında | 40 | 2 |

24 uyuşmazlık 15 belgede. 16’sında sol, sekizinde sağ öneri farklı. Hiçbiri 34 uyarı içinde değil. Ancak 34 uyarıdan yalnız biri bu iç kesitte bulunuyor. Buradan uyarıların genel başarımı çıkarılamaz. “Senin ışığını” kişi uyumunun yararlı olabileceği bir örnek. “Olayların bayanları korkuttuğunu” örneğinde ise mevcut kaynak iyelikli bir yol, kayıtlı seçici belirtme hâli öneriyor. Bağlamda korkutanın “olaylar”, nesnenin “bayanları” olması mümkün. Etiket farkı tek başına dilsel hata kararı vermiyor.

### Bağ türlerine göre karşı örnekler

- 3.532 bağın 2.779’unda kaynak anahtarları aynı çiftte. 128 bağda iki uç birlikte karşılaştırılamıyor. Yalnız bir olası çift olan bağlar arasında bile 172 karşılaştırılabilir örnekte kaynak çifti uyuşmuyor.
- 34 uyarının sekiz adılında sağ referans adıl. 19 sağ referans niteleyici kümesinde, altısı üçüncü kişi iyelik kümesinde. “İşinin ehli”nde kaynak belirtme hâli. Üç “yerinde” çiftinde dış hâlli iyelik kaynakla uyumlu. Beş “çoğu” kaydı belirleyici etiketli. Bu etiketler karar kuralı üretmek için otomatik olarak değiştirilmedi.
- Sol rakip ve sağ dış hâlin kesiştiği 86 bağın 79’unda yalnız sağdaki yol, dördünde iki yol da aday çiftlerine uyuyor. Sağdaki iyelikten sola kesin bağ çıkarmanın riski burada görülüyor.
- P429’un 29 ayrı kontrolünde sol sözcük “için” her defasında ilgeç etiketli. Sağ uçların 13’ü aday çiftinde var. Üç adıl ile dört niteleyici uyarısı sağ kaynak anahtarlarıyla eşleşti. Sözcük başına birden çok geçerli yorum olabileceği için bu sonuç bir sözdizimi doğruluk ölçüsü değil.
- P417'nin 52 eski aday eksikliğinde kayıtlı aday kümesi boş. Üç yazım önerisinde “Düzenleyici'nde” etiketsiz, “Güvenlilirlik” adaysız, “giderken” çok adaylı. Bunlar ayrı kontrol grubu olarak kalıyor.

## Denetim ve sonraki adım

Koşu bir kez tamamlandı. İlk son denetleyici, P21'in cümle sonuna yazdığı izdüşümleri ham token sırasıyla karşılaştırdığı için 1.3.256/12 adresinde durdu. [Güncel denetleyici](kosu_denetimi_v2.py) cümle ve sözcük adresiyle eşliyor. 68 cümlede kayıt sırası gerçekten farklı. Kontrol adıyla koşu adını ayrı tutarak rapor bağlantılarının da doğru dosyaya göre sınanmasını sağladım. İlk denetleyici hazırlık makbuzunda kaldı. Yeniden denetimde kosu_denetimi_v2.py kullanılmalı. Koşu ve sonuçlar yeniden üretilmedi.

451 kaynak, 13 paket dosyası, yedi çıktı, 20 sınama, 364.498 konum ve ayrı kontrol kümeleri doğrulandı. [Denetim kaydı](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

P436’da mevcut iç bölümün eğitim tarafına göre görülmeyen yüzey, kök ve yol ayrımını ölçelim. Belge ve içerik örtüşmesini, eğitim örneği ile sözlükte bulunmanın farkını ve ayrı hata türlerini gösterelim. Bu bir veri hazırlığıdır. Etiket, sürüm, sözlük ve modeller sabit. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
