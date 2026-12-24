# P579 · Bağlam ve koruma

Ana kolda 14 kazanımın 14 tanesi alındı, dokuz eski kaybın 9 tanesi önlendi. Koruma denetimi geçti.

İki kol aynı P577 ana kopyasından başlar. Soru kontrolü yalnız seçenek sorusu için ek koşulu kaldırır.

| Kol | Kazanım | Kayıp | Önlenen kayıp | Doğru | Yanlış | BPE | Hedef dışı değişim |
|---|---:|---:|---:|---:|---:|---:|---:|
| P577 ana | — | — | — | 22.056 | 353 | 4.634 | — |
| P578 geniş | 14 | 9 | — | 22.061 | 348 | 4.634 | 0 |
| Ana kol | 14 | 0 | 9 | 22070 | 339 | 4634 | 0 |
| Soru kontrolü | 14 | 2 | 7 | 22068 | 341 | 4634 | 0 |

## Koruma

| Kol | 22.056 doğru | 27 engel | 489 tarihsel | Önceki 35 | 10 tekrar | Kalan 7 | 98 eksik |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ana kol | 22056 | 27 | 489 | 35 | 10 | 7 | 98 |
| Soru kontrolü | 22054 | 27 | 489 | 35 | 10 | 7 | 98 |

489 tarihsel konumun 484'ü doğru kabul, beşi BPE. Gruplar örtüşür.

Ana kol DEV'de 1 kazanım ve 0 kayıp, P225'te 13 kazanım ve 0 kayıp verdi.

Soru kontrolü DEV'de 1 kazanım ve 2 kayıp, P225'te 13 kazanım ve 0 kayıp verdi.

## P578'deki kural grupları

| Önceki grup | Konum | Eski kazanım | Eski kayıp | Ana kazanım | Ana kayıp |
|---|---:|---:|---:|---:|---:|
| Yalnız kazanım | 11 | 11 | 0 | 11 | 0 |
| Karma | 8 | 3 | 5 | 3 | 0 |
| Yalnız kayıp | 4 | 0 | 4 | 0 | 0 |

## Seçenek soruları

Kaynak uyumu P577'ye göre ölçülür. Bağlaç işlevi ile kayıtlı koşul okuması ayrıca incelenebilir. Hiçbir uyuşmazlık ölçümden çıkarılmadı.

| Örnek | Kaynak okuması | Ortak öbek | Ana kol | Soru kontrolü |
|---|---|---|---|---|
| - Erkeklere mi [yoksa] haberlere mi ! | koşul | — | aynı | kayıp |
| Ben mi anlatamıyorum , [yoksa] o mu anlamak istemiyor . | koşul | — | aynı | kayıp |
| evgili olduktan sonra mı ilk kez buluşsacaksın; [yoksa] gerçekten mi ilk kez buluşacaksın? | bağlaç | ilk kez | kazanım | kazanım |

## 23 karar

| Panel | Sözcük | P578 geniş | Ana kol | Soru kontrolü | Dayanak |
|---|---|---|---|---|---|
| DEV | şu | kayıp | aynı | aynı | çekimli fiil yanında bağımsız nesne ve son sınır eksik |
| DEV | bu | kayıp | aynı | aynı | çekimli fiil yanında bağımsız nesne ve son sınır eksik |
| DEV | böyle | kazanım | kazanım | kazanım | niteleyici, sıfat-fiil ve ad başı |
| DEV | yoksa | kayıp | aynı | kayıp | iki soru odağı var, ortak öbek yok |
| DEV | fazla | kayıp | aynı | aynı | sayıdan sonra miktar nitelemesi |
| DEV | yoksa | kayıp | aynı | kayıp | iki soru odağı var, ortak öbek yok |
| DEV | hakkında | kayıp | aynı | aynı | ardışık iki tamlayanın kapsamı belirsiz |
| P225 | doğru | kazanım | kazanım | kazanım | yönelme olmadan iki ad ve eylem |
| P225 | Bütün | kazanım | kazanım | kazanım | belirleyiciler, yönelme ve niteleyici |
| P225 | doktoruna | kayıp | aynı | aynı | komşu emir veya aktarım yüklemi |
| P225 | doktoruna | kazanım | kazanım | kazanım | koşul ardından öbek sonunda tekil emir |
| P225 | bu | kayıp | aynı | aynı | sağdaki koşul veya ad okuması belirsiz |
| P225 | buradan | kazanım | kazanım | kazanım | hâlli tümleç ve ikinci kişi yüklemi arasında yer zamiri |
| P225 | bütün | kazanım | kazanım | kazanım | iyelikli çoğul ad ve yüklem |
| P225 | doğru | kazanım | kazanım | kazanım | zarf ve belirleyici arasında ad nitelemesi |
| P225 | buradan | kazanım | kazanım | kazanım | ikinci kişi yükleminden önce ayrılma hâlli zamir |
| P225 | yoksa | kazanım | kazanım | kazanım | iki soru odağı ve tekrarlanan öbek |
| P225 | butonuna | kayıp | aynı | aynı | komşu emir veya aktarım yüklemi |
| P225 | buradan | kazanım | kazanım | kazanım | hâlli tümleç ve ikinci kişi yüklemi arasında yer zamiri |
| P225 | doğru | kazanım | kazanım | kazanım | üstünlük zarfı, ad başı ve yüklem |
| P225 | soğanı | kazanım | kazanım | kazanım | sıralı nesne, birleşik eylem ve emir |
| P225 | önce | kazanım | kazanım | kazanım | eylem adı ve ayrılma ya da olumsuz zarf-fiil |
| P225 | hesabı | kazanım | kazanım | kazanım | eksiz tamlayan, eylem adı ve yüklem |

2.497 cümlenin 28.450 kaynak konumu değerlendirildi. Karar değişikliği P578 geniş kolunun önerileriyle sınırlıydı. 23 konumun dışı tasarım gereği sabit tutuldu. DEV ve P225 örnekleri kurallar hazırlanırken görüldü. Bağımsız test yapılmadı. Etiketler, kararlı P21 ve yayın değişmedi.
