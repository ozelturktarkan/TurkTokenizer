# P457 · Adın ve sahibin sayısı

Altı doğal konumun 6 tanesinde kaynak yolu ortak öneriler arasında. 0 tek kaynak yolu, 6 çoklu öneri, 0 farklı tek yol ve 0 erteleme var. İki ayrı sayı kanıtı birlikte 0/6 konumda bulundu.

## Doğal karşılaştırma

| Koşul | Kaynak var | Tek kaynak | Farklı tek | Çoklu | Boş | Toplam yol |
|---|---:|---:|---:|---:|---:|---:|
| Üç fiziksel yol | 6 | 0 | 0 | 6 | 0 | 18 |
| Yalnız ad kanıtı | 6 | 0 | 0 | 6 | 0 | 18 |
| Yalnız sahip kanıtı | 6 | 0 | 0 | 6 | 0 | 18 |
| Ortak koşul | 6 | 0 | 0 | 6 | 0 | 18 |
| Ayrı tamlama varsayımı | 6 | 3 | 0 | 3 | 0 | 12 |

Ad için 0/6, tamlayan için 0/6 konumda bağımsız bağlam işareti bulundu. Ortak koşulda kaynağı dışarıda bırakan adresler yok. Ayrı tamlama varsayımında 3/6 konumun başka bir metinde farklı hâl tanığı var. Bu varsayım ortak sayımı etkilemez.

| Adres | Biçim | Ad kanıtı | Tamlayan kanıtı | Ortak | Ayrı varsayım | Kaynak var |
|---|---|---|---|---|---|---|
| 2.1.5619/5 | dosyalarını | — | — | K05.1, K05.2, K05.3 | K05.1, K05.2, K05.3 | evet |
| 2.1.5619/9 | verilerini | — | — | K05.1, K05.2, K05.3 | K05.1, K05.2, K05.3 | evet |
| 2.1.5620/16 | verilerini | — | — | K05.1, K05.2, K05.3 | K05.1 | evet |
| 2.1.5623/5 | verilerini | — | — | K05.1, K05.2, K05.3 | K05.1 | evet |
| 2.1.5644/4 | verilerini | — | — | K05.1, K05.2, K05.3 | K05.1 | evet |
| 2.1.5662/20 | verilerini | — | — | K05.1, K05.2, K05.3 | K05.1, K05.2, K05.3 | evet |

## Dallar ve yapay karşılaştırma

| Dal | Ad / iyelik | Kaynak | Ortak kümede | İki doğrudan kanıt | Yapay eşleşme |
|---|---|---:|---:|---:|---:|
| K05.1 | çoğul / tekil | 6 | 6 | 0 | 6/6 |
| K05.2 | çoğul / çoğul | 0 | 6 | 0 | 6/6 |
| K05.3 | tekil / çoğul | 0 | 6 | 0 | 6/6 |

Bir dalın adaylar arasında kalması o dal için iki sayı işaretinin bulunduğu anlamına gelmez. Her fiziksel aday kümesi üç tasarlanmış sol bağlamla karşılaştırıldı. Bu 18 denetim doğal ölçüme katılmadı.

## Ayrı kontrol · tarihin verilerini

2.1.2466/7 için ilk küme K05.1, K05.2, K05.3. Tamlayan kapalıyken K05.1, K05.2, K05.3, açıkken K05.1. Tamlayan işareti tarihin · tekil. Doğrudan ad işareti —. Kaynakla tekil uyum evet. İlgi okumasının yanında 2 başka sol yol saklandı.

## Koruma

6/6 kaynak anahtarı fiziksel kümede. 1220 sözcükte P456 adayları korundu. 53 ayrı adreste beklenmeyen öneriler yok. Ana grup ve ilgi kontrolü dışında 0 üçlü puanlanmadı. 43 yapay birim sınaması geçti.

P456’daki 12 kaynak çifti, dokuz tek çift ve dört açılmış erteleme kayıttan kontrol edildi. P455 ve P454 kararları yeniden çalıştırılmadı. Üç sol tür farkı ve iki “belirtmedikçe” kaydı açık tutuldu.

Aynı TRAIN belgesinde geliştirme incelemesi. Bağımsız değerlendirme yapılmadı. P21 ve etiketler korundu. Eğitim, kalibrasyon ve kapalı TEST yok.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Aşamalar (yerel kayıt) · Kontroller (yerel kayıt) · [Veri](runs/20261220T105547393363Z/result.json) · [Makbuz](runs/20261220T105547393363Z/receipt.json)
