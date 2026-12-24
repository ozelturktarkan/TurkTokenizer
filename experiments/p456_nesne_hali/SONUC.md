# P456 · Nesne görevi ve dış hâl

13 öneri ve dört ertelemede kaynak hedef–eylem çifti 12/17, tek çift 9/17, taslak yapı uyumu 17/17. 0 erteleme kaldı. Önceki dört ertelemenin 4 tanesinde kaynak çifti bulundu.

## Aşamalar

| Koşul | Eylem adresi | Tam eylem | Hedef | Çift | Tek çift | Dış yapı | Taslak bağ | Erteleme |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P455 · 17 | 17 | 13 | 7 | 5 | 4 | 12 | 8 | 4 |
| Yalnız eylem güncel · 17 | 17 | 17 | 7 | 7 | 4 | 12 | 12 | 4 |
| Ortak · 17 | 17 | 17 | 12 | 12 | 9 | 17 | 17 | 0 |
| Önceki öneriler · 13 | 13 | 13 | 8 | 8 | 5 | 13 | 13 | 0 |
| Önceki ertelemeler · 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 0 |
| Tekrarsız · 16 | 16 | 16 | 11 | 11 | 9 | 16 | 16 | 0 |

Çift, kaynak hedef yoluyla beklenen adresteki tam eylem anahtarını birlikte arar. Tek çiftte iki tarafta da birer yol kalır. Dış yapı ajan taslağıyla karşılaştırılır. Taslak bağ ayrıca tam eylemi ve varsa eylem adının başını gerektirir. Eylem adresi bir nesne varsayımıdır.

## Dallar

| Dal | Taslak konum | Etkin | Kaynak hedef | Taslak bağ | Kapsam dışı etkin |
|---|---:|---:|---:|---:|---:|
| K04.1 | 16 | 16 | 11 | 16 | 0 |
| K04.2 | 1 | 1 | 1 | 1 | 0 |
| K04.3 | 9 | 9 | 8 | 9 | 0 |

K04.3 ve K04.1 aynı konumlarda çalışabilir. K04.2 dış hâlsiz iyelikli başı arar. Bir öbeğin nesne olması tek başına belirtme eki kanıtı sayılmaz.

## 17 konum

| Adres | Yazım | P455 | Taslak | Öneri | Eylem | Hedef / eylem yolu | Çift | Taslak bağ |
|---|---|---|---|---|---|---:|---|---|
| 2.1.2596/13 | kaynağını | öneri | İyelik + belirtme | İyelik + belirtme | açın | 1 / 1 | evet | evet |
| 2.1.2842/3 | özellikleri | öneri | Belirtme | Belirtme | seçerek | 1 / 1 | evet | evet |
| 2.1.2842/8 | olayları | öneri | Belirtme | Belirtme | görüntüleme | 1 / 1 | hayır | evet |
| 2.1.393/6 | geçmişinizi | erteleme | İyelik + belirtme | İyelik + belirtme | gösterir | 1 / 1 | evet | evet |
| 2.1.5514/7 | bilgileri | öneri | Belirtme | Belirtme | kaydederken | 1 / 1 | hayır | evet |
| 2.1.5514/10 | nedenleri | öneri | Belirtme | Belirtme | kullanın | 1 / 1 | hayır | evet |
| 2.1.5522/11 | hizmetini | erteleme | İyelik + belirtme | İyelik + belirtme | kullanarak | 1 / 1 | evet | evet |
| 2.1.5523/19 | deseni | öneri | Yalın iyelik | Yalın iyelik | aramak | 1 / 1 | evet | evet |
| 2.1.5531/8 | bilgisayarı | öneri | Belirtme | Belirtme | kapatamaz | 1 / 2 | evet | evet |
| 2.1.5537/8 | bilgisayarı | öneri | Belirtme | Belirtme | kapatamaz | 1 / 2 | evet | evet |
| 2.1.5605/13 | kaynağını | öneri | İyelik + belirtme | İyelik + belirtme | açın | 1 / 1 | evet | evet |
| 2.1.5619/5 | dosyalarını | öneri | İyelik + belirtme | İyelik + belirtme | açabilir | 3 / 1 | evet | evet |
| 2.1.5620/8 | Görünümü'nü | öneri | İyelik + belirtme | İyelik + belirtme | kullanamaz | 1 / 1 | evet | evet |
| 2.1.5662/9 | temsilini | erteleme | İyelik + belirtme | İyelik + belirtme | görmek | 1 / 1 | evet | evet |
| 2.1.5663/18 | bölümünü | erteleme | İyelik + belirtme | İyelik + belirtme | görüntüleyebilirsiniz | 1 / 1 | evet | evet |
| 2.1.6060/9 | olayları | öneri | Belirtme | Belirtme | görüntüleme | 1 / 1 | hayır | evet |
| 2.1.904/14 | günlüğünü | öneri | İyelik + belirtme | İyelik + belirtme | görüntüleyin | 1 / 1 | hayır | evet |

## Ayrı denetimler

- Kaynak çiftinde kazanılan adresler 2.1.393/6, 2.1.5522/11, 2.1.5523/19, 2.1.5531/8, 2.1.5537/8, 2.1.5662/9, 2.1.5663/18. Kaybedilen adresler yok.
- Sol dayanağın tam anahtarı 10/11. Eylem adının başı 2/2. Önceki incelemelerdeki hedef önerisi 4/4.
- Birden fazla eylem yolu olan 2 konum var. Hedefin tek kalması eylemin kökünü kesinleştirmez.
- P455’ten 10/10 kaynak çifti ve 5/5 eski tek hedef korundu. Yitirilen çiftler yok. Tekliğini yitiren hedefler yok.
- P455’in ayrı iki konumunda 0 nesne önerisi var. Baş uyumu 2/2. İki sol farkta doğrudan uyum 0/2, alternatif uyum 2/2.
- P454’ün 36 eşleşmesi, 27 tek önerisi ve bir ertelemesi kayıt üzerinden denetlendi. 49 kontrol ve iki ek konumda 0 öneri var.
- 17/17 kaynak yolu korundu. 1220 sözcük izinde hedef ve P455 kontrolleri dışında 0 öneri puanlanmadı. 51 yapay sınama geçti.

Aynı TRAIN belgesindeki geliştirme kayıtlarıdır. Bağımsız değerlendirme yapılmadı. P21 ve eğitim etiketleri korundu. Eğitim, kalibrasyon ve kapalı TEST yok.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt) · [Veri](runs/20261218T222331570743Z/result.json) · [Makbuz](runs/20261218T222331570743Z/receipt.json)
