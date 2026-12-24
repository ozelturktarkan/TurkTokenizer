# P449 · İkilemenin sağındaki yargı

İki ertelemenin 2 tanesinde ikili bağ kuruldu. Hedef adres ve kaynak yolu da arandığında 2/2 erteleme ve 5/5 yargı uyuşmazlığı öneriyle eşleşti. Önceki zaman bağlantılarından TRAIN 31/31, CALIB 3/3 korundu.

Daha önce incelenmiş P288 paneli ve P448 adayları kullanıldı. Hedef adresler ajan önerisidir. Kaynak anahtarının yargıyı desteklemesi gerçek sözdizimsel bağı tek başına doğrulamaz.

## İki erteleme ve beş uyuşmazlık

| Kod | Öbek | P448 | Önerilen | P449 | Kanıt | Kaynak yolu | Çift ve hedef |
|---|---|---|---|---|---|---|---|
| S16 | çıkar çıkmaz | — | istiyorlardı | istiyorlardı | sıralama | evet | evet |
| S21 | iner inmez | — | Hamamı'nda | Hamamı'nda | bulunma | evet | evet |
| S01 | biter bitmez | beklenmedik | duydu | duydu | çekim | evet | evet |
| S03 | duyar duymaz | uyandıracak | okşayacaktı | okşayacaktı | ortak zaman | evet | evet |
| S10 | sezer sezmez | taş | alır | alır | çekim | evet | evet |
| S15 | girer girmez | zamanlar | koşuyor | koşuyor | çekim | evet | evet |
| S20 | duyar duymaz | hoşlanacağım | anlamıştım | anlamıştım | çekim | evet | evet |

S03’te ortak zaman önerisi ilk fiilin çekimli okumasını da olası görür. S16’da hedef, açıklamayı izleyen ana yüklemdir. S21’de bulunma hâlli ad yüklemi önerilir.

## Yargı denetimi · ana TRAIN

| Koşul | Ertelenen çift bağlandı | Adres ve yol | Beş hedef | Kaynakla uyum | Aynı adreste kalan |
|---|---:|---:|---:|---:|---:|
| P448 | 0/2 | 0/2 | 0/5 | 22/27 | 22/22 |
| Öbek ve çekim | 0/2 | 0/2 | 5/5 | 27/27 | 22/22 |
| Açıklayıcı sıralama da var | 1/2 | 1/2 | 5/5 | 27/27 | 22/22 |
| Ad yüklemi de var | 2/2 | 2/2 | 5/5 | 27/27 | 22/22 |

Önceden uyumlu 22 yargıda değişenler veya kaynak desteğini kaybedenler · —.

## TRAIN

| Koşul | Birlikte | Tek çift | Eski bağ korundu | Zaman dışı korundu | Fazla zaman bağı | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| P448 | 31/33 | 29 | 31/31 | 7/7 | 0 | 2 |
| Öbek ve çekim | 31/33 | 29 | 31/31 | 7/7 | 0 | 2 |
| Açıklayıcı sıralama da var | 32/33 | 30 | 31/31 | 7/7 | 0 | 1 |
| Ad yüklemi de var | 33/33 | 31 | 31/31 | 7/7 | 0 | 0 |

Bozulan eski bağlar · —. Yargısı değişen eski bağlar · S01, S03, S10, S15, S20.

Önerilen zaman yolu kaybı solda 0, sağda 0. Varsayımsal süzmede elenen kaynak yolları solda S06, S11, S14, S16, S25, sağda S22.

## CALIB

| Koşul | Birlikte | Tek çift | Eski bağ korundu | Zaman dışı korundu | Fazla zaman bağı | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| P448 | 3/3 | 3 | 3/3 | 1/1 | 0 | 0 |
| Öbek ve çekim | 3/3 | 3 | 3/3 | 1/1 | 0 | 0 |
| Açıklayıcı sıralama da var | 3/3 | 3 | 3/3 | 1/1 | 0 | 0 |
| Ad yüklemi de var | 3/3 | 3 | 3/3 | 1/1 | 0 | 0 |

Bozulan eski bağlar · —. Yargısı değişen eski bağlar · —.

Önerilen zaman yolu kaybı solda 0, sağda 0. Varsayımsal süzmede elenen kaynak yolları solda —, sağda S38.

## Ayrı kontroller

Gelir adı 6/6 korundu. Zaman bağı sayısı 0. Tasarımlarda 14/14 karar beklentiyle uyuştu. Boş hedef erteleme beklentisidir.

| Kod | Tasarım | Hedef | P448 kuralı | P449 | Uyum |
|---|---|---|---|---|---|
| D01 | Ad yüklemi | parkta | — | parkta | evet |
| D02 | Yer tamlayıcısı | ölmüştü | ölmüştü | ölmüştü | evet |
| D03 | Tek başına yer | — | — | — | evet |
| D04 | Eksik öbek | — | — | — | evet |
| D05 | Açıklanan nesne | anlattı | — | anlattı | evet |
| D06 | Tek yan cümle | — | — | — | evet |
| D07 | Bağımsız yargı | — | — | — | evet |
| D08 | Önceki yargı | anlattı | anlattı | anlattı | evet |
| D09 | Cümle sonu | — | — | — | evet |
| D10 | Nesne sıralaması | alır | taş | alır | evet |
| D11 | Emir ve devamı | alın | alın | alın | evet |
| D12 | Sıfat ve ad | çıktı | beklenmedik | çıktı | evet |
| D13 | Sıralı çekim | koşuyor | koşuyor | koşuyor | evet |
| D14 | İyelikli sıfat-fiil | anlamıştım | hoşlanacağım | anlamıştım | evet |

S31 ve S32 aynı metni yineler. 44 çift 43 ayrı metinden gelir. Zamanın sağ yolu soldan türetilen karşılaştırma varsayımıdır. P21 ve kaynak etiketleri değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

176 karşılaştırma (yerel kayıt) · İzler (yerel kayıt) · Çiftler (yerel kayıt) · Kontroller (yerel kayıt) · [Veri](runs/20261218T201429749668Z/result.json) · [Makbuz](runs/20261218T201429749668Z/receipt.json)
