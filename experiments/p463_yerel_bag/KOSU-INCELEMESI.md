# P463 · “Yeniden” için baş seçimi ve olumsuz çekim

**Beş yerel baş da beklenen yerde bulundu.** Sağdaki ilk çekimli fiil de bu beş adresi bulduğu için burada adres seçiminde artış ölçülmedi. Asıl fark “başlamış”ta çıktı. Sıfat-fiil yolunu da tutunca zarf ile başın kaynak anahtarlarını birlikte destekleyen öneri sayısı **4/5’ten 5/5’e** çıktı. Hiçbir başta tek çözümleme kalmadı.

[Koşu sonucu](SONUC.md) · Beş yerel bağ (yerel kayıt) · Altı olumsuz fiil (yerel kayıt) · Yedi ortak baş (yerel kayıt) · İzler (yerel kayıt)

## Baş konumu ve biçim ayrımı

| Koşul | Beklentiyle uyum | Uyuşmazlık | Erteleme | Kaynak çifti | Tek baş yolu |
|---|---:|---:|---:|---:|---:|
| Sağdaki ilk çekimli fiil | 5/5 | 0 | 0 | 4/5 | 0/5 |
| Yerel çekimli fiil | 5/5 | 0 | 0 | 4/5 | 0/5 |
| Yerel bağ ve sıfat-fiil desteği | 5/5 | 0 | 0 | 5/5 | 0/5 |

İlk koşul yalnız adresi ölçüyor. Son iki koşulda bağlaç, taraf ve karşı baş adresi de eşleşti. Karşı başın kaynak anahtarı beşinde de var. Beş konum dört farklı cümlede, üç kalıpta geçiyor. Her kalıbın bütün geçişleri uyumlu. Yerel ve ilk baş yöntemlerini ayıracak uzak baş örnekleri hâlâ gerekli.

- **“Kapatamaz veya yeniden başlatamaz”** iki kayıtta aynı cümle. “Yeniden” sağdaki “başlatamaz”a bağlandı. İki çekimli yol var. Kaynaktaki “başla” fiil kökünün yanında “baş” adından türeme yolu da duruyor.
- **“Kapanır veya yeniden başlarsa”** iki farklı devamla geçiyor. Sağdaki “başlarsa” için iki çekimli yol kaldı. Koşul, geniş zamanın ardından gelen `COP_COND` ile kuruluyor. K09.3’ün aradığı `TAM_COND` bu örnekte yok.
- **“Yeniden başlamış veya kapanmışsa”** örneğinde zarfın başı bağlacın solundaki “başlamış”. “Girmeden” ile “veya” sınır oluşturdu. Çekimli iki yol kaynakta kayıtlı “başla + sıfat-fiil” yolunu içermiyordu. Aynı kök ve türetimle uyumlu iki `PART_MIS` sıfat yolu da tutulunca kaynak desteklendi. İki çekimli ve iki sıfat-fiil yolu birlikte kaldı.

## Olumsuzluk düzeltmesi

[P462](../p462_ettirgen_ilgec/KOSU-INCELEMESI.md) ile [P463’ün ortak baş işlevi](paylasilan.py) sürüm adı ve `NEG` yerine `POLARITY_NEG` kullanımı dışında aynı. Altı konumda ettirgenlik işlevinin kaynak yolu desteği **0/6’dan 6/6’ya** çıktı. İki “kapatamaz veya yeniden başlatamaz” ve bir “oluşturamaz veya değiştiremez” çiftinde iki eylem de desteklendi. Yanlış ortak baş önerisi ve önceki yol kaybı yok.

İşlevin en az bir yol tanıdığı konum sayısı 13’ten 27’ye çıktı. Bu 14 değişimin altısı yukarıdaki çekimler, sekizi aşağıdaki olası olumsuz emirler. P21’in fiziksel adayları aynen duruyor. Sekiz konumda aday tanınması, sekiz emir kararı verildiği anlamına gelmiyor.

## Hedef dışında bulunan sorun

136 zarf adaylı konumun altısında K18.1 ilişki bildirdi. Beş ana örnek dışında kalan tek öneri **2.1.5544/1** adresinde.

> Bilgisayarı yeniden başlatma ve kapatma desenlerini tanımlamak için …

“Yeniden”in yakınındaki “başlatma” uygun bir bağlantı adayı. Fakat yerel kural “başlatma” ve “kapatma” için yalnız olumsuz ikinci tekil emir yollarını kullanıyor. İki emrin kip ve kişi eşleşmesi yeterli görülmüş. “Desenlerini” ile “tanımlamak için” bağlamı iki işlemin adını destekliyor. Kaynakta “başlatma” eylem adı, “kapatma” yalın ad. **Bu örneği altıncı başarı olarak saymadım.** K18.1 çekimli yolları doğrudan P21’den okuyor. Olumsuzluk düzeltmesinin bu ek öneriyi ürettiği sonucuna varılamaz.

Diğer 11 “yeniden” konumunun sekizinde hemen sonraki kaynak yolunda `VN_MA`, ikisinde `PART_DIK`, birinde `INF_MAK` bulunuyor. Bu dağılım sözcük yollarını sayar. Zarfın gerçek başı için bağımsız etiket yok. Bir ek öneri dışında beş konumda sınır bulunamadı, ikisinde korunan veya eksik girdi sınırı, ikisinde karşı eylem eksikliği, birinde yerel baş sayısı kararı durdurdu.

## P464 için sekiz “-ma / -me” konumu

| Konum | Bağlam | Kaynak yolu |
|---|---|---|
| 2.1.2597/29 | bindirme özelliğinden | Eylem adı mevcut |
| 2.1.5522/4 | her kapatma veya yeniden başlatmanın nedenini | Yalın “kapatma” eksik |
| 2.1.5523/11 | yeniden başlatma ve kapatmaların nedenini | Eylem adı mevcut |
| 2.1.5541/15 | yeniden başlatma gerektiğinde | Eylem adı mevcut |
| 2.1.5544/2 | yeniden başlatma ve kapatma desenlerini | Eylem adı mevcut |
| 2.1.5544/4 | başlatma ve kapatma desenlerini | Yalın “kapatma” eksik |
| 2.1.5605/0 | Karşılaştırma tabanı | Eylem adı mevcut |
| 2.1.6007/2 | Klasör Yeniden Yönlendirme ilkesinin | Eylem adı mevcut |

Bu sekiz konum yedi cümlede beş farklı yazım içeriyor. Hepsinde eylem adı ve olumsuz emir adayları birlikte var. İki “kapatma” için P21’de “kapa + ettirgenlik + eylem adı” ve “kapat + eylem adı” yolları mevcut. Kaynaktaki eksiz adın anahtarı ikisinde de bulunmuyor. Bu iki konumda ad görevi ölçülebilir. Tam kaynak yolu desteğinde altı konumu esas alalım. İki aday eksikliğini seçici hatası saymayalım.

[P451’deki K08 ayrımını](../p451_eylem_adi_emir/KOSU-INCELEMESI.md) K18.1 ile birlikte sınamayı öneriyorum. İyelikli ad başı, eşgüdümlü işlem adları ve izleyen yüklem ile gerçek yasak bağlamlarını karşılaştıralım. “Başlatma ve kapatma” örneğinde zarfın yakın başını koruma ve iki yanlış emir okumasını önleme ayrı ölçüler olsun. Önceki beş yerel bağ, altı olumsuz çekim, yedi ortak baş ve gerçek emir örnekleri koruma grubunda kalsın. P464 başlatılmadı.

## Koruma ve ilerleme

- P462’nin yedi ortak başı bütün adaylarıyla aynı. Üç kaynak yolu birlikte 5/7, P317 belirtme ve tekrar desteği 2/2. 38 bağlaçta ek K18.2 önerisi yok. Ayrı eylem, sayılan ad, P460’ın 11 ana ve sekiz karşılaştırma konumu korundu.
- [P438 ölçütleri](../p438_dal_denetimi_archive/YONTEM.md) uyarınca K18.1 **kısmen çözülmüş** gruba geçti. K18.2 yeniden sayılmadı. 62 dalın **26’sı kısmi, 36’sı doğrudan sınama bekliyor**. Dokuzunda yalnız sözdizimi, 19’unda sözdizimi ile anlam veya gönderge, sekizinde yalnız anlam veya gönderge gerekiyor. Tam doğrulanmış dal yok.
- [Makbuz](runs/20261220T134227856428Z/receipt.json), 1.362 kaynak, 17 paket dosyası, sekiz çıktı ve 84 cümlede 1.220 sözcüğün önceki izleri doğrulandı. Kullanıcının koşusunda 54 yapay sınama geçti. İnceleme önceden görülen TRAIN verisi üzerinde ajan taslağıdır. Bağımsız başarım ölçülmedi. Koşu tekrarlanmadı. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.

Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt) · 62 dal (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)
