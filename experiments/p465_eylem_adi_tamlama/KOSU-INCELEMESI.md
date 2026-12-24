# P465 · Eylem adı ve belirtisiz ad tamlaması

**Beklenen bağ 3/5’ten 5/5’e, hedef ve başın aynı bağlantıda kaynak desteği 2/5’ten 5/5’e çıktı.** Öneriler içinde tek hedef ve tek baş yolu yalnız “görselleştirme aracıdır” için kaldı. Eşgüdüm kapsamı bir konumda açık.

[Koşu sonucu](SONUC.md) · Beş konum (yerel kayıt) · 36 karşılaştırma (yerel kayıt) · Koruma (yerel kayıt)

## Hangi kanıt ne sağladı?

| Konum | Desteklenen hedef ve baş yolları | Yorum |
|---|---:|---|
| bağlama noktası | 3 × 1 | “Bağla” ve “bağ” tabanlı iki eylem adına kaynakta yer alan eksiz ad eklendi. “Hatalarını” üst baş olabilir. |
| açıklama alanına | 5 × 2 | Dört türetim ile eksiz ad açık. Kaynak “açıkla + VN_MA” ile “alan + üçüncü kişi iyelik + yönelme”. |
| Karşılaştırma tabanı | 6 × 2 | Beş türetim ile eksiz ad açık. Kaynaktaki “karşılaş + ettirgenlik + VN_MA” korundu. “Tabanı” için belirtme olasılığı da var. |
| görselleştirme aracıdır | 1 × 1 | “Araç” üzerindeki üçüncü kişi iyeliği ek fiil ve üçüncü tekil kişiden önce aynı yolda bulundu. |
| uygulama ve donanım bileşenlerindeki | 1 × 8 | İki belirten aynı sekiz iyelikli baş yoluyla uyumlu. “Donanım” eş öge, “sorunları” dış ad. Başın yalnız “donanım”a bağlanması da mümkün. |

Sütundaki iki sayı desteklenen hedef ve baş yolu sayılarıdır. Her hedef yolu her baş yoluyla eşleşmez. İlk üçünde K03.3, yalın ad için yalnız üçüncü kişi iyelikli tek baş yolunu destekledi. K08.2 önceki baş yollarını korudu. “Alanına” ve “tabanı” için ikinci kişi rakipleri K08.2’de hâlâ var. Sadece yalın ad seçilse iki türetilmiş kaynak kaybedilir. Sadece eylem adı seçilse “bağlama” kaybedilir.

P464’ten devralınan üç bağ korundu. Yalın ad seçeneği ilk aşamada yalnız “bağlama”nın kaynak desteğini geri getirdi. Ek fiil aşamasında “görselleştirme”, karma eşgüdüm aşamasında “uygulama” için önceki ertelemeler kalktı. İki hedefte de yalnız bir eylem adı yolu önerildi. “Bileşenlerindeki” için bulunma ve sıfat yapan -ki öncesinde üçüncü kişi iyeliği arandı. Sekiz yol arasındaki sayı ve adlaşma farkları çözülmedi. Kaynakla uyum, anlam ve kapsamın bağımsız doğrulaması değildir.

## Yan etkiler ve kontroller

- Önceki 36 kararın 36’sı aynı kaldı. Kaynak adayı bulunan 34 konumda hedef ve baş birlikte desteklendi. İki “kapatma” için P21’de eksiz ad yok. Dört “hakkında” bağlantısı 36’nın içinde ve görevleri açık.
- P451’de 33 doğal konum ve 16 tasarım beklentiyi karşıladı. 26 olumsuz emir doğal grubun içinde. 49 hedefin 48’inde karar aynı kaldı. D03 “Dosya silme işlemi başladı” örneğinde “sil + VN_MA” korunurken yalın “silme” eklendi. Hedef görevi ve başı değişmedi, tek yol avantajı kayboldu.
- P451’in 59 metninde hedefler dışında bir genişleme daha var. C05’te “çalışma zamanında” için “çalış + VN_MA” yanına “çalışma” eklendi. Bunu yeni bir doğru saymadım. İki genişleme de gereksiz alternatif artışına karşı izlenecek.
- Beş yerel bağ, altı olumsuz çekim, yedi ortak baş ve “yeniden başlatma ve kapatma” korundu. P465’in 84 cümlesinde beş hedef dışında yeni karar farkı yok.
- [Koşu makbuzu](runs/20261220T143606166957Z/receipt.json) ile 1.427 kaynak, 19 paket dosyası, dokuz çıktı ve 1.220 fiziksel aday listesi doğrulandı. Kullanıcının koşusunda 44 yapay sınama geçti. Koşu tekrarlanmadı. Önceden görülmüş TRAIN kayıtlarındaki bağlar ajan taslağıdır. P21 ve etiketler korunuyor. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

## Dal durumu ve dörtlü plan

[P438 ölçütlerine](../p438_dal_denetimi_archive/YONTEM.md) göre K03.3 ve K08.2 için kısmi kanıt genişledi. **62 dalda 26 kısmi, 36 doğrudan sınama bekleyen, sıfır tam doğrulanmış dal** var. Bekleyen 36 dal ile yukarıdaki 36 karşılaştırma konumu farklı sayımlardır.

[Dokuz paketin](DORTLU-PLAN.md) ilkinde K07.1 seçilen etiket, K07.2 işlem ortamı, K07.3 araca bağlı tamlayan ve K07.4 doğrudan yönerge birlikte incelenecek. P406–P409 ve P412’den 14 ana konum, beş tıklama dışı karşı örnek ve bir ek ilgi bağlantısı ayrıldı. Ana grubun 12 farklı metni var. Üç K07.2 hedefinde de aday listesi boş. Her dalda metin bağlantısı ve mevcut P21 yolu ayrı ölçülecek. Üç yazım ve 52 eski aday eksikliği ayrılmış olarak kalıyor.

62 dal (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)
