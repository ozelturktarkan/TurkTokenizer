# P284A · P1–P13 morfolojik desenleri · 15 Aralık 2026

[Desen kayıtları](DESENLER.md) · [Sekiz yeni kart](DESENLER.md) · [39 kaynak notu ve rapor](KAYNAKLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P284](../p284_cok_archive/SONUC.md)

P7–P13’te aynı sözcük için aday bulunması, doğru adayın seçilmesi, kabul edilmesi ve kaynaktaki etiketin doğruluğu ayrı ayrı izlenebiliyor. Yeni sözcükler için en yararlı iki malzeme P12’nin türetim şablonları ve P13’ün aynı yazılışı farklı eklerle çözen cümleleri. Bunların hiçbiri tek başına görülmemiş sözcük başarısını ölçmüyor.

## P7 · Bağlam ipuçları nerede yetersiz kaldı?

P7’de 16.402 rakip adaylı TRAIN konumundan 1.323’ü zor örnek olarak ayrılmış. [Desen kayıtları](DESENLER.md) üç özellik ailesi de olumlu aday ile rakibe aynı değerleri vermiş. Bunların 322’sinde iki çıktı da ad. Böyle bir çiftte yalnız sözcük türünü bilmek iyeliği belirtmeden ayırmaya yetmiyor.

Birleşik DEV kolunda değişen 17 kararın altısı uyum kazandı, altısı uyum kaybetti, beşi iki durumda da uyumsuz kaldı. Dört koldaki 45 değişim kaydı 18 ayrı konuma ait. P6.1’in BPE’ye çektiği, hedefi belirli 61 CALIB uyuşmazlığını [Desen kayıtları](DESENLER.md) eşleştirince 13’ünde uyumlu başka analiz, 12’sinde yalnız uyumlu sözlüksel görünüm bulundu. 36’sında ikisi de yoktu. Kaynağı belirsiz iki CALIB konumu ayrı tutuldu.

IMST eğitim çiftleri (yerel kayıt) ve DEV ile CALIB kayıtları (yerel kayıt) 3.341 ayrı adres içeriyor. CALIB’deki 2.266 sözcüğün cümlesi ve karakter aralığı doğrulandı. TRAIN’de aynı biçimin birden çok geçtiği ve yerinin kesinleşmediği cümlelerde sözcük sırası korundu, vurgunun yeri tahmin edilmedi.

“Çok” için 15 TRAIN ve dört CALIB adresi eski IMST’ye ait. [Desen kayıtları](DESENLER.md) 1.739 konuma eklenmediler. “Geri çekilirken” örneği (`IMST/TRAIN/imst:00084111_58/7`) sıfat ve zarf adaylarını karşılaştırıyor. “Geri vokal” kalıbına kanıt olarak sayılmadı.

## P8–P12 · Hangi boşluk nasıl kapandı?

Aynı 512 TRAIN cümlesinde 5.544 konum var. Kaynağı bilinmeyen 32 konum her satırdaki iki sayının dışında. [Desen kayıtları](DESENLER.md) ilk 587 kaydı ve aşamalar arasındaki geçişleri gösteriyor.

| Aşama | Hedefe erişilebiliyor | Bilinen hedefe erişilemiyor | Önceki açık kuyruktan çıkan |
|---|---:|---:|---:|
| P8 | 4.962 | 550 | — |
| P9 | 5.089 | 423 | 127 |
| P10 | 5.146 | 366 | 57 |
| P11 | 5.203 | 309 | 57 |
| P12 | 5.248 | 264 | 45 |

P8’de erişilebilen beş hedefte ayrıca yüzey ve ID uyuşmazlığı vardı. P9 bunları da kapattı. İlk kuyruğun hesabı 550 + 5 + 32. P12’de 264 açık hedefe 32 bilinmeyen eklenince 296 konum kalıyor.

P12’de kuyruktan çıkan **45 konumun 31’i şablon, 14’ü bağlama özgü etiket değişikliği** ile açıklanıyor. Hepsini aday motorunun ürettiği yeni yollar olarak saymak kazanımı şişirirdi.

- [Desen kayıtları](DESENLER.md) kapsamında 16 düzeltmenin 15’i P12’de kabul edildi. “Didim” için doğru özel ad yolu bulunamadı. “Vinci’nin” eski yanlış hedefiyle zaten erişilebilir olduğu için 16 düzeltme arasında bulunuyor ama 14 yeni erişime girmiyor. Belirsiz 124 konum korundu.
- [Desen kayıtları](DESENLER.md) kapsamında 24 kök ve tür şablonunun 962 TRAIN konumu eşleştirildi. Örneğin “oyuncu” için oyun + N_AGENT, “yönetici” için yönet + V_AGENT kullanılmış. P21’in rakip adaylı eğitim üstverisinde 802 şablon konumu ve dört etiket düzeltmesi aynı yol başlangıcıyla doğrulandı. Geri kalanların bu dosyada görünmemesi, eğitimde hiç görülmediklerini kanıtlamıyor.

## P13 · Toplamın gizlediği iyelik değişimi

[Desen kayıtları](DESENLER.md) P14’te aynı adreslerle bulundu. 19 hedef düzeltildi, biri korundu, biri karantinaya alındı. Bu işlemler önceki arşivde kayıtlı.

Ayrı hazırlanan 13 kısa cümlede P12, P14 ve P16’nın her biri sekiz uyumlu seçim, yedi uyumlu kabul, beş uyumsuz kabul ve bir BPE verdi. P16 “Onun kitabı masada.” cümlesinde iyeliği bulurken “Kitabı okudum.” cümlesinde belirtmeyi kaybetti. İleride iki yönü de korumak için bu çifti birlikte izlemek gerekir.

## P1–P6 · İlk kayıtların katkısı

[Desen kayıtları](DESENLER.md) telaffuz ve düzeltme işaretinin 25 karşıt çiftteki etkisini koruyor. İkisi birlikte 9/25’ten 25/25’e çıkarken genel DEV kök ve tür uyumu bir konum geriledi. [Desen kayıtları](DESENLER.md) P2’nin sözlüksel görünüm ayrımını ve P3–P4’ün 15 kısa örneğini P13’e bağlıyor. “Senin evin büyük.” ile “Evin kapısı açık.” her iki dizide ortak. P5’teki 63 ek özellik uyumu kişi, çatı ve olumluluk aktarımıyla ilgili. P6.1’in 64 DEV ve 63 CALIB kaydı kabul kararını izlemek için korundu.

## Arşiv hesabı ve sınırlar

Erken tanıklar (yerel kayıt) içinde 25 ses çifti ve 26 benzersiz kısa örnek bulunuyor. Bunlara 3.341 IMST ve 1.663 TRAIN adresi (yerel kayıt) eklenince 5.055 kayıt elde edildi. P284’le ortak 56 adres birleştirildi. Bunların 24’ü tarihçe, 16’sı iç değerlendirme, 16’sı TRAIN sınır kaydı. Böylece 14.320 kayda 4.999 yeni adres eklendi. **19.319 aranabilir kayıt ve 36 kart** var. Bir konum birkaç kartta yer alabilir. Bu sayılar düzeltilmiş hata sayısını göstermiyor.

P55’ten gelen sekiz sözcüğün tarayıcıdaki vurgu konumu bu kopyada düzeltildi. Kaynak cümleler ve eski arşivler korundu. Desen yorumları ajan taslağıdır. Bu çalışma mevcut geliştirme kayıtlarını kullanıyor. Bağımsız insan doğrulaması veya yeni başarı ölçümü yapılmadı. P21, eğitim etiketleri ve üretim değişmedi. Deney, eğitim, yeniden puanlama ve kapalı TEST erişimi yok.
