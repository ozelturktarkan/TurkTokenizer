# P422 · Koşu incelemesi · 18 Aralık 2026

Koşu raporu (yerel kayıt) · Bağ izleri (yerel kayıt) · [Denetim kaydı](kosu_incelemesi.json) · [Denetim makbuzu](kosu_inceleme_makbuzu.json)

**“Evin kapısı” üzerindeki yanlış askı kalktı.** Sağ bağlamı kullanan Z, ZE ve ZED, önceki 201 bağ içinde yalnız bu bağı değiştirdi. Uzun “dizin hizmeti” örneğinde diz + ilgi yolundan gelen yanıltıcı bağlantı askıda kaldı. Yalın ad seçeneğini yalnız uyarı olarak kaydeden U iki bağı da açtı.

## Hangi bağlar değişti?

| İncelenen bağ | Eski TK | U | Z, ZE ve ZED |
|---|---|---|---|
| A · Evin → kapısı | Askıda | Varsayım | Varsayım |
| B · Evin → o kapısı | Varsayım | Varsayım | Varsayım |
| 2.1.2004 · dizin → hizmeti | Askıda | Varsayım | Askıda |
| C · Benim → duyurum | Varsayım | Varsayım | Varsayım |
| D · Benim → duyurusunda | Askıda | Askıda | Askıda |
| D · Benim → bulunmamı | Engelli | Engelli | Engelli |

[P421’de](../p421_yanlis_askiya_alma/KOSU-INCELEMESI.md) önceki kapsamı geçebilen üç beklenen bağ A, B ve C idi. Yanlış askı bu üçünde 1’den 0’a indi. D’nin uzak başı kapsamı baştan geçemediği için bu paydanın dışında. C’de ilk tekil iyeliğin K04.2 ile uyuşmaması da sürüyor. Bir bağı varsayım listesinde tutmak, onun doğru morfolojik yolunun seçildiğini göstermez.

P420’nin 196 bağının tamamı Z, ZE ve ZED’de korundu. 22 eski hedef ve altı uygun varsayım açık kaldı. Üç yanıltıcı bağ ve bir belirsiz bağ askıda, 164 bağ engelli kaldı. U’da yanıltıcılardan yalnız “dizin hizmeti” yeniden açıldı. Üç yazım ve 52 eski aday eksikliği ayrı kontrol grupları.

## İşaretlerin ayırt edemediği durumlar

Uzun 2.1.2004 kaydında “erişim ↔ erişimi”, “denetimi ↔ denetimi” ve “kategorisini ↔ kategorisini” birlikte görüldü. Birinci eşleşme yalın ad ile üçüncü tekil iyelikli ad arasında. Son başlarda kategori kökü, üçüncü tekil iyelik ve belirtme hâli aynı yolda eşleşti. Z, ZE ve ZED aynı kararı verdiğinden bu kayıttan ek değişiminin tek başına üstünlüğü çıkarılamaz.

| Ek bağlam | Ad zinciri | Paralel öbek | Yalın → iyelik |
|---|---|---|---|
| TRAIN · evin kapısı çalındı | Yok | Yok | Yok |
| X · Dizin hizmeti açıldı | Yok | Yok | Yok |
| Y · Evin kapısı bahçe duvarına bakıyor | Var | Yok | Yok |
| TRAIN · Dizin hizmeti erişimini veya nesne erişimini denetlemek | Var | Var | Yok |
| W · Evin kapısı girişini veya otopark girişini engelliyor | Var | Var | Yok |

Bu beş kesitte yalnız işaretler ölçüldü. X ile A aynı fiille bitiyor. Y’de sağdaki ad zinciri ayrı bir yönelme öbeği. W’de “Evin kapısı” özne olarak düşünüldü. İki giriş de “engelliyor”un nesnesi olabilir. Kısa TRAIN kesitindeyse “dizin hizmeti”, ilk erişimin türünü bildiriyor. “Erişimini” ve “girişini” için üçüncü tekil iyelik ile belirtme aynı adayda bulunuyor. İki kesitte de ilk kolun ortak kısmı tek sözcük olduğu için bir ara ad değişimi gözlenemiyor. ZE ikisinde de işaret veriyor, ZED ikisinde de sessiz kalıyor. Bu ayrım açık.

## P423 için öneri

Önceki 201 bağı sabit tutarak kısa TRAIN örneği ve W’de öbek sınırını ve yüklem kişi uyumunu birlikte sınayalım. Kaynak TRAIN 2.1.3367’de “denetlemek”ten hemen sonra “isterseniz” geliyor. Bu sözcük P422 kesitinin dışında. W’de “engelliyor” üçüncü tekil kişi okumalı. İlk öbeğin bağımsız özne olabilmesi ile sonraki nesnenin içinde kalması seçeneklerini ayıralım. Kişi uyumsuzluğu tek başına belirtisiz tamlama kararı vermesin.

Kısa ve genişletilmiş kesiti yan yana tutalım. Yalnız fiil biçimini ezberleme riskine karşı “Dizin hizmeti erişimini veya nesne erişimini denetliyor” gibi öznenin açıkça belirtilmediği, birden fazla okumaya elverişli kurma örnekte kararsızlığı da kaydedelim. A ve X aynı fiilli karşı kontrol olarak kalsın.

## Kayıt güvencesi

[Koşu makbuzu](runs/20261217T212415857061Z/receipt.json) 20 yapısal sınamanın geçtiğini kaydediyor. [Kayıt denetimi](kosu_denetimi.py) deney modüllerini çağırmadan 115 kaynağı, 13 paket dosyasını, dört koşu çıktısını ve her bağın eski kararını kontrol ediyor. Beş ek kesit bağ sayımına katılmadı. Bu, geliştirme verisine dayanan ajan incelemesidir. P21, modeller ve etiketler değişmedi. Kapalı TEST kullanılmadı.
