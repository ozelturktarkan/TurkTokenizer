# P458 · Belirtisiz ad tamlaması

Ortak koşul 15 ana konumda 3 K03.3 önerisi verdi. İki kaynak anahtarı 3 öneride birlikte bulundu. 0 tek çift ve 12 erteleme var. İki ayrı kontrolde dış baş uyumu 2/2.

## Koşullar

| Koşul | Öneri | Baş uyumu | Çift uyumu | Tek çift | Sol farkı | Baş farkı | Erteleme |
|---|---:|---:|---:|---:|---:|---:|---:|
| Koşullu biçim | 15 | 15 | 3 | 0 | 12 | 0 | 0 |
| Öbek sınırı | 15 | 15 | 3 | 0 | 12 | 0 | 0 |
| Ortak | 3 | 3 | 3 | 0 | 0 | 0 | 12 |
| Ayrı tekrar varsayımı | 12 | 12 | 3 | 0 | 9 | 0 | 3 |

Baş uyumu sağdaki sözcüğün kaynak anahtarını arar. Çift uyumunda sol adın tam kaynak yolu da gerekir. Tek çiftte her iki uçta birer yol kalır. Sol ve baş farkları aynı konumda görülebilir. Kaynak etiketleri tek başına bir tamlama ilişkisini doğrulamaz.

## Aileler

| Öbek | Ana | Ortak öneri | Çift uyumu | Tekrar varsayımıyla öneri | Varsayımda sol farkı |
|---|---:|---:|---:|---:|---:|
| geçmiş + veri | 1 | 0 | 0 | 0 | 0 |
| günlük + dosya | 10 | 0 | 0 | 9 | 9 |
| günlük + veri | 1 | 0 | 0 | 0 | 0 |
| performans + veri | 3 | 3 | 3 | 3 | 0 |

Sol ad adaylarında kaynak uyumu 3/15, sıfat rakiplerinde 12/15. Ad ve sıfat seçenekleri 12 konumda birlikte incelendi. Ayrı varsayımın eklediği konumlar 2.1.2597/15, 2.1.2597/26, 2.1.5603/1, 2.1.5619/5, 2.1.5644/12, 2.1.5662/17, 2.1.5663/15, 2.1.5664/20, 2.1.5664/3.

## Ana konumlar

| Adres | Sözcükler | Kapsam | Başka metin ve hâl kayıtları | Ortak yol | Çift uyumu | Gerekçe |
|---|---|---|---:|---:|---|---|
| 2.1.2597/15 | günlük dosyasındaki | -ki öncesindeki baş | 8 | 0 | — | sol tür belirsiz |
| 2.1.2597/26 | günlük dosyalarını | yerel baş | 8 | 0 | — | sol tür belirsiz |
| 2.1.5603/1 | Günlük dosyalarını | yerel baş | 9 | 0 | — | sol tür belirsiz |
| 2.1.5619/5 | günlük dosyalarını | yerel baş | 9 | 0 | — | sol tür belirsiz |
| 2.1.5619/9 | geçmiş verilerini | yerel baş | 0 | 0 | — | sol tür belirsiz |
| 2.1.5620/16 | performans verilerini | yerel baş | 2 | 3 | evet | yalın ad ve tekrar |
| 2.1.5623/5 | performans verilerini | yerel baş | 2 | 3 | evet | yalın ad ve tekrar |
| 2.1.5644/4 | performans verilerini | yerel baş | 2 | 3 | evet | yalın ad ve tekrar |
| 2.1.5644/12 | günlük dosyalarından | yerel baş | 9 | 0 | — | sol tür belirsiz |
| 2.1.5662/17 | günlük dosyalarını | yerel baş | 9 | 0 | — | sol tür belirsiz |
| 2.1.5662/20 | günlük verilerini | yerel baş | 0 | 0 | — | sol tür belirsiz |
| 2.1.5663/3 | günlük dosyasında | yerel baş | 8 | 0 | — | sol tür belirsiz |
| 2.1.5663/15 | günlük dosyasının | iç ve dış baş | 8 | 0 | — | sol tür belirsiz |
| 2.1.5664/3 | günlük dosyasında | yerel baş | 8 | 0 | — | sol tür belirsiz |
| 2.1.5664/20 | günlük dosyalarından | yerel baş | 8 | 0 | — | sol tür belirsiz |

## İki ayrı kontrol

- 2.1.379/5 · “günlük verileri” için üst baş adayı. Dış baş önerisi kaynağına, beklenen adresteki kaynak uyumu evet. İç baş için ortak koşulda 0 yol kaldı.
- 2.1.5662/6 · “performans verilerinin” için iç ve dış baş. Dış baş önerisi temsilini, beklenen adresteki kaynak uyumu evet. İç baş için ortak koşulda 3 yol kaldı.

Kontrollerde taslak öbek kapsamı 2/2 kez eşleşti. İki konum ana ölçüme ve tekrar tanıklarına katılmadı. P457’den devralınan “tarihin verilerini” ilgi kontrolünde K03.3 önerisi hayır.

## Koruma

- P457’nin altı konumunda öbek sınırından sonra eski üç yolun birlikte kaldığı konum sayısı 6. Bu dal ad veya sahip sayısı seçmez.
- 15/15 kaynak yolu ve 1220 sözcüğün adayları korundu. Önceki 51 ayrı adreste K03.3 önerileri yok.
- 22 ek öneri puanlanmadı. 46 yapay birim sınaması geçti. Önceki koşuların kayıtları okundu.

Tek TRAIN belgesinin geliştirme verisi. P21 ve etiketler sabit. Bağımsız değerlendirme, eğitim, kalibrasyon ve kapalı TEST yok.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Aşamalar (yerel kayıt) · Kontroller (yerel kayıt) · [Veri](runs/20261220T111240358710Z/result.json) · [Makbuz](runs/20261220T111240358710Z/receipt.json)
