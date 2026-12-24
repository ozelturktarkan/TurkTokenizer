# P290 · Yükümlüye ve yükümlülük ailesi

15 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Örnekler ve ID’ler](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**Ön sözlükte “yüküm” kökünü ve “yükümlü” ara gövdesini birlikte izleyelim.** “Yükümlüye” örneğinde kaynak doğrudan yükümlü/NOUN ile başlıyor. P21’in hazır yolu yüküm/NOUN kökünden sıfat türetiyor, sıfatı adlaştırıyor ve yönelme ekini getiriyor. İki okuma “yükümlü” gövdesinde ve “ye” ekinde buluşuyor. Başlangıç kökü ile türetim dizisi farklı.

## Aynı cümlede iki yükümlüye

[Desen kayıtları](DESENLER.md) aynı sözcük iki kez geçiyor. İki kaynak satırı da yükümlü/NOUN ve yönelme veriyor.

| Konum | Bağlam | P243 çıktısı | P244 çıktısı |
|---|---|---|---|
| 59 | fişi kesilip **yükümlüye** verildiğinde | [72520, 223656, 223488] | [72520, 223656, 223488] |
| 132 | vergi,**yükümlüye** tebliğ edilip | BPE [474, 433, 560, 314] | [72520, 223656, 223488] |

İlk konumu P243 ve P244’ün tam cümle ID’lerinden doğruladım. Yalnız ikinci konum için aday listesi ve kabul puanı kayıtlı. Burada tek adayın yolu `yüküm/NOUN + WITH → ADJ + ZERO_NOUN → NOUN + CASE_DAT`. Fiziksel parçalar **yüküm · lü · ye**. Sıfır adlaşması ayrı bir ID almıyor. Virgül sınırı açıldığında A2 puanı 0,881343 ile 0,876582 eşiğini geçti.

Her iki yerde de yazılış ve yönelme eki uyuşuyor. İkinci konumda kaynak tam yolu adaylar arasında bulunmadığından kök farkını A3 seçim hatası saymadım.

## Ortak gövdeden üç yol

| Örnek | “Yükümlü”den sonraki işlem | Cümledeki görev |
|---|---|---|
| yükümlüye | Adlaşma ve yönelme | Tebliğin yöneldiği kişi |
| yükümlüsünüz | Ek fiil ve ikinci çoğul kişi | “Ödevinizi iyi yapmakla yükümlüsünüz” cümlesinde yüklem |
| yükümlülüklerimizi | Ad türetimi, çoğul, birinci çoğul iyelik ve belirtme | “Yükümlülüklerimizi yerine getirmediğimiz” öbeğinde nesne |

[Desen kayıtları](DESENLER.md) zaten yüküm + WITH ile başlıyor. Dördünde A_NESS ile “yükümlülük” türetiliyor. “Yükümlüsünüz” beşinci kayıt. Bu beş etiket P12 ve P15 boyunca korunmuş. [Desen kayıtları](DESENLER.md) örneklerinde ise eski köklü/ADJ etiketini kök/NOUN + WITH yoluna taşıyan açık bir P12 şablonu var.

[Desen kayıtları](DESENLER.md) dahil beş ad kökü “yükümlüye” ile aynı tam deseni taşıyor. Aynı zincirin “gizliden gizliye” ve “pahalıya mal olmak”ta da görülmesi, kişi anlamı için ek dizisine ek olarak bağlam gerektiğini gösteriyor. IMST’deki “Benim yüküm bana yetiyor” ise yük + birinci tekil iyelik. Bunu ayrı bir karşılaştırma olarak tuttum.

## İç eğitimde görülmeyen iki biçim

[Desen kayıtları](DESENLER.md) iki yazılış da iç eğitimden ayrılmıştı. Başlangıç kökü ve türü yüküm/NOUN üç kez görülmüştü. İki tam yolun da eğitim sayımı sıfırdı.

| Yazılış | Aynı desenin başka köklerdeki sayımı | Aday | A3 seçimi |
|---|---:|---:|---|
| yükümlülüğün | 4 | 2 | Tamlayan yolu kaynakla eşleşti |
| yükümlülüklerimizi | 0 | 3 | Çoğul, iyelik ve belirtme dizisi kaynakla eşleşti |

“Yükümlülüğün”de ikinci tekil iyelik de adaydı. A3, “tarihsel yükümlülüğün farkında” bağlamında tamlayan yolunu seçti. Diğer örnekte “yükümlülüklerimizi” için aynı başlangıç türü, bütün ekler ve son tür birlikte daha önce kaydedilmemişti. P259’da doğru sıralama iki örnekte de görülüyor. **A2 kabulü ölçülmedi.** Bu iki kayıt tam TRAIN tablosunda mevcut. Sonuç yalnız iç eğitim ayrımı için geçerli. Yeni bir kökün keşfedildiği veya bağımsız başarı ölçüldüğü sonucuna varamayız.

## DEV ve kaynak sınırları

[Desen kayıtları](DESENLER.md) P21 doğru adayı üç kez seçti, A2 hiçbirini kabul etmedi. P185 ve P248–P255 karşılaştırmalarında iki “yükümlü”den biri kabul edildi. Diğer “yükümlü” ve “yükümlülüğü” BPE kaldı. İlk iki konum aynı belgedeki benzer ifadeler. P250 burada karşılaştırma koşusudur.

[Desen kayıtları](DESENLER.md) “yükümlülük”ü lemma kabul ederken türetim alanında “yükümlü”yü koruyor. “Çalışma yükümlülükleri” örneğinde iyelik ve belirtme aynı anda işaretli. Yüzeyle uyuşması ayrıca incelenmeli. Bu etiketi değiştirmedim.

## Ön sözlük ve sonraki adım

Önerim, her ailede başlangıç kökünü, görünür gövdeyi, sıfır adlaşmasını ve son çekimi ayrı kaydetmek. Böylece “yükümlü” bir kişiyi ifade ettiğinde ad okumasını koruyabilir, “yükümlüsünüz” yüklemine ve “yükümlülük” adına giden yolları da izleyebiliriz.

**P291’de “sorumluluğun” örneğini inceleyelim.** [Desen kayıtları](DESENLER.md) “sorumluluğun” ve “yükümlülüğün” tamlayan olarak geçiyor. İlkinde kaynak sorumlu + luk + un, model sorumluluk + un yolunu gösteriyor. P260’ın altı adayında kaynak yolu yok. Bu karşılaştırma, ön sözlükte hangi gövdenin bağımsız madde olarak tutulacağına doğrudan bağlı.

P290 için 37 konum birleştirildi. Sekiz eski adres korundu, 29 yeni adres ve sekiz kart eklendi. Arşiv toplamı 21.225 kayıt ve 77 kart. Çalışma yerel kayıt incelemesidir. Bağlam yorumları ajan taslağıdır. Yeni deney, eğitim, model çıkarımı veya kapalı TEST erişimi yapılmadı. P21, ID’ler, sözlük, kaynaklar ve etiketler değişmedi.
