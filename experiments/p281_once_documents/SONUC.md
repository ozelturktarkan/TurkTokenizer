# P281 · “Önce”nin hedef etiketi belgeye göre değişiyor mu?

15 Aralık 2026 · Beş çift ve sınır örnekleri (yerel kayıt) · [Seçim yöntemi](YONTEM.md) · [Özet](summary.json) · [Makbuz](receipt.json)

**P280’deki örüntü beş başka belgede de görüldü.** Her belgeden biri ad tümlecine bağlanan, diğeri sıralama bildiren iki “önce” seçtim. On konumun tamamında hem edat hem zarf adayı vardı. P15 kaynağı ve P21 eğitim hedefi her seferinde zarfı gösterdi.

## Aynı belgede iki kullanım

3.319 belgesinde iki farklı soru yanıtlanıyor.

- **E05** · “Seyahatten **önce** gideceğiniz ülkenin koşullarına kendinizi alıştırmak için …” Hangi olaydan önce bilgi edinilmeli? Seyahatten. İlk yorumum edat.
- **Z05** · “… **önce** şehir turları gerçekleşir, daha sonra otele yerleşilir.” İlk yapılan iş hangisi? Şehir turu. İlk yorumum zarf.

İki cümlede de hedef küçük harfli “önce”. Dokuz adayın anahtarları ve kayıtlı seçim aynı. Bu iki satırı kullanan bir eğitim sürecinde iki işlev için ayrı hedefler gösterilmiş olmuyor.

| Belge | Ad tümleci · ilk yorum edat | Sıralama · ilk yorum zarf | Kayıtlı türler |
|---|---|---|---|
| 1.8 | olayın doğuşundan önce | önce Rusya, sonra da ABD ve Avrupa | zarf / zarf |
| 1.15 | öğleden önce | önce kocasına baktı, sonra … iki adım attı | zarf / zarf |
| 1.17 | vaktinden önce | önce irkildi ve sonra gülümsedi | zarf / zarf |
| 3.217 | maçtan önce | Önce Fenerbahçe, sonra Karşıyaka | zarf / zarf |
| 3.319 | seyahatten önce | önce şehir turları … daha sonra otele … | zarf / zarf |

**Yazım ve tekrar denetimi** · Yalnız 3.217’deki sıralama örneği “Önce” ile başlıyor. Bu belgenin iki cümlesini de çıkarınca dört belgede sekiz küçük harfli konum kalıyor. Aday listeleri sekizinde de aynı ve hepsinde zarf kayıtlı. 3.217’de iki cümlenin de bire bir tekrarı vardı. İkinci geçişleri saymadım.

## Adaylar ve hedefler

| İşlev | P15 adayı | P21 tam anahtarı | Kök kaydı | Ana grupta kayıtlı hedef |
|---|---|---|---|---:|
| Zarf | `önce+Adverb` | `["önce","ADV",[],"ADV"]` | `ZL:18382` | 10 |
| Edat | `önce+Postp+PCAbl` | `["önce","ADP",[],"ADP"]` | `ZL:18384` | 0 |

Kaynak ve eğitim kayıtları (yerel kayıt) her iki yolun da 10 ana konumda ve beş sınır örneğinde bulunduğunu gösteriyor. P15 ile P21 aynı etiket kararını aktarıyor. Bu nedenle bu iki kaydı bağımsız tanıklar olarak saymadım. Burada model tahmini ölçülmedi.

E grubundaki beş sol tümlecin kaynak çözümlemesinde de ayrılma durumu var. “Doğuşundan” fiilden türemiş bir ad. “Öğleden”, “vaktinden”, “maçtan” ve “seyahatten” ad kökünden başlıyor. “Öğleden”, “Maçtan”, “Seyahatten” ile sınır grubundaki “şeyden” ve “Marmaris’ten” için ayrı P21 seçici eğitim satırı bulunmuyor. Aday arşivinde (yerel kayıt) bu sözcüklerin her birinin kaynakla eşleşen tek bir anahtarı var. 15 “önce”nin kendi eğitim satırları ise eksiksiz.

## Kurala dönüşmemesi gereken iki kestirme

1. **Solda “-dan” görmek edat seçmek için yeterli olmuyor.** S04’te “belediye tarafından önce mühürlendiğini, sonra içinin boşaltıldığını” deniyor. “Belediye tarafından” yapanı belirtiyor. “Önce” ilk işlemi tanıtıyor.
2. **Sağda “sonra” görmek de sıralama çifti kurmaya yetmiyor.** S02’de “on yıl kadar önce” geçmişteki zamanı belirtiyor. Sonraki “sonra” cümledeki iki olayın sırasını veriyor.

S01’de “her şeyden önce” kalıp, S03’te “bir gün önce gelmişti” süre ve ulaşma, S05’te “Marmaris’ten önce” kısa ve eksiltili bir bağlam. Beş sınır örneğinin de kaynak hedefi zarf. Bu beş konumu ana karşılaştırmaya katmadım.

## Sonucun sınırı

2.1 dışında 219 iç TRAIN belgesinin ham metnini taradım. 130 belgede 334 konum buldum. Seçim kaydında (yerel kayıt) görülen bu 334 konumun yalnızca **15’inin** hedef etiketlerini inceledim. İlk yorumları (yerel kayıt) yeni etiketlere bakmadan kaydettim (yerel kayıt). Önceki P280 sonucu biliniyordu. Bu, bağımsız insan doğrulaması veya derlem genelinde hata oranı sağlamıyor.

Karşılaştırmadaki (yerel kayıt) E01–E05 için ilk yorum ile hedef farklı. Bu fark tek belgeyle sınırlı görünmüyor. Etiketleme geleneği, kaynak hatası ve bağlam yorumu arasında kesin karar için bu örnekler yetersiz. Eğitim etiketi değişikliği önermedim. P279’daki 10 zaman konumu, B06 ve R023 açık kaldı. P21, A1, A2/A3 ve üretim seçimi korundu. Deney veya eğitim başlatılmadı. Kapalı TEST açılmadı.
