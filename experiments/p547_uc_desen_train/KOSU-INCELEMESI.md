# P547 incelemesi · 489 eşleşme korundu, TRAIN’de 403 kayıp

**P185’i deney tabanı olarak koruyalım. Üç deseni bu hâliyle otomatik seçiciye aktarmayalım.** Geliştirme panelinde 489 eşleşmenin tamamı korundu. TRAIN’de sağ ad başı kuralı 403 kaynak eşleşmesini bozdu. 403 değişikliğin tamamında fiziksel token dizisi aynı kaldı.

Koşu raporu (yerel kayıt) · 403 kaybın bağlamı (yerel kayıt) · 139 panel dışı kök (yerel kayıt) · Aynı iki sözcükte farklı etiketler (yerel kayıt) · [Denetim özeti](kosu_incelemesi.json)

## 515 konumda koruma

| Panel | Önce | Sonra | Önceki anahtar ve kimlik dizisi korundu |
|---|---:|---:|---:|
| DEV | 390/412 | 390/412 | 390/390 |
| P225 web | 99/103 | 99/103 | 99/99 |
| Toplam | 489/515 | 489/515 | 489/489 |

P185’in ilk 484 kazanımı, P546’nın beş yeni kazanımı ve 484 içindeki 25 benzer kontrol korundu. 15 A1 eksikliğinde öneri değişmedi. Kalan 11 erişilebilir uyuşmazlıktan yalnız “ettiklerini” değişti. P547, P546’nın kişi ve çoğul kararını uygulamadığı için P185 önerisine döndü. Her iki tercih de kaynaktan farklı.

## TRAIN’de üç desen

| Desen | Karşılaştırma | Kök | Belge | İlk eşleşme | Son eşleşme | Kazanım | Kayıp | Token dizisi değişti |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sıfat-fiil ve sağ ad başı | 967 | 190 | 214 | 966 | 563 | 0 | 403 | 0 |
| Değerlendirme yüklemi | 0 | 0 | 0 | — | — | — | — | — |
| Etkin kök ve edilgen çatı | 13 | 7 | 6 | 13 | 13 | 0 | 0 | 0 |
| Tekil toplam | 980 | 192 | 215 | 979 | 576 | 0 | 403 | 0 |

**Başlangıçta düzeltilebilecek hata yoktu.** Üç yapının P185’in ilk tercihine göre bulduğu 980 karşılaştırmada kaynak yolu sunulan 979 konumun tamamı zaten doğruydu. “Süslenemediği” için kaynak yolu yoktu. Bu örneklem doğru çözümü bozma riskini ölçtü. Hatalı bir ilk tercihi ne sıklıkta düzeltebileceğimizi bu sonuçtan çıkaramayız.

Tam TRAIN taramasında 295.907 uygun konumun 287.389’unda kaynak yolu mevcuttu. 8.050 konumda yol eksik, 468 konum karşılaştırma dışıydı. Kaynak yolu olanlarda eşleşme 287.359’dan 286.956’ya indi. P185’in başlangıçtaki 30 uyuşmazlığının hiçbiri bu üç karşılaştırmaya girmedi. Önceden eğitilmiş P185’in bu TRAIN sayıları bağımsız başarı ölçümü sağlamaz.

## Panel dışı kökler

Kökü, P185’in ilk tercihindeki sözlük biçimiyle saydık. 515 konumun bütün adaylarında 478 farklı kök var. Bunların dışında kalan bir kök modelin eğitimi sırasında görülmüş olabilir.

| Desen | Konum | Farklı kök | Belge | Kaynak erişilebilir | Korundu | Kayıp |
|---|---:|---:|---:|---:|---:|---:|
| Sıfat-fiil | 338 | 138 | 119 | 337 | 204 | 133 |
| Değerlendirme yüklemi | 0 | 0 | 0 | — | — | — |
| Çatı | 9 | 3 | 2 | 9 | 9 | 0 |
| Tekil toplam | 347 | 139 | 119 | 346 | 213 | 133 |

Erişilebilen 346 örneğin %61,56’sı korundu. 64 kök ve 63 belgede 133 kayıp var. 74 kökte ölçülebilir örneklerin tümü korundu. 33 kökte hem korunan hem kaybedilen örnek var. 31 kökte bütün ölçülebilir örnekler kaybedildi. Bir kökte yalnızca eksik aday var. “Sil” ve “taşı” her iki desende de geçtiği için toplamda birer defa sayıldı.

Kayıpların kalan 270’i paneldeki 37 köke ait. Toplam 403 kayıp 101 köke ve 155 belgeye yayılıyor. Tek bir köke özel düzeltme yeterli görünmüyor.

## Sağdaki adı bulmak neden yetmedi?

Kural tüm kayıplarda aynı kök ve iyeliği koruyup -DIK için ad yolunu sıfat-fiil yoluna çevirdi. P185’in fiziksel dizisi ve P547’nin alternatif dizisi birebir aynı. Bu fark morfolojik etiketleri kullanan işlemler için önemli. Dil modeli performansı ölçülmedi.

- 353 konumda ilk komşu, 45 konumda ikinci, beş konumda üçüncü komşu baş sayıldı. Sadece pencereyi daraltmak sorunu çözmez.
- Baş sayılan sözcüklerden 343’ünün kaynakta son türü ad, 16’sının özel ad. Diğer 44’ünde farklı bir tür var. “Gördüğü en sevimli mahlûklardan” örneğinde kural “en” üzerinde durmuş. Kaynak “en” için zarf veriyor.
- “Takdirde” 20, “sürece” 19, “zaman” 13, “halde” 10 kayıpta baş sayıldı. “Olduğu ortaya çıkmış” ve “simgelediği iddia edildi” gibi örneklerde sağdaki ad bir birleşik yükleme katılabilir.
- TRAIN’de “bilmediğiniz şeyleri” aynı yazımla iki ayrı cümlede hem sıfat-fiil hem ad olarak etiketlenmiş. “Giydiğin elbiseyi” gibi bağlamlarda da niteleme okuması dilsel açıdan güçlü görünüyor. Kayıplara değen 9 farklı ikilinin -DIK biçimi TRAIN’de iki etiketi de taşıyor. Aynı iki sözcük farklı cümlelerde farklı görevler üstlenebilir. 403 sayısı kaynağa göre kesin kayıptır. Her birinin dilsel hata sayılıp sayılmayacağı ayrı bir inceleme gerektirir. Bu yorumlar ajan taslağıdır.

## Üç açık örnek

[Kaydedilmiş komşular ve yollar](UC-ORNEK.md) üzerinden inceleme yapıldı.

- **Ettiklerini** için “aldıklarını → söylüyorlar” koşutluğu doğrulandı. Kaynak çoğul ad ve üçüncü tekil iyelik, P185 çoğul ad ve üçüncü çoğul iyelik, P546 ayrı çoğul eki olmadan üçüncü çoğul iyelik istiyor. Koşutluk tek başına bu ayrımı çözmüyor.
- **Vardıklarını** için arama “FP ve DYP’den” içindeki “ve” sözcüğünde durdu. Sonraki “beklediklerini söyledi” dizisi pencerede mevcut. Öbek içi bağlaç ile cümle sınırını ayırmak gerekiyor.
- **İster** için ilk tekrarda “kartınızdan” ayrılma hâli taşıyor. İkinci öbekte “Hesabı’nızdan” araması tamamlandığı hâlde sıfır aday var. “Biriktirin” çekimli fiil olarak görüldü. Bağlaç kararında eksik olan kanıt sağdaki ayrılma hâli. Bu komşu açığı, 15 hedef eksikliğine ayrıca eklenmedi.

## P548 önerisi

Sağ ad başını doğrudan değişiklik yapan kuraldan çıkarıp kanıt olarak değerlendirelim. Önce mevcut P543 A iç modelinin ayrılmış konumlarında hem ad hem sıfat-fiil yolunun bulunduğu çiftleri ilk seçimden bağımsız sayalım. İlk tercih doğru ve yanlış olanları ayrı tutalım. Zaman ve koşul yapıları, birleşik yüklemler, gerçek niteleme ve kaynak ayrışmasını aynı karşılaştırmada izleyelim. P547’nin 403 kaybını, P546’nın üç niteleme kazanımını ve 489 panel eşleşmesini koruma grupları olarak tutalım. Diğer iki desen için değişiklik önerilebilecek yeterli doğal örnek bulunana kadar otomatik karar vermeyelim.

## Denetim

20261223T044354851979Z koşusunda 370 kaynak, 13 paket dosyası, 82 sınama kaydı, 6 TRAIN parçası ve 17 çıktı doğrulandı. 27.512 cümlenin kayıtlı kararları P542 adresleri ve P435 referanslarıyla, panelin 515 konumu P545 ve P546 ile karşılaştırıldı. Yeni tarama veya eğitim başlatılmadı. A2, üretim, etiketler, BPE ve P21 değişmedi. Kapalı TEST açılmadı.
