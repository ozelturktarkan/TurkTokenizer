# P506 · Kök sınırının açıklayabildiği konumlar

**52 ana konumun 43’ünde kayıtlı seçimin türetme sınırı kaynakla uyuştu.** İkisinde yalnız başka bir P21 adayından aynı karşılaştırma kurulabildi. Kalan yedi konumun tamamında -lık, -lik, -luk veya -lük ekinin sonundaki k, yüzeyde ğ olarak görünüyor. Bu yedi kayıt tek bir kuralla sınanmaya değer.

[Koşu özeti](SONUC.md) · 91 konumun karşılaştırması (yerel kayıt) · İki ayrı yedili grup (yerel kayıt) · [Denetim sayıları](kosu_incelemesi.json) · [Makbuz](runs/20261221T011742309680Z/receipt.json)

## 1. Eski seçim ile diğer adayların ayrımı

| Grup | Konum | Eski seçim, dar | Eski seçim, yalnız geniş | Yalnız başka aday | Eşleşme yok |
|---|---:|---:|---:|---:|---:|
| Kök sınırı | 52 | 35 | 8 | 2 | 7 |
| Ek uyuşmazlığı | 6 | 0 | 0 | 5 | 1 |
| Tür rakibi | 12 | 0 | 0 | 0 | 12 |
| Aday yok | 21 | 0 | 0 | 0 | 21 |
| **Toplam** | **91** | **35** | **8** | **7** | **41** |

Her konum bir kez sayıldı. Dar koşul ad ve sıfat türetmelerini, geniş koşul ayrıca fiilimsileri ve sıfır adlaşmasını içeriyor. Yalnız başka aday sütununa girebilmek için kayıtlı seçimin uyuşmaması gerekiyor. Özel ad işareti taşıyan sınırlar dışarıda tutuldu. [Yöntem](YONTEM.md) ve 181 karşılaştırma satırı (yerel kayıt) bu ayrımı gösteriyor.

Kayıtlı öneri üzerinden 43/52 (%82,69), başka adaylar dahil 45/52 (%86,54) yapısal örtüşme var. P505 bu 52 konumu zaten ek dizisi sonu veya son tür benzerliğiyle seçmişti. Bu oranlar genel Türkçe başarısını ölçmüyor. Kayıtlı 70 öneri yeniden görüldü. P21’in ham adaylarında eksiksiz kaynak yolu 0/91 olarak kaldı. Karşılaştırma sırasında P21’e hiçbir yol eklenmedi.

En tutarlı alt grup, sınır öncesinde yalnız `N_AGENT` bulunan 25 konum. 17 kök ve 16 belgedeki bu 25 konumun tümü dar koşulu sağladı. “bankacı” ile “banka + cı” gibi durumlarda her türemiş biçimi bağımsız kök olarak eklemeden önce bu yapıyı incelemek yararlı. Aynı ek dizisi sözcük anlamının da aynı olduğunu kanıtlamıyor.

## 2. Kalan yedi ana konum

| Sözcük | Konum | Kaynak kök | Kayıtlı yolun türetme bölümü |
|---|---:|---|---|
| bozukluğunun | 1 | bozukluk | A_NESS |
| adaylığını | 2 | adaylık | N_NESS_PLACE |
| gençliğimden | 1 | gençlik | A_NESS |
| mezarlığında | 1 | mezarlık | N_NESS_PLACE |
| rekabetçiliği | 1 | rekabetçilik | N_AGENT + N_NESS_PLACE |
| öncülüğünde | 1 | öncülük | A_NESS |

**Karşılaştırma kodunda bir kapsam eksikliği var.** [P506’daki yazım koşulu](bag.py) ğ ile biten bir parçayı k ile karşılaştırmak için ünlüyle devam etmesini ve `realization_rules` kaydının dolu olmasını istiyor. [P21’in kullandığı ek kayıtlarında](../../registry/s05-v0.3.1.json) ise “lığ, liğ, luğ, lüğ” biçimleri doğrudan yer alıyor. Ad tabanında `iiE0025–iiE0028`, sıfat tabanında `siE0013–siE0016` kayıtları sonraki sesin ünlü olmasını şart koşuyor. [Yüzey araması](../early/P009/surface_search_p9.py) bu parçayı doğrudan ekleyebilir. [Parçalara ayırma kodu](../early/P011/projection_p11.py) yalnız sonraki adım önceki yazımı değiştirdiğinde o parçaya ayrıca dönüşüm kaydı ekliyor.

181 satırın hiçbirinde k → ğ yolu kullanılmadı. P506 çıktısı reddedilen sınırların fiziksel ek kimliğini saklamadığı için bu yedi konumun her birinde hangi kayıt kullanıldığını mevcut çıktıdan kesinleştiremiyoruz. Bu açıklama güçlü bir olasılık. Yedi konumun sayımı değişmedi.

## 3. Yalnız başka adayla uyuşan yedi konum

Bu grup bir önceki yedi konumdan tamamen ayrı. Ana gruptan iki, altı uyuşmazlıktan beş konum var.

- **Duyarsız** · Eski yol “duyar” özel adından başlıyor. Başka bir yol “duy” fiilinden geniş zaman sıfat-fiili ve olumsuz niteleme ekiyle aynı kaynak görünümüne ulaşıyor.
- **çalışanlarınca** · Eski yolun fazladan `NUMBER_PL` olayı korunmuş. Bu nedenle eski seçim kaynakla eşleşmedi. İki başka aday bu olayı taşımadan kaynağa ulaşabiliyor. Çoğul ekini köke katmama denetimi bu örnekte işledi.
- **gurbetçileri** · Kayıtlı iyelik yerine belirtme taşıyan diğer yol kaynakla uyuşuyor. “Dini ritüellere zorlayarak” bağlamı nesne okumasını destekliyor.
- **dişçinin** · Aynı kayıtta yinelenen “dişçinin katili” için ilk kaynak yalnız tamlayan eki, ikincisi ayrıca ikinci tekil kişi iyeliği taşıyor. Eski seçim ikisinde de aynı. İlkinde kayıtlı seçim, ikincisinde başka aday eşleşti. İkinci kaynak etiketi yeniden incelemeye değer.
- **askerliklerini** ve **idarecilerince** · Tekil ile çoğul iyelik farkı var. Başka adayda uyuşma, bağlamın sahibin sayısını kesinleştirdiğini göstermez.
- **evcilik** · Kayıtlı “evcilik” kökünün yanında “ev + ci + lik” yolu, kaynakta “evci + lik” ayrımını mümkün kılıyor. Çocuk oyunu bağlamı için anlam eşdeğerliği ayrıca incelenmeli.

Altı uyuşmazlıktan yalnız **bendenize** için başka aday da sonuç vermedi. Eski yol “bendeniz + e”, kaynak “bende + niz + e”. Metindeki kişisel gönderim nedeniyle eski çözüm korunmalı ve etiket ayrıca gözden geçirilmeli.

## 4. Kontroller

Kayıtlı seçim üzerinden 39 kontrolde hiç eşleşme yok. Bunların 21’inde zaten aday bulunmuyor. Kalan 18 konumda da (6 ek uyuşmazlığı ve 12 tür rakibi) eski yol eşdeğer sayılmadı. Bu gözlem seçilmiş kayıtlarla sınırlı.

- **Tür rakipleri** · 12 konumda isim taslağı sekiz kaynak yolunu içerdi. İki “doktorunuza danışın” örneğinde de yönelme ve emir adayları birlikte var. İsim taslağı iki olasılık verdiği hâlde bu bağlamda fiil okuması güçlü. “Yunanlıların” için “yun + an” üzerinden biçimsel eşleşen bir aday özel ad işaretiyle dışarıda kaldı. Bu satırın eşleşmelere katılması yanıltıcı olurdu.
- **Boş adaylar** · Sınırlı isim taslağı 21 konumun tamamında kaynak yolunu içerdi. 17’si tek okumalı, dördü belirsiz. “mevlevihaneleri” için üç olasılık var. Üç “İslamiyeti” aynı cümlede ve her birinde üçüncü tekil iyelik ile belirtme yarışıyor. Kaynak iyelikli, “kabul etmiş” ve “yok etmek üzere” bağlamları belirtmeyi destekliyor.
- **Yazım denemeleri** · 21 boş konumun 20’sinde aynı kök görüldü. Yalnız “Melami'ydi” ve “İnternet'teki” denemelerinde ekler ve son tür de uydu. Kök türü dahil tam eşleşme 0/21. Bunlar imla önerisi değildir.

## 5. Öneri

P507’de altı kökün yedi kullanımını aynı çevrim dışı koşuda sına. Önce fiziksel ek kimliğini, yüzeyi, çıkış türünü ve sonraki ses koşulunu kaydet. Yalnız sözlükte doğru türü olan ve P21’de karşılıklı k ve ğ kayıtları doğrulanan türetmelerde ek biçimlerini karşılaştır. Her ğ harfini k’ye çevirme. Kalan 84 konumun önceki seçim ve alternatif yol sonuçlarını ayrı ayrı izle. Özellikle çoğul, iyelik ve hâl farklarını koru. P506’nın 43 eski seçim eşleşmesini yeniden sınıflandırmadan önce değişen her adresi göster.

[Kararlı P21](../early/P021/README-STABLE.md) ve P503 kararı (yerel kayıt) korunuyor. 3.231 kaynak, 17 paket dosyası, 11 çıktı ve 55 kayıtlı sınama doğrulandı. Deney tekrarlanmadı. Bu inceleme mevcut iç geliştirme verisine dayalı ajan yorumudur. Etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
