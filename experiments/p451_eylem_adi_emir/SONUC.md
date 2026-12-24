# P451 · Eylem adı, olumsuz emir ve olumsuz eylem adı

Son koşulda görev ve tam yol desteği birlikte 33/33 konumda beklentiyle uyuştu. Dört dalın kendi ölçümünde 32/32 eşleşme var. Ayrı tasarımlar 16/16.

P405, P415 ve P342’de görülmüş TRAIN verisi kullanıldı. Altı “tanımlama” için beklenti ajan önerisidir. Bir destek fiili nesnesi 33 içinde ayrı tutulur. Bu sonuçlar bağımsız doğruluk ölçümü sağlamaz.

## Karşılaştırma

| Kanıt | Görev | Adres | Dayanak yolu | Tam uyum | Farklı karar | Erteleme | İz yok | Tasarım |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sonda emir varsayımı | 26 | 26 | 26 | 26/33 | 2 | 5 | 0 | 9/16 |
| Yerel öbek | 31 | 31 | 31 | 31/33 | 0 | 2 | 0 | 15/16 |
| Paralel işlem dahil | 32 | 32 | 32 | 32/33 | 0 | 1 | 0 | 16/16 |
| Açıklama dahil | 33 | 33 | 33 | 33/33 | 0 | 0 | 0 | 16/16 |

Tam uyum için beklenen görev, hedef anahtarı ve dayanağın adresi ile anahtarı birlikte aranır. T03’te yan cümle olumsuzluğu, T33’te tamlayan da bu ölçüte girer.

| Beklenen görev | Sonda emir | Yerel | Paralel | Açıklama dahil | Son koşulda uyuşmayan |
|---|---:|---:|---:|---:|---|
| K08.1 | 0/2 | 0/2 | 1/2 | 2/2 | — |
| K08.2 | 0/3 | 3/3 | 3/3 | 3/3 | — |
| K08.3 | 26/26 | 26/26 | 26/26 | 26/26 | — |
| K08.4 | 0/1 | 1/1 | 1/1 | 1/1 | — |
| nesne | 0/1 | 1/1 | 1/1 | 1/1 | — |

## Altı ad ve bir olumsuz eylem adı

| Kod | Konum | Beklenti | Karar | Beklenen dayanak | Bulunan | Ek dayanak | Uyum | Kalan yol |
|---|---|---|---|---|---|---|---|---:|
| T01 | 1.8.94/14 | K08.2 | K08.2 | becerisi | becerisi | — | evet | 2 |
| T02 | 2.1.541/14 | K08.1 | K08.1 | oluşturma | oluşturma | — | evet | 2 |
| T03 | 2.1.1938/3 | K08.1 | K08.1 | tanımlanır | tanımlanır | evet | evet | 2 |
| T04 | 2.1.5172/7 | K08.2 | K08.2 | bilgileriniz | bilgileriniz | — | evet | 2 |
| T05 | 2.1.5202/0 | K08.2 | K08.2 | bilgilerini | bilgilerini | — | evet | 3 |
| T06 | 3.84.84/6 | nesne | nesne | yapıyor | yapıyor | — | evet | 4 |
| T33 | 1.15.609/10 | K08.4 | K08.4 | için | için | evet | evet | 1 |

T06’da “bir tanımlama yapıyor” nesne olarak sınanır. Bu karar tek başına P416 dalı açmaz. T33’teki “görmemesi” ile P450 M10’un cümle sınırları ve adaylarının eşliği · evet.

## Adaylar ve riskler

İz bulunan hedef 33/33. Kaynak anahtarı 33/33, beklenen anahtar 33/33 konumda erişilebilirdi. Son koşulda tek yol ve tam uyum 20/33 konumda görüldü.

- Varsayımsal süzmede dışarıda kalan eski kaynak yolları · T01, T02, T03, T04, T05.
- Erişilebilir arşiv tercihlerinden kaybolanlar · —.
- Altı “tanımlama” için tanım + la + ma alternatifi 6/6 konumda mevcuttu. Kaybolanlar · —.
- Çoğul hitaplı 26 olumsuz emirde tam uyum 26/26. Tekil emirler için ayrı tasarımlara bakılmalı.
- Ana cümlelerde hedef adresler dışındaki ek iz sayısı 20. Bu izler paydada yok.

## Ayrı tasarımlar

| Kod | Yapı | Beklenti | Karar | Uyum |
|---|---|---|---|---|
| D01 | Açık uyarı | K08.3 | K08.3 | evet |
| D02 | Tek başına belirsiz | ertele | ertele | evet |
| D03 | Ad tamlaması | K08.2 | K08.2 | evet |
| D04 | Çoğul emir | K08.3 | K08.3 | evet |
| D05 | Olumsuz fiilimsi | K08.4 | K08.4 | evet |
| D06 | Olumlu fiilimsi | ertele | ertele | evet |
| D07 | Destek fiili | nesne | nesne | evet |
| D08 | Bağlam yok | ertele | ertele | evet |
| D09 | Olumsuz yan cümle ve emir | K08.3 | K08.3 | evet |
| D10 | Satır sınırı | ertele | ertele | evet |
| D11 | Virgül | ertele | ertele | evet |
| D12 | Olumlu emir | dal dışı | dal dışı | evet |
| D13 | Paralel başlık | K08.1 | K08.1 | evet |
| D14 | İlgisiz devam | ertele | ertele | evet |
| D15 | Tekil emir | K08.3 | K08.3 | evet |
| D16 | Noktalı virgül | ertele | ertele | evet |

P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

132 karşılaştırma (yerel kayıt) · İzler (yerel kayıt) · Kararlar (yerel kayıt) · Kontroller (yerel kayıt) · [Sonuç verisi](runs/20261218T205334757193Z/result.json) · [Makbuz](runs/20261218T205334757193Z/receipt.json)
