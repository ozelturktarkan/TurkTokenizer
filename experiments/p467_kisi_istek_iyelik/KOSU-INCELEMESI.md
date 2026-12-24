# P467 · İstek kipi, ad yüklemi ve kişi iyeliği

**30 ana konumun 28’inde beklenen görev ve tercih yolu birlikte desteklendi.** İki konum ertelendi. Önerilen 28 konumda görev veya beklenen bağ uyuşmazlığı yok. 21 konumda tek öneri, yedisinde birden çok olası yol kaldı.

[Koşu sonucu](SONUC.md) · Ana konumlar (yerel kayıt) · Kontroller (yerel kayıt) · Önceki bağlar (yerel kayıt)

| Dal | Görev ve tercih | Tek öneri | Kanıtın sınırı |
|---|---:|---:|---|
| K05.5 · İkinci kişi iyeliği | 6/6 | 4 | P444’ün sahip ve baş çiftleri kullanıldı. “Çizdiğin” ve “yaşında” çok yollu. “Niyetin” için kaynak ilgi, önceki tercih iyelik. |
| K09.1 · Birinci tekil istek | 16/17 | 15 | “Ekeyim” ertelendi. “İnmeyeyim” için iki istek yolu kaldı. |
| K09.2 · Ad yüklemi | 4/5 | 0 | Açık özneye bağlanan dört ad yükleminde de birden çok kök veya ek yolu var. “Bayanım” ertelendi. |
| K09.5 · Birinci kişi iyeliği | 2/2 | 2 | “Benim elimi” ile K4’teki “benim başıma” aynı kişiyle uyumlu. İkisi de P444’ün kayıtlı bağlantıları. |

P444’ten gelen sekiz bağda kişiyi ve baş yolunu denetledik. Diğer 22 ana konumda bağlamdan 20 öneri çıktı. İstek dalında denetlenen ölçüt görev ve önerilen yol. Her cümlede konuşanın kimliği için bağımsız bir etiket yok. P296 ve P403’teki düzeltme tercihleri aday desteğini ölçüyor. Kaynak metne uygulanmadı.

## Ertelenen iki karar

- **“Öyle, domates, biber ekeyim…”** 3.131.121/5’te bir istek ve dört ad yüklemi yolu var. Önceki denetim belirtme eki bulunan nesne arıyordu. “Domates” ve “biber” için birer eksiz ad adayı var. Sıralı eksiz nesne ile nesne alabilen fiili birlikte sınamak gerekir. Her virgüllü liste istek kipi kanıtı sayılmamalı.
- **“Ben 30 yıllık öğretmen bir bayanım.”** 3.148.27/9’da beklenen “bayan + ek fiil + birinci tekil kişi” adayı var. Sayı doğru hizalanmış fakat sözcük olarak işaretlenmemiş. Özne taraması “30”da durdu. Sayı ve süre sıfatı aynı öbekteyse “Ben”e ulaşmayı, noktalama ve tümce sınırlarını koruyarak sınamak gerekir.

## Karşı örnekler ve ek öneri

Üç “deneyim”, “bayanı” ve “beni” konumunda dört daldan hiçbiri etkinleşmedi. “Algılama olayım da kalmamıştı” için örtük iyelik tercihi iki destekli yol arasında kaldı. Sahip açıkça yazılmadığı için bu konum ana sayımın dışında.

“Çapkınlık yapayım, gezeyim, tozayım” içindeki **yapayım** tek ek öneri. “Yap + istek + birinci tekil kişi” P435’teki 3.133.32/3 kaynak anahtarıyla aynı. “Yapayım” ve “gezeyim” birbirinin kip adaylarından destek alıyor. Aynı dizideki bu kanıtı yeni bir bağımsız başarı saymadım.

## P466’daki iki sorun

| Bağ | P466 | P467’deki ayrı kontrol |
|---|---|---|
| Konuşma Tanıma’da | Erteleme | “Kullanılmak” üzerindeki edilgen mastar ve “üzere” ilgeciyle doğru bağ bulundu. Hedefin aday listesi hâlâ boş. |
| Ekran Okuyucusu’nun | “Bilgileri” yanlış baş | “Bilgileri”nin belirtme yolu ve hemen sağındaki “okumasını”nın iyelikli eylem adı yolu birlikte değerlendirildi. Bağ “okumasını”ya geçti. Kaynaktaki “oku” köklü araç adı hâlâ eksik. |

Önceki 12 doğru bağ ve altı kontrol bire bir korundu. 187 izde yalnız bu iki konum değişti. **Bağ uyumu 12/14’ten 14/14’e, bağ ve uyumlu aday birlikte 6/14’ten 7/14’e çıktı.** Kalan yedi hedefte aday listesi boş. P466’nın özgün dosyaları korunuyor.

## Kanıt ve sonraki dörtlü

[Makbuz](runs/20261220T150003524732Z/receipt.json) üzerinden 1.512 kaynak, 17 paket dosyası, on çıktı ve kullanıcı koşusundaki 27 yapay sınama doğrulandı. 33 kayıtta 298 birim ve ayrıca P466’nın 187 sözcük izi kontrol edildi. Koşu tekrarlanmadı. Önceden görülmüş TRAIN kayıtlarındaki bu ajan incelemesi bağımsız doğruluk ölçümü değildir. P21 ve etiketler değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

[P438 ölçütleri](../p438_dal_denetimi_archive/YONTEM.md) uyarınca dört dal kısmi kanıt aldı. **34 kısmi, 28 doğrudan sınama bekleyen ve sıfır tam doğrulanmış dal** var. 28 dalın altısı yalnız sözdizimi, 14’ü sözdizimi ve anlam, sekizi yalnız anlam veya gönderge gerektiriyor.

Sıradaki pakette K12.1 ve K12.2 için 138 eylem ile beş durum, K14.1 ve K14.2 için altı eylem zinciri ile üç ad başı planlandı. “Kayıptır” ad yüklemi kontrolüdür. “Sorunları giderken” yazım denetiminde ayrı kalır.

62 dal (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json) · [Paket planı](../p465_eylem_adi_tamlama/DORTLU-PLAN.md)
