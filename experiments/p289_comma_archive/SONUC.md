# P289 · Boşluksuz virgül morfolojik çözümlemeyi nerede değiştirdi?

15 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Konumlar ve ID’ler](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**“Kumaratunga,göreve gelir gelmez” örneğinde virgül önce “göreve”nin kabulünü, ardından “gelir”in kök seçimini etkiledi.** Diğer 15 hedefte A3 önerisinin durumu aynı kaldı. Sınır izni açıldığında 11 hedef sözcük BPE’den morfolojik çıktıya geçti.

Bu inceleme, eski P243 ve P244 kararlarını aynı metinlerde eşleştiriyor. A1 sözleşmesi, A3 ve A2 kimlikleri aynı. P244, aynı yazım grubunda iki WORD birimini ayıran ve iki yanında doğrudan harf bulunan ASCII virgülü grup sınırını hesaplarken geçici olarak boşlukla maskelemiş. Puanlama, sözcük adresleri ve ID üretimi özgün metni kullanmış. İki kol da 16 cümlenin tamamını birebir geri çözmüş. 45 virgülün her biri [52] olarak korunmuş.

## Virgülün iki yanı

[Desen kayıtları](DESENLER.md) için 11 örnekte iki taraf, dokuzunda tek taraf morfolojik kabul aldı. “Kapsülü,glomerulusa” örneğinde ikisi de BPE kaldı. “Klavye” iki virgüle birden komşu olduğundan 42 komşuluk 41 ayrı sözcüğe karşılık geliyor. 30 sözcük BPE’den morfolojik çıktıya geçti, 11’i BPE’de kaldı.

| Virgülün hemen sağındaki 15 odak | P244’te görülen |
|---|---|
| Ben, diskolara, Fang'a, buzula, hayata, içe | Kaynak ve bağlamla uyuşan altı tam yol yayımlandı. |
| Ve, maliyetin, kaya, klavye | Bağlamın desteklediği dört kabul var. Kaynak etiketleri veya hizalamada farklılıklar bulunuyor. |
| yükümlüye | Yönelme eki doğru. Adaylar içinde kaynakta istenen yükümlü/NOUN kökü yok. Yüküm kökünden başlayan türetilmiş yol yayımlandı. |
| TÜKETİM, çarpıktır | A2 puanları 0,848777 ve 0,817596. İkisi de 0,876582 eşiğinin altında. |
| glomerulusa, trona | Sınır izni açıldı. A3 desteklenen bir yol önermedi. |

[Desen kayıtları](DESENLER.md) on hedef, P244’te 11 hedef kabul edildi. Tek fark “vokal,klavye,kayıt” dizisindeki “klavye”. İlk virgülden sonra eklenen tek boşluk “klavye,kayıt” grubunu korumuş. P244 iki sınırı da ayırınca [233953] yayımlanmış.

## Komşu sözcüğe geçen etki

[Desen kayıtları](DESENLER.md) cümlesinde “gelir”in kendi sınırı her iki sürümde de açıktı.

| Sözcük | P243 | P244 |
|---|---|---|
| göreve | BPE [741, 321] | görev/NOUN + CASE_DAT [218385, 223482] |
| gelir | gelir/NOUN [216933] | gel/VERB + TAM_AOR + AGR_3_SING [216957, 224237, 223729] |
| gelmez | Olumsuz geniş zaman fiili | Aynı fiil [216957, 223891, 224271, 223729] |

İlk geçişte “göreve” ve “gelmez” birlikte kabul edilince önceki yönelme kuralı ortadaki fiili öne taşıdı. A2 fiil yolunu yayımladı. Bu örnek, sınır bilgisini komşu sözcükler değerlendirilmeden önce hesaba katmanın neden önemli olduğunu gösteriyor.

## Her yeni kabul aynı ölçüde güvenilir mi?

30 geçişin altısı kaynakla doğrulanmış odak, biri “göreve”. [Desen kayıtları](DESENLER.md) 11’inde tam kaynak uyumu, dokuzunda bağlam desteği var. “Bürosu” için kaynak özel ad istiyor, mevcut tek yol cins ad. “Yükümlüye” için kaynakla türetim başlangıcı ayrışıyor. İki örnekte de kaynak yolu A1’de bulunmadığından farkı A3 seçim hatası olarak saymadım.

Son örnek “gitar,geri vokal”deki “geri”. P244’te hem zarf hem sıfat adayı mevcut. Zarf [217302] yayımlanmış. P251’de virgül ve P246 vokal kuralları birlikte etkin olmuş, sıfat [217299] yayımlanmış. Otomatik kaynak “,ger” kökünü verdiğinden bu okuma bağlama dayalı bir ajan değerlendirmesi olarak kaldı.

## Regresyon kontrolü

| P244’e göre aynı kalan | P250 | P251 |
|---|---:|---:|
| Odaktaki aday, rota ve ID dizisi | 16/16 | 16/16 |
| Cümlenin tüm ID dizisi | 15/16 | 4/16 |

[Desen kayıtları](DESENLER.md) virgüle bitişik 41 sözcüğün 40’ında ve ayrı izlenen “gelir gelmez” çiftinde ID’ler P244 ile aynı. Tek yerel fark “geri”. Başka 11 cümlede yakın sözcüklerin ID’leri korunurken cümlenin tamamı farklı. Kayıtlar bu farkları belirli bir uzak sözcüğe atamak için yeterli bilgi vermiyor. Cümle eşleşmesi önceki kararın korunmasını ölçüyor.

[Desen kayıtları](DESENLER.md) ayrıca kaydedildi. “Fukuyama,ürünlerin” tek DEV kaynak sözcüğü. “Ürünlerin” kabul edildi, “Fukuyama” BPE kaldı. Bu kısmi kabulü tüm sözcük için başarı saymadım.

## Ön sözlük açısından

[Desen kayıtları](DESENLER.md) harf büyüklüğü birleştirildiğinde bile altı doğrulanmış hedeften üçü yazılış olarak görünmüyor.

| Biçim | Aynı kök ve başlangıç türünün geçiş sayısı | Aynı tam yol | P244 çıktısı |
|---|---:|---:|---|
| diskolara | 2 | 0 | [188797, 222970, 223480] |
| buzula | 5 | 0 | [111717, 223480] |
| Fang'a | 0 | 0 | [131389, 47, 223480] |

Üç adayın da P243’te zaten önerilmiş olması önemli. Bu kayıtlar yeni kök keşfini ölçmüyor. Gelecekte görülmeyen yazılışı, aynı kökün başka çekimlerini, tam yolun varlığını ve sınır nedeniyle engellenen kabulleri ayrı izleyelim.

**P290 için önerim “yükümlüye” örneğinde kök sınırını incelemek.** Kaynağın yükümlü + yönelme okuması ile P21’in yüküm + WITH + ZERO_NOUN + CASE_DAT yolunu karşılaştıralım. Aynı kök ailesinin “yükümlüsünüz” ve “yükümlülük” çekimlerinde nasıl temsil edildiğine de bakalım.

P289, 53 adresten beşini P288’den devraldı. 48 yeni adres ve dokuz kartla arşiv 21.196 kayıt ve 69 karta ulaştı. Bu yerel arşiv incelemesinde deney, eğitim, yeniden puanlama veya kapalı TEST erişimi yapılmadı. P21, sözlük, etiketler ve önceki sürümler korundu.
