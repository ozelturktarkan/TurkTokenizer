# P458 · K03.3 · Tür bildiren ad ile tamlama başını bulma

## Önceden ayrılan konumlar

[P457 incelemesindeki](../p457_ad_sahip_sayisi/KOSU-INCELEMESI.md) 17 adresin tamamı korunur. Ana grupta dokuz cümlede 15 konum, iki ayrı kontrolle birlikte on cümlede 17 konum bulunur.

| Sol ve sağ taban | Ana | Kontrol |
|---|---:|---:|
| günlük + dosya | 10 | 0 |
| performans + veri | 3 | 1 |
| günlük + veri | 1 | 1 |
| geçmiş + veri | 1 | 0 |

Ana grupta 12 sol kaynak anahtarı sıfat, üçü ad gösteriyor. Sağdaki adın iyelikli olması, sol sözcüğün türüne tek başına karar vermez. Sözcük düzeyindeki kaynak anahtarları öbek ilişkisini bağımsız olarak etiketlemiyor. Bu çalışma aynı TRAIN belgesinde bir geliştirme denetimidir.

## Algoritma

P453’ün 84 dondurulmuş cümlesindeki 1.220 sözcük için [öbek adayları](bag.py) çıkarılır. Hedef adresleri, kaynak etiketleri ve eski öneriler karar işlevine girmez. P416’nın 55 ayrı kontrol adresi geçilmez. P456’da ayrılan iki kontrol, diğer konumlara tanık sağlayamaz. İki kontrolün kendi adayları aynı algoritmayla değerlendirilir. Kaynak anahtarları yalnız [ölçümde](olcum.py) açılır.

1. **Koşullu biçim.** Bitişik iki sözcük aynı grupta, aramaları tamamlanmış ve adayları dolu olmalıdır. Solda doğrudan yalın ad aranır. Ad, sıfat ve ilgi seçenekleri ayrı kaydedilir. İlgi eki rakibi varsa K03.3 durur. Sağda doğrudan ad, isteğe bağlı çoğul, üçüncü kişi iyeliği ve varsa tek dış hâl aynı anahtarda aranır. Bulunma hâlinden sonra sıfat veya zamir yapan -ki korunur. Bu yollar P416’nın K03.3 koşullu adaylarıyla kesiştirilir. İlk aşama bağın tek başına doğrulandığı anlamına gelmez.
2. **Öbek sınırı.** “Dosyasındaki” örneğinde iyelikli baş -ki’den önce yer alır. Yalın iyelikli adayın hemen sağında başka bir iyelikli baş bulunursa son baş kararı ertelenir. İlgi hâlli iç başın ardından en fazla iki niteleyici veya belirleyici geçilerek dış baş aranır. Baş bulunmazsa ilgi bağlantısı açık kalır. Çekimli eylem, noktalama, birim sınırı ve ara belirtme adayı atlanmaz.
3. **Ortak koşul.** Sınırı uygun çiftin yalın sol adında sıfat, fiil, zamir, zarf veya bağlaç rakibi kalmaması ve aynı iki kökün başka bir cümle içeriğinde de birlikte görülmesi aranır. Tekrar, tür bildiren ad için sınırlı bir bağlam ipucudur. Aynı cümlenin kopyaları birbirine tanık olamaz. Tekrar çizelgesinde aynı içerik ve dış hâl bir kez sayılır. Bu koşulun ertelediği sağ yollar fiziksel kümede kalır.
4. **Ayrı tekrar varsayımı.** Sıfat rakibi varken başka bir cümlede, farklı bir dış hâlde, sağ sözcüğün bütün adayları üçüncü kişi iyeliği taşıyorsa sol ad varsayımı ayrıca incelenir. Bu durumda eklenen öneriler ve sol tür farkları ana sonuçtan ayrı gösterilir. Tamlamanın tekrarlanması sahibin sayısını kanıtlamaz.

## Kontrol beklentileri

- **2.1.379/5 · günlük verileri kaynağına.** “Verileri” üzerinde belirtme ve yalın iyelik yolları yarışıyor. “Kaynağına” (2.1.379/6) üst baş adayıdır. İçteki sözcüğün son baş olarak zorlanıp zorlanmadığı ölçülür.
- **2.1.5662/6 · performans verilerinin görsel bir temsilini.** “Verilerinin” iç baş, “temsilini” (2.1.5662/9) dış baş olarak sınanır. “Görsel bir” ara öbeği kaydedilir. Bu konum P457’de üç “performans verilerini” kararının tek farklı hâl dayanağıydı. P458’de bu adres tanık havuzundan çıkarılır.

Bu kapsamlar ajanın ölçüm taslağıdır. P457’den devralınan “tarihin verilerini” açık ilgi kontrolü korunur ve yeni 15 + 2 sayımına eklenmez. P457’nin önceki altı konumunda üç sayı yolunun öbek sınırından sonra korunması ayrıca incelenir. Üç sol tür farkı ve iki “belirtmedikçe” kaydı ile önceki kontrol sonuçları taşınır.

## Ölçüm

Baş uyumu, sağdaki tam kaynak anahtarının önerilerde bulunmasıdır. Çift uyumu ayrıca soldaki yalın ad adaylarında doğru adresi ve tam kaynak anahtarını ister. Tek çiftte iki tarafta birer yol kalır. Sıfat rakibinin kaynakla eşleşmesi ayrı yazılır. Sol tür farkı olan bir öneri yalnız sağ taraftaki uyumla başarılı çift sayılamaz. Erteleme, çoklu öneri ve kaynak farkları birlikte raporlanır.

[46 yapay sınama](kontrol.py) kullanıcı başlattığında çalışır. P21, üretim, adaylar ve etiketler korunur. Eğitim, kalibrasyon ve kapalı TEST yok.
