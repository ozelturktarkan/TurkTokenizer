# P277 · Görüşmeden, uygulamadan, bulunmadan

15 Aralık 2026 · [Üç inceleme kartı](INCELEME.md) · [Ortak karar ölçütleri ve 50 kayıt](KARAR.md) · [Makbuz](receipt.json)

**Üç konumdan yalnız B05 için yeni bir çözümleme öneriyorum.** Bu öneri kökü ve kök türünü değiştiriyor. B06’da “komut”un cümledeki görevi, R023’te ise fiilin tabanı belirsiz kaldı.

| Konum | Karar | Gerekçe |
|---|---|---|
| B05 · `3.319.54/1` | **görüşme + den → görüş + meden** | “Rehberinizle görüşmeden tesisten ayrılmayın” sözünde “tesisten” ayrılınan yeri, görüşme ise önce yapılması istenen işi gösteriyor. |
| B06 · `2.1.2783/7` | Açık · özne veya nesne | “Komut uygulamadan menüyü kapatır” için bir komut yürütmeksizin kapatma yorumu daha güçlü. Yine de “komut” özne olabilir. Yakın bağlam menüyü kimin kapattığını göstermiyor. |
| R023 · `3.273.2/2` | Açık · kök veya edilgenlik | Alıntıdaki “367 oy bulunmadan” bir ön koşul bildiriyor. Oyların mevcut olması ile oyların sağlanması farklı fiil yollarına karşılık geliyor. |

## B05’i neden ayırdım?

Bir önceki cümlede “öncelikle tur rehberinizle görüşerek nedeninizi açıklayın” deniyor. P15’in “görüşerek” için tek adayı **görüş** fiilinden başlıyor. B05’te ise P21’in iki zarf-fiil adayı var. Bunlardan yalnız “görüş + meden” bu konumun P15 listesinde de yer alıyor. “Gör + üş + meden” ayrıca işteşlik içeriyor. İki cümlede aynı eylemin önerilmesi ilk yolu destekliyor. Önceki cümlenin etiketi bağımsız doğrulama sağlamıyor.

Kayıtlı ad kökü `ZL:8909`, önerilen fiil kökü `ZL:8910`. B05 taslağı (yerel kayıt) bu yüzden önceki 47 son ek önerisinden ayrı tutuldu. Eğitim için uygulanabilir olarak işaretlenmedi.

## İki açık kayıtta ne eksik?

- **B06** için aynı yönergenin açıkça adlandırılmış öznesi yardımcı olurdu. P15’te yazılımı anlatabilen “uygulama + dan” da bulunuyor. Bu yolun P21’de eksik olması zarf-fiil yorumunu kanıtlamıyor.
- **R023** için aynı iddianın oyların mevcut olduğunu veya kim tarafından sağlandığını açıkça söyleyen bir anlatımı yardımcı olurdu. Sonraki “Bulunamazsa” örneğinde P15 doğrudan “bulun”u seçmiş olsa da edilgen “bul + un” adayları da var. İki bağlamın aynı durumu anlattığı kesinleşmiyor.

## İlk 50 konumun durumu

[Özetteki konum dökümü](summary.json) 47 aynı tabanda son ek önerisi, 1 ayrı kök ve tür önerisi, 2 açık kayıt içeriyor. Bu sayılar seçilmiş TRAIN örneklerindeki **ajan taslaklarını** gösteriyor. Bunlardan model başarısı veya doğrulanmış hata oranı hesaplanamaz.

Karşı okumalar (yerel kayıt) ek bağlam incelemesinden önce kaydedildi. 16 TRAIN cümlesi (yerel kayıt) üç hedefi de içeriyor. İnceleme verisinde (yerel kayıt) üç konumun 11 P21 adayı, kaynak etiketleri, fiziksel yollar ve yalnız karşılaştırmada kullanılan sekiz konum var.

Deney, eğitim ve puanlama yapılmadı. Kaynak etiketleri, P21, A1 sözleşmesi, A2/A3 ve üretim seçimi korundu. Kapalı TEST açılmadı.
