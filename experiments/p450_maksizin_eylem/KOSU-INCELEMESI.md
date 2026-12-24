# P450 · “-maksızın / -meksizin” hangi eyleme bağlandı?

Koşu raporu (yerel kayıt) · 96 karşılaştırma (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**K13.6 son koşulda 24 konumun tamamında P342’de önerilen sözcüğe bağlandı.** Her birinde seçilen sözcüğün kaynak anahtarı ve zarf-fiilin kök ile çatı dizisini koruyan teknik yol uyumlu kümedeydi. 16 çekimli fiil ve sekiz fiilimsi hedefi eşleşti. TRAIN içindeki INNER 0 grubunda 22/22, INNER 1 grubunda 2/2 uyum var. Her iki grup da daha önce incelenmiş geliştirme verisidir.

## En çok hangi kanıt işe yaradı?

| Koşul | Çekimli fiil | Fiilimsi | Adres ve iki yol birlikte | Ek kontroller |
|---|---:|---:|---:|---:|
| İlk eylem adayı | 6/16 | 5/8 | 11/24 | 12/14 |
| Çekimli yargı | 16/16 | 0/8 | 16/24 | 11/14 |
| Yan cümle ve mastar da var | 16/16 | 5/8 | 21/24 | 13/14 |
| Sıfat-fiil ve öbek de var | 16/16 | 8/8 | 24/24 | 14/14 |

Yalnız çekimli yargıya geçmek on bağlantıyı düzeltti, beş fiilimsi bağlantısını bozdu. Yan cümle ve mastar kanıtıyla “istediğim”, “kalkmak”, “üstlendiğini”, “filtrelemek” ve “girmesinin” eşleşti. Son koşul bu 21 eşleşmeyi koruyup üç örneği daha çözdü.

| Konum | Önceki sorun | Son karar |
|---|---|---|
| M01 · durmaksızın | İlk aday “yiyip”, çekimli yargı “işitiyordu” | “yiyip bitiren” öbeğindeki “bitiren” |
| M22 · isim vermeksizin | “Gelenler” adresi doğruydu. Çekimli fiil yolları kaynak anahtarını içermiyordu. | Adlaşmış sıfat-fiil okuması iki yolu destekledi. Kaynak anahtarı bunlardan biri. |
| M24 · ayırım gözetmeksizin | Çekimli fiil bulunamadığı için bağ ertelenmişti. | “yargı yetkisini kullanan” içindeki “kullanan” |

Ek kontrollerde (yerel kayıt) sekiz beklenen bağ, dört erteleme ve iki farklı ek denetimi uydu. “Düşünmeden” ve “kıpırdamadan” K13.6’ya girmedi.

## Korunan yollar ve açık ayrımlar

- **M10 ve P449 S15** aynı cümledir. Birim sınırları ve P21 adayları aynı kaldı. “Girer girmez” ve “kapıyı kapatmaksızın” aynı “koşuyor” adresi ve anahtarıyla uyuştu. Ortak cümle bir kez sayıldı. Geriye kalan 23 cümlede de 23 eşleşme var.
- **M12 ve M21** aynı “silebilir” çözümlemesine bağlandı. “Bakılmaksızın”daki edilgenlik eki korundu. “Bakmaksızın”a edilgenlik eklenmedi.
- **M10 ve M24** için [P353’ün](../p353_maksizin_roots_archive/SONUC.md) “kapat-” ve “gözet-” tercihleri korundu. “Kapa + t” ve “göze + t” de kaldı. 23 değerlendirilebilir kök tercihinin 21’i tek başına kaldı.
- **M08** için “kıpırdanmaksızın” sözcüğü “yattı”ya bağlandı. [P414’te](../p414_cati_sayi_kapsam_archive/SONUC.md) önerilen dönüşlü yorumun P21’de karşılığı yok. Eldeki tek zarf-fiil yolunda VOICE_PASS bulunuyor. Bu nedenle M08 kök tercihi sayımının dışında ve seçici hatası sayılmadı.

[P342’nin](../p342_maksizin_archive/SONUC.md) eski CONV_MADAN anahtarı 24 konumun hiçbirinde adaylar arasında yok. Aynı kök ve çatıyla CONV_MAKSIZIN yolu 24/24 konumda var. Arşivdeki aday havuzları değişmedi. Hiçbir zarf-fiil yolu kaybedilmedi. Kaynak dönüşümü ve eğitim etiketleri değiştirilmedi.

**24/24, bağlantı ve uyumlu yolların korunması ölçüsüdür.** Bağlanılan sözcüğün 14 konumda tek, on konumda birden fazla destekleyen çözümlemesi var. İki tarafta da tek teknik yol kalan konum sayısı 12. Bu 12’ye çatı yorumu açık M08 dahil.

## Dal durumu ve öneri

[P438 ölçütüyle](../p438_dal_denetimi_archive/YONTEM.md) K13.6 doğrudan sınama gördü. Doğal panelin tamamı olumlu örneklerden oluşuyor. Olumsuz kontroller tasarlanmış cümleler ve farklı eklerle sınırlı. Özellikle aynı biçimin rakip bir ad okumasını gerektiren bağlamlarda yanlış eleme riski açık. Bu nedenle P449 sayımındaki (yerel kayıt) dokuz kısmi dal ona çıktı. Doğrudan sınama bekleyen 52 dalın 16’sı sözdizimi, 36’sı anlam veya gönderge kanıtı gerektiriyor. Tam doğrulanmış dal yok.

**P451 önerisi** K08.1–K08.4 için eylem adı, olumsuz emir ve olumsuz eylem adını birlikte sınayalım. [P405’teki altı “tanımlama”](../p405_tanimlama_desen_kontrolu_archive/SONUC.md), [P415’teki 26 olumsuz emir kontrolü](../p415_tanimlama_ikinci_inceleme_archive/SONUC.md) ve M10’daki “kimsenin görmemesi için” toplam 33 konum veriyor. P415’in ikinci kez incelediği iki “tanımlama” bu altının içinde. “Kimin üye olmadığını tanımlama” örneğinde olumsuzluğun hangi sözcükte bulunduğunu ayrıca izleyelim.

[Koşu makbuzu](runs/20261218T203436860797Z/receipt.json), 947 kaynak, 15 paket dosyası, altı çıktı, 41 yapısal sınamanın kaydı ve 96 karşılaştırma doğrulandı. Deney tekrarlanmadı. P21 ve üretim davranışı değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
