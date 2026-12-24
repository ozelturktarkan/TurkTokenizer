# TürkTokenizer · Genel morfoloji kapanış denetimi

İzleyen karşılaştırmalar için öneri **ek41**. Dört dalda 6.982 eşleşme, 650 uyuşmazlık var. Bu tercih yalnız geliştirme kaydıdır. P21 üretim sürümü korunuyor.

P541 raporu (yerel kayıt) · 62 dal (yerel kayıt) · 98 işaret (yerel kayıt) · P521 geçişleri (yerel kayıt) · Denetim kaydı (yerel kayıt)

## Neler birlikte çalıştı?

- P416’da 1.315 kart ve 19 dil ailesi var. 3 yazım önerisi ve 52 eski aday eksiği ayrı kontrol olarak kalıyor.
- P520 kaydında 62 dalın 18 tanesi kısmi kanıtla öneri verdi. 17 dalda kaynak yolunun bulunduğu örnek var. 44 dal ortak taramaya uyarlanmadı. P541’de dört dalın son kararları karşılaştırıldı. Kural değişikliği yalnız K16.2 için önerildi.
- P501’in 98 tanımından 12 tanesi ölçüldü, 8 tanesi görüldü. A3’e doğrudan açık 3 yüzey işareti var. -madan veya -meden görünümü, -maksızın veya -meksizin görünümü, -CA görünümü. Komşuların tüm adaylarını kullanan kurallar için çağrı anında aynı bilgiye erişim henüz gösterilmedi.
- P505 sözlük incelemesi 423 kök ve 431 madde–tür çifti içeriyor. P509’da 318 önerinin 305 tanesine sözlük desteği bulundu. P513’te 807 konumda 69 eski doğru korundu. Sözlükte bulunmak cümledeki seçimi tek başına doğrulamıyor.

## Aynı adreslerde P521 başlangıcından bugüne

P521 E koşulunda 11.613 konumun 7.230’unda tek öneri puanlanıyordu. 5.038 eşleşme ve 2.192 uyuşmazlık vardı. Bugünkü payda 7.632. Aşağıda her satır P521 E ile doğrudan karşılaştırılır.

| Koşul | Eski eşleşmelerden kalan | Kayıp | Yeni eşleşme | Çokludan eşleşme | Çokludan uyuşmazlık | Toplam eşleşme | Uyuşmazlık |
|---|---:|---:|---:|---:|---:|---:|---:|
| ek39 | 5.002 | 36 | 1.979 | 401 | 1 | 6.981 | 651 |
| ek40 | 4.994 | 44 | 1.952 | 401 | 1 | 6.946 | 686 |
| ek41 | 5.002 | 36 | 1.980 | 401 | 1 | 6.982 | 650 |

Tam TRAIN kapsamındaki 295.907 uygun konumun 8.887 tanesinde tek, 4.210 tanesinde çoklu öneri var. 100 çelişki ve 282.710 önerisiz konum var. Önerisiz konumlar gerçek BPE sayısı olarak kullanılamaz.
Seçilen karşılaştırmada 1834 kişi kontrolünde 0, 41 zarf kontrolünde 10 kayıp var. 257 kayıtlı seçici eşleşmesinde 2 risk görülüyor. Eski kayıplar sayımlara dahil. Paneller kesişebilir.

## Görülmemiş sözcükler

P503’teki eski seçicinin kayıtlı sonuçlarıdır. Satırlar kesişir. Bu koşuda yeni model puanlanmadı.

| P503 grubu | Konum | Adayda var | Adayda yok | Tam eşleşme |
|---|---:|---:|---:|---:|
| Bilinen yazım | 25.498 | 24.726 | 772 | 24.326 |
| Yeni yazım | 5.733 | 4.966 | 767 | 4.620 |
| Bilinen kök ve yeni çekim | 2.131 | 2.079 | 52 | 1.968 |
| Yeni kök, sözlükte | 873 | 840 | 33 | 780 |
| Yeni kök, sözlük dışında | 383 | 0 | 383 | 0 |

## Karar sınırları

1. Kapanış, ortak tarama ve tekrarlı TRAIN incelemesini özetliyor. Etiket kuşkuları ve kapsam açıkları korunuyor. Tüm dalların çözüldüğü veya bağımsız başarı elde edildiği söylenemez.
2. Eğitim için kullanıcı kararı bekleniyor. İlk karşılaştırmada P21 adayları sabit kalmalı. A3’ün mevcut girdileriyle üretilebilen özellikler ayrı sınanmalı. Her A3 sürümü için A2 ayrıca kalibre edilmeli. Doğru kabul, yanlış kabul, aday eksiği ve BPE’ye dönüş ayrı ölçülmeli.
3. P200’deki %0,753 göreli kayıp azalması, küçük modelin haber devamı görevine aitti. P201’de farklı bir modelde hibrit kolun kaybı %1,135 daha yüksekti. Bu rapor dil modeli kazancı ölçmüyor. Sonraki model karşılaştırmasında aynı bütçe, aynı hedefler ve örtüşmesi denetlenmiş yeni belgeler kullanılmalı.

Eğitim, yeni TDK sorgusu, kapalı TEST kullanımı, otomatik aktarım ve üretimde BPE değişikliği yapılmadı.
