# P415 · İki “tanımlama” örneği

[İki cümle ve karşılaştırmalar](SENTEZ.md) · [Desen kayıtları](DESENLER.md) · [Kartlar](DESENLER.md) · [Dayanaklar](KAYNAKLAR.md) · [Sonraki aşama](PLAN.md)

İki cümlede de **tanımla + ma** eylem adını tercih ettim. Kaynakta her ikisi için de ikinci tekil kişiye yöneltilmiş olumsuz emir seçilmiş. İki tercih ajan taslağı olarak kaydedildi.

| TRAIN adresi | Öbek | Gerekçe | İşlem adı okumasına güven |
|---|---|---|---|
| [Desen kayıtları](DESENLER.md) | ad alanlarını tanımlama | Ardından aynı sertifika hiyerarşileriyle ilgili “güven oluşturma” işi geliyor. | Orta |
| [Desen kayıtları](DESENLER.md) | Kimin üye olmadığını tanımlama | Grubun iki listeyle tanımlandığı açıkça yazıyor. Üye olmayanlar sonraki hesaplamada çıkarılıyor. | Yüksek |

## İkinci okumada ne değişti?

**Aynı belgedeki hitap biçimini kontrol ettim.** 2.1.377’de doğrudan komut “uyarılar tanımlayın” diye bitiyor. Yakında “belirleyin” ve “başlatın” da var. Noktadan hemen önce olumsuz emir etiketi taşıyan 28 kayıttan iki hedefi çıkarınca kalan 26’sı da aynı hitap biçiminde. 17’si “-mayın”, dokuzu “-meyin” ile bitiyor. Örneğin “silmeyin” ve “değiştirmeyin”. Bu dağılım iki tekil emir etiketini yeniden değerlendirmek için bir ipucu. Tek başına doğru etiketi belirlemiyor.

**Üyelik örneğinde önceki tanıma döndüm.** 2.1.1914’te “üye listesi” ve “uygulama grubu dışında bırakılan üye olmayanlar listesi” birlikte geçiyor. İkinci listeye kimlerin gireceği 2.1.1938’deki işlemin konusu. “Olmadığını” içindeki olumsuzluk kişinin üyeliğiyle ilgili. Devamında sistemin üye olmayanları nasıl çıkardığı açıklanıyor. [Microsoft Learn’deki açıklama](https://learn.microsoft.com/en-us/windows/win32/secauthz/users-and-groups) aynı iki işlemi destekliyor. Türkçe sayfanın özgün biçimini doğrulayamadım.

İki cümlede de belirtili nesne her iki okumayla uyumlu. Nokta ve “-ma” sonu da tek başına yeterli bir ölçüt oluşturmuyor. Olumsuz emir olasılığını iki kayıtta da sakladım.

## Aday ve eğitim kaydı

| Okuma | P21 olayları | Kimlik dizisi |
|---|---|---|
| Kaynakta seçilen olumsuz emir | POLARITY_NEG + TAM_IMP + AGR_2_SING | 59100 + 223888 + 224146 + 223829 |
| Önerilen eylem adı | VN_MA | 59100 + 223150 |

Her iki okuma P15 seçeneklerinde ve P21 adaylarında mevcut. Küçük harfli “tanımlama” için kayıtlı beş eğitim hedefinin tamamı olumsuz emir yolunda. İki hedef iç eğitim grubunda ve kayıtlı model seçimi yok. Seçici hatası sayılmadı.

P405’teki dört eski öneriyle birlikte altı “tanımlama / Tanımlama” konumunda da eylem adı tercih edilmiş oldu. **Yeni öneri sayısı iki.** Bu kararları başka bir bağlamdaki “tanımlama” sözcüğüne otomatik uygulamıyorum.

## Planın durumu

P413–P415 planındaki **15 adresin 15’i için ajan tercihi kaydedildi**. Bu listede bekleyen adres kalmadı. Arşiv 81.643 farklı konum ve 1.315 kart içeriyor. Kaynaklar ve P21 değişmedi. Eğitim, deney veya kapalı TEST çalışması yapılmadı.

Kararlar (yerel kayıt) · İki öneri (yerel kayıt) · Belge sayımları (yerel kayıt) · [Özet](summary.json) · [Makbuz](receipt.json)
