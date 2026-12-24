# P507 · Yedi yumuşama örneği ve 84 kontrol

**Yedi hedefin tamamında eski seçimin ek sınırı kaynakla uyuştu.** Böylece 52 ana konumda kayıtlı seçimle yapısal eşleşme 43’ten 50’ye, diğer adaylar dahil 45’ten 52’ye çıktı. 84 kontrolün hiçbirinde kayıtlı seçim, alternatif eşleşme kümesi veya karşılaştırılan çözüm değişmedi.

[Koşu özeti](SONUC.md) · Yedi hedefin kayıtları (yerel kayıt) · 91 konumun karşılaştırması (yerel kayıt) · [Denetim sayıları](kosu_incelemesi.json) · [Yöntem](YONTEM.md)

## Yedi konum nasıl açıklandı?

[P506’da](../p506_kok_turetme_siniri/KOSU-INCELEMESI.md) son ğ harfinin k ile karşılaştırılması ayrıca bir ses değişimi kaydı gerektiriyordu. Yedi eski seçimin fiziksel parçalarında bu alan boş. P21 ünlü öncesi biçimi doğrudan ayrı bir ek kimliğiyle kaydetmiş. [Kilitli ek tablosundaki](../../registry/s05-v0.3.1.json) k karşılığı, aynı sözcük türü, ses koşulları ve yerel madde doğrulanınca sonraki ekler değişmeden kalıyor. Örneğin “rekabetçiliği” için önce “rekabet + çi” sınırı korunuyor. Ardından “liğ” ile “lik” çifti “rekabetçilik” başını veriyor. Son “i” üzerindeki kayıtlı iyelik okuması da korunuyor.

| Adres | Ham biçim | Kayıtlı seçimdeki parçalar | ğ ve k kayıtları | Kaynak başı | Uyumlu aday |
|---|---|---|---|---|---:|
| 1.18.34/10 | bozukluğunun | bozuk + luğ + unun | siE0015 → siE0003 | bozukluk | 2 |
| 3.11.56/16 | adaylığını | aday + lığ + ını | iiE0025 → iiE0001 | adaylık | 1 |
| 3.40.2/8 | adaylığını | aday + lığ + ını | iiE0025 → iiE0001 | adaylık | 1 |
| 3.131.27/4 | gençliğimden | genç + liğ + imden | siE0014 → siE0002 | gençlik | 2 |
| 1.18.45/1 | mezarlığında | mezar + lığ + ında | iiE0025 → iiE0001 | mezarlık | 1 |
| 3.174.14/5 | rekabetçiliği | rekabetçi + liğ + i | iiE0026 → iiE0002 | rekabetçilik | 1 |
| 3.146.9/4 | öncülüğünde | öncü + lüğ + ünde | siE0016 → siE0004 | öncülük | 3 |

Tabloda son parça yüzeyin kalan kısmıdır. Tam ek dizileri fiziksel izlerde (yerel kayıt) yer alıyor. Sekiz kayıt çifti doğrulandı. Bu yedi seçimin kullandığı beş farklı çift dört ünlü biçimini kapsıyor. Ad tabanlı dört ve sıfat tabanlı üç kullanım var. “bozukluk” ve “adaylık” için eski yerel sözlükte özel ad alanı bilinmiyor. Bu üç konumda bilinmeyen değer korundu.

## Aday sayısı neden önemli?

Yedi hedefte 20 yeni karşılaştırma oluştu. Kayıtlı yedi yol ve dört ek alternatif, toplam 11 yol kaynakla uyuştu. Diğer dokuz yolun kalan ek dizisi veya son türü uyuşmadı. “bozukluğunun” ve “gençliğimden” için ad ve sıfat kökenli yollar aynı karşılaştırma sonucuna geliyor. “öncülüğünde” için “öncü” sözcüğünün iki türü ile “ön + cü” ayrımı da aynı başı veriyor. Birden çok açıklama mümkün olduğunda anlam seçimi hâlâ açık.

| 52 ana konum | P506 | P507 |
|---|---:|---:|
| Kayıtlı seçimle uyuşuyor | 43 | 50 |
| Yalnız başka adayla uyuşuyor | 2 | 2 |
| Hiçbir adayla uyuşmuyor | 7 | 0 |
| En az bir adayla uyuşuyor | 45 | 52 |

P507’de 42 ana konumun tek, on konumun birden çok uyumlu aday anahtarı var. **“Duyarsız” ve “çalışanlarınca” yalnız başka adayla uyuşan iki örnek.** İlkinde kayıtlı kök özel ad, ikincisinde kayıtlı yolda fazladan çoğul olayı var. Bu farklar korunuyor.

## 84 kontrol neyi sınadı?

| Grup | Konum | Kayıtlı seçimle uyum | Yalnız başka aday | Değişen konum |
|---|---:|---:|---:|---:|
| Diğer kök sınırları | 45 | 43 | 2 | 0 |
| Ek uyuşmazlıkları | 6 | 0 | 5 | 0 |
| Tür rakipleri | 12 | 0 | 0 | 0 |
| Boş adaylar | 21 | 0 | 0 | 0 |

Kontrollerin (yerel kayıt) 15’inde ilgili ek sınırına kadar ulaşan fiziksel iz var. 11 konumdaki 50 iz sert k biçiminde kaldı. Dört konumdaki yedi iz “bankacılık” başına ulaştı. Yerel 423 sorguluk kesitte “bankacı” var, “bankacılık” için ayrı isim kanıtı yok. Bu nedenle ek karşılaştırma açılmadı. Bu sonuç TDK’nin tamamında “bankacılık” maddesinin bulunmadığı anlamına gelmez. Kalan 69 kontrol bu sınırda iz üretmedi. 84/84 koruma bu seçilmiş küme için geçerli. Yöntem eski karşılaştırmaları zaten sakladığından en yararlı bulgu, kontrollere yeni bir yorum da eklenmemiş olması.

## Karar ve sonraki adım

Bu yedi konum için yumuşama incelemesini kapatabiliriz. Bu bulgu, türetme sınırını denetlerken ek kimliğini kullanmayı destekliyor. Tek başına bağımsız kök ekleme, mevcut adayları birleştirme veya etiket düzeltme kararı vermiyor.

P508 için önerim, aynı kuralı mevcut TRAIN kayıtlarında bu 91 adres ve yinelenen bağlamlar dışında tek bir toplu taramayla sınamak. Önceden doğru seçilmiş tam yolları koruma grubu yap. Kuralın yeni bir rakip okuma açtığı, yalnız mevcut ayrımı açıkladığı ve sözlük kanıtı bulamadığı durumları ayrı say. Eski sorgu kesitinin kapsamadığı kökleri başarısızlık sayma. Bu tarama, bağımsız başarı iddiasından önce hangi koşulların daha geniş kontrolde sınanabildiğini gösterir.

[Makbuz](runs/20261221T192611202013Z/receipt.json) ve 11 çıktı denetlendi. 3.272 kaynak, 16 paket dosyası, 48 kayıtlı yapay sınama, 71 yazım ve 77 fiziksel iz satırı kontrol edildi. 91 konumun tamamında 70 önceki seçim ve 21 boş aday kümesi korundu. Kaynak anahtarının ham P21 adaylarında bulunduğu konum sayısı 0/91 olarak kaldı. Bu konumlar zaten tam kaynak yolu bulunmayan örneklerden seçilmişti. 52/52, iç geliştirme verisindeki yapısal örtüşmedir. Model puanı veya bağımsız doğruluk ölçümü değildir.

Bu inceleme bir ajan taslağıdır. Koşu tekrarlanmadı. [Kararlı P21](../early/P021/README-STABLE.md), 345.127 kimlik, sözlük, etiketler ve üretim değişmedi. P503 kararı (yerel kayıt) geçerli. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
