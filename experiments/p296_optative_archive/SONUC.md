# P296 · -ayım / -eyim ile birinci tekil istek kipi

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [D120–D129](DESENLER.md) · İnceleme önerileri (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**17 TRAIN konumunda bağlam, kaynakta seçilen yol yerine fiil + istek + birinci tekil kişi okumasını destekliyor.** Üçü P295’teki iki “kalayım” ve bir “kazanayım”. Kalan 14’ü bu taramayla ayırdık. 17’sinin de P15 ve P21 adayları arasında önerilen fiil yolu var. Bu, etiket incelemesi için bir bulgu. Modelin 17 sözcüğü yanlış seçtiği anlamına gelmiyor.

## Kaynağın gösterdiği ve bağlamın eklediği

P15 TRAIN’de 364.498 konumu taradık. Türkçe küçük harf dönüşümünden sonra **-ayım ile biten 87, -eyim ile biten 84** konum bulduk. Toplam 171 konumda 94 özgün yazılış var.

| Kaynak ve aday durumu | Konum | İnceleme |
|---|---:|---|
| Kaynakta +Opt+A1sg | 82 | P295’teki 47 yazılışın 82 adresi de aynı. Bunlar kaynak sayıları. |
| Başka etiket, istek adayı var | 21 | 17 fiil önerisi, üç “deneyim” adı ve bir “olayım” iyelik önerisi |
| P15’te istek adayı yok | 68 | 66 benzer son ve iki “söyliyeyim” |
| **Toplam** | **171** | Her TRAIN konumu bir kez sayıldı. |

P15’te 103 konumda toplam 106 istek adayı var. P21’in aday listesi kayıtlı 124 konumunun 65’inde bu kip ve kişi birlikte görülüyor. Bunların 44’ü kaynak etiketiyle uyumlu, 21’i diğer etiketli grup. P21’de liste bulunmayan konumları sıfır aday saymadık.

17 fiil önerisi **13 yazılış ve 12 belgeye** dağılıyor. Kaynaktaki yolun nasıl kurulduğu sonraki inceleme için önemli.

| Kaynakta seçilen yapı | Konum | Önerilen fiil okumaları |
|---|---:|---|
| Ad + yönelme + bildirme | 8 | çalayım × 3, deneyeyim, ekeyim, gezeyim, tozayım, kazanayım |
| Ad + bildirme | 4 | kalayım × 2, olayım × 2 |
| Eylem adı + yönelme + bildirme | 4 | tüketmeyeyim, inmeyeyim, vermeyeyim, getirmeyeyim |
| Ortaçtan adlaşma + yönelme + bildirme | 1 | uyanayım |

16 öneri iç eğitimde, yalnız “ekeyim” iç değerlendirmede. Önerilen 17 konumun fiil yolları P21 tam eğitim yol sayımında hiç etiketlenmemiş. Aday üretimi ile o adayı destekleyen etiketlerin bulunması ayrı meseleler.

## Desen

[Desen kayıtları](DESENLER.md) birlikte incelediğimizde 99 konum ve 60 yazılış elde ediyoruz. Bu bir çalışma kümesi. Öneriler etiketlere aktarılmadı.

- **Ünsüz sonlu 69 gövde** içinde `kal + a + yım` ve `bak + a + yım` gibi okumalar var. “Edeyim”de et- kökü yüzeyde ed- oluyor.
- **Düzenli ünlü sonlu 24 gövde** için `söyle + ye + yim`, `açıkla + ya + yım` ve `dene + ye + yim` örnekleri var. İki “diyeyim” için de- → di- değişimini ayrı tuttuk.
- **Dört olumsuz biçimde** `ver + me + ye + yim` ve `ver + me + ye + ∅ + yim` aynı yazıyı verebiliyor. Birincide -me olumsuzluk, -ye istek. İkincide -me eylem adı, -ye yönelme, ∅ bildirme. “İsim vermeyeyim ama” sözünde ilk yolu öneriyoruz.

**“Olayım” en açıklayıcı karşılaştırma.** “Nasıl olayım?” ve “rezil olayım” için `ol + a + yım`, “algılama olayım da kalmamıştı” için `olay + ım` iyeliği önerildi. Kaynak üçünde de `olay + ∅ + ım` seçmiş. DEV’de “Aşırı gündemde olayım diye bir derdim yok” için P21 aynı ad yolunu kabul etmiş. “Gündemde ol-” daha uygun görünüyor. Bu son yorum DEV kaydına ayrı bir not olarak eklendi.

Gerçek ad yüklemlerinde “ben babayım” ve “bir anneyim” korunmalı. “Dört günlük deneyim” bir ad, “şansımı deneyeyim mi” bir eylem. [Desen kayıtları](DESENLER.md) ise yazım incelemesi gerektiriyor. Bir kaynak etiketi boş, diğerinde P21 araması sıfır adayla sonuçlanmış. Bu ikisini 17 öneriye katmadık.

## Kayıtlı seçimler

| Bölüm | Tam yol kaynakla aynı | İstek etiketli kaynaklarda aynı yol | P21 canlı kabul |
|---|---:|---:|---:|
| P259 iç değerlendirme | 14/18 | 8/9 | — |
| CALIB | 30/35 | 15/17 | — |
| DEV | 18/18 | 7/7 | 14/18 |

İç değerlendirme TRAIN’in alt kümesi. Dört yazılış iç eğitimde görülmemiş. “Dolaşayım” ve “içindeyim” kaynakla aynı. “Dokunayım”da kip korunurken kök ve çatı farklı. “Ekeyim”de P21’in seçtiği fiil, domates ve biber bağlamıyla uyumlu görünüyor. Dört kaynak kökü ve ilgili desenler iç eğitimde ayrı ayrı mevcut. Buradan yeni kök bulma başarısı çıkarılamaz.

CALIB’de **“hepsini tadayım derken” ve “ilgi duyayım diye”** için erişilebilir fiil yerine ad, yönelme ve bildirme seçilmiş. DEV’de kaynakta istek kipli yedi seçim de kabul edilmiş. “Gündemde olayım” bu yedinin dışında. Kaynakla tam uyum bağlamı doğrulamaya yetmiyor.

BOUN ve IMST TRAIN’de 85 son eşleşmesinin 44’ü birinci tekil istek etiketi taşıyor. IMST’de ayrıca “diyem” aynı etiketle geçiyor. BOUN’daki “demeyeyim” ve “demiyeyim” farklı etiketlenmiş. Bunlar ayrı kaynak tanıkları.

## Arşiv ve devam

310 adresin 16’sı P295 arşivinde vardı. 294 yeni adresle toplam **22.135 kayıt ve 129 kart** oldu. Öneriler (yerel kayıt) ajan taslağı. Mevcut TRAIN, iç değerlendirme, CALIB ve DEV kayıtları geliştirme amacıyla okundu. Bağımsız değerlendirme yapılmadı. P21, sözlük, kimlikler, kaynak etiketleri ve modeller değişmedi. Deney başlatılmadı. Kapalı TEST açılmadı.

**P297 önerisi** [Desen kayıtları](DESENLER.md) birlikte incelemek. tat- ve duy- için fiil, ad ve gerçek yönelme örneklerini karşılaştır. “Hepsini” nesnesi, “ilgi duy-” kalıbı ve sağdaki “derken / diye” bağlarının ayrım gücünü kayıtlı örneklerden araştır.
