# P445 · Niteleyici ile adın ortak bağı

Son koşulda yedi doğal niteleme örneğinin **7/7** tanesinde önerilen baş ve yol birlikte bulundu. Üç karşı örnekte 0 ad bağı önerildi. Altı eski rakipten 6 çift ayrı denetimde kaldı.

Doğal baş beklentileri önceki ajan incelemelerinden geliyor. Kaynakla karşılaştırma ayrıca gösterilir. Kalan tek aday bile otomatik olarak kabul edilmedi.

## On TRAIN cümlesi

| Koşul | K15.3 | K16.2 | Baş ve yol | Yanlış baş | Karşı örneğe bağ | Önerilen yol kaybı |
|---|---:|---:|---:|---:|---:|---:|
| Hemen sağdaki ad | 3 | 3 | 4/7 | 1 | 1/3 | 1 |
| Öbek | 4 | 4 | 7/7 | 0 | 1/3 | 1 |
| Bağlam ve ortak biçim | 3 | 0 | 3/7 | 0 | 0/3 | 0 |
| Bağlam ve aday yolu | 3 | 4 | 7/7 | 0 | 0/3 | 0 |

Son koşulda 0 hedef veya baş için gerekli aday eksikti. 1 karşı örnekte sağ komşu için aday yoktu. Yalnız önerilen yolun kaldığı konum sayısı 4.

Son koşuldaki deneme süzgecinde eski kaynak yollarının 6/10 tanesi korunuyor. Kaynak ve öneri uyuşmazlığı kesin hata sayılmadı.

| Kod | Hedef | Beklenen okuma | Beklenen baş | Önerilen baş | Kalan yol | Kaynak kaldı | Not |
|---|---|---|---|---|---:|---|---|
| N01 | düşmanca (10) | sıfat | hareketi (11) | hareketi (11) | 2 | evet |  |
| N02 | düşmanca (10) | sıfat | tavır (11) | tavır (11) | 3 | evet | tarz olasılığı açık |
| N03 | düşmanca (9) | sıfat | ifadeyle (11) | ifadeyle (11) | 2 | evet |  |
| N04 | alçakça (9) | zarf | — | — | 3 | evet | ad ve eylem yarışıyor |
| N05 | oluşacak (22) | sıfat | ciro (23) | ciro (23) | 1 | hayır |  |
| N06 | oluşacak (15) | sıfat | devalüasyon (18) | devalüasyon (18) | 1 | hayır |  |
| N07 | oluşacak (23) | sıfat | bedeli (29) | bedeli (29) | 1 | hayır |  |
| N08 | oluşacak (1) | sıfat | buhar (2) | buhar (2) | 1 | hayır |  |
| N09 | artacak (7) | çekimli fiil | — | — | 3 | evet | soru |
| N10 | ARTACAK (1) | çekimli fiil | — | — | 3 | evet | başlık sınırı, komşu adayı eksik |

## Altı tasarım

| Koşul | K15.3 | K16.2 | Baş ve yol | Yanlış baş | Karşı örneğe bağ | Önerilen yol kaybı |
|---|---:|---:|---:|---:|---:|---:|
| Hemen sağdaki ad | 0 | 1 | 1/3 | 0 | 0/3 | 0 |
| Öbek | 1 | 2 | 3/3 | 0 | 0/3 | 0 |
| Bağlam ve ortak biçim | 1 | 0 | 1/3 | 0 | 0/3 | 0 |
| Bağlam ve aday yolu | 1 | 2 | 3/3 | 0 | 0/3 | 0 |

Son koşulda 0 hedef veya baş için gerekli aday eksikti. 0 karşı örnekte sağ komşu için aday yoktu. Yalnız önerilen yolun kaldığı konum sayısı 3.

| Kod | Hedef | Beklenen okuma | Beklenen baş | Önerilen baş | Kalan yol | Kaynak kaldı | Not |
|---|---|---|---|---|---:|---|---|
| C01 | alçakça (0) | sıfat | cevap (2) | cevap (2) | 1 | — |  |
| C02 | düşmanca (1) | zarf | — | — | 6 | — |  |
| C03 | artacak (0) | sıfat | fiyatlar (1) | fiyatlar (1) | 1 | — |  |
| C04 | artacak (1) | çekimli fiil | — | — | 3 | — | son |
| C05 | oluşacak (1) | çekimli fiil | — | — | 3 | — |  |
| C06 | oluşacak (0) | sıfat | ciro (2) | ciro (2) | 1 | — |  |

## Yorumlama

Dal sütunları P416 dalının etkinleşme sayısıdır. Baş ve yol sütunu doğru konumda beklenen kanonik anahtarın da kaldığı örnekleri sayar. Baş bulunmaması zarf veya yüklem seçildiğini kanıtlamaz.
Son iki koşul aynı baş aramasını kullanır. Birincisi P417’nin bütün adaylar şartını korur. İkincisinde gelecek sıfat-fiili için aynı anahtarda PART_FUT ve ADJ aranır.
G07, T08 ve T33 ana paydalardan ayrıdır. Altı çift için iki ucun hâlâ kullanılabildiği denetlendi. Bu çiftler çözülmüş sayılmadı.

24 yapısal sınama geçti. Eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST yok.

İzler (yerel kayıt) · Tablo (yerel kayıt) · Karşılaştırmalar (yerel kayıt) · Ayrı kontrol (yerel kayıt) · [Sonuç](runs/20261218T175505612691Z/result.json) · [Makbuz](runs/20261218T175505612691Z/receipt.json)
