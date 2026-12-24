# P520 · Yinelemeli hata denetimi

**Ortak tarama ve değişen kararları yeniden hesaplama bu koşuda çalıştı.** Altı geçişte tam ve artımlı sonuçlar her konumda aynıydı. Otomatik düzeltme için incelediğimiz B–F koşullarının tamamında gerileme var. Şimdilik önerim, değişen kararların ve kayıpların raporlanmasını otomatikleştirmek. Eski seçiciye müdahale edilmedi.

[Koşu raporu](SONUC.md) · 100 çelişki (yerel kayıt) · Dört dalın dökümü (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json)

## Birlikte çalışan bölümler

27.512 TRAIN cümlesinde 364.498 konumdan 295.907’si ortak karar kapsamındaydı. 62 daldan 18’i kısmi bağlam kanıtıyla öneri verdi. Bunların 17’sinde en az bir konumda kaynak yolu vardı. K13.6’nın önerilerinde kaynak yolu yoktu. Kalan 44 dalın ortak taramaya uyarlanma ihtiyacı sürüyor. P514–P519’un altı aşaması birbirine bağlı. P518’in yalnız yerel koşulu kullanıldı.

- 13.108 konumda dal oyu var. Kişi zincirinin 19.252 kaydından 19.251’i ortak kapsamda. Dışarıdaki “olduğunu” kaydında kişi önerisi yok.
- 423 konum her iki incelemeye girdi. Bunların 20’sinde kişi kısıtı ve dal oyu birlikte etkinleşti. P518 veya P519’un tam yol önerisiyle 18 dalın tam önerisinin aynı adreste buluştuğu örnek sayısı **sıfır**. İki tam öneri arasında seçim yapma davranışını bu veride doğrulayamadık.
- A yerel karşılaştırmadır. 42 tek önerinin 41'i doğru, kalan 295.865 konumda önerisi yok. %97,62 yalnız bu dar grupta ölçüldü. B–F koşullarını ek hata aramak için kullanabiliriz. Hiçbiri toplu düzeltme için yeterli kanıt vermedi.

## Süre

Altı geçiş (yerel kayıt) A’dan başlayıp A’ya geri dönüyor. Her geçişte üç ölçümün ortancası kullanıldı.

| Ölçüm | Tam | Artımlı |
|---|---:|---:|
| Altı geçişte tekrar değerlendirilen konum toplamı | 1.775.442 | 52.628 |
| Altı karar hesabı | 0,3345 sn | 0,0679 sn |
| Bir kez indeks kurma | — | 0,0279 sn |
| İndeks dahil karar hesabı | 0,3345 sn | 0,0958 sn |
| Ortak tarama ve ilk A kararı eklenince | 42,8465 sn | 42,6079 sn |

Karar hesabı 3,49 kat hızlandı. Hazırlık ve ilk kararla birlikte 0,239 saniye, yaklaşık %0,56 tasarruf var. 42,46 saniyenin ortak kanıt üretimine gitmesi, hız için önce bu bölümü incelemeyi anlamlı kılıyor. İki yöntemi üçer kez ölçen tarama 44,62 saniye, kaynak karşılaştırması ve tablo hazırlığı 14,82 saniye sürdü. Koşu klasörünün zaman damgasından tamamlandı kaydına kadar geçen toplam süre yaklaşık 69,8 saniye. Sonuç yalnız sabit kanıtlarda karar değişikliklerini kapsar. Tek koşudan üretim gecikmesi ya da yeni kuralların çalıştırılma süresi çıkarılamaz.

## Doğrular nerede kayboldu?

Tam yol sonuçları (yerel kayıt) ve koruma tablosu (yerel kayıt) farklı soruları yanıtlıyor. Önceki 1.834 doğru kişinin, 41 doğru zarfın ve paneldeki 257 eski doğru seçimin tümü karşılaştırılabildi. Gruplar örtüşebilir.

| Koşul | Doğru tek | Yanlış tek | Kişiyle çelişen tek yol | Kaybedilen doğru zarf | Panelde eski doğruya ters | Tüm karşılaştırılabilir eski seçimlerde olası düzeltme / bozulma |
|---|---:|---:|---:|---:|---:|---:|
| A · yerel | 41 | 1 | 0 | 0 | 0 | 0 / 0 |
| B · öbek ve yüklem | 58 | 31 | 19 | 0 | 4 | 0 / 4 |
| C · B ve kişi kısıtı | 37 | 12 | 0 | 10 | 2 | 0 / 2 |
| D · C ve ortak dal oyları | 2.231 | 715 | 0 | 10 | 2 | 3 / 74 |
| E · C ve geniş dal oyları | 5.877 | 2.538 | 0 | 10 | 2 | 14 / 246 |
| F · A, kişi kısıtı ve ortak oylar | 2.225 | 704 | 0 | 10 | 0 | 3 / 72 |

E’nin 8.485 tek önerisinden 8.415’inde kaynak yolu var. 5.877 doğru bu paydada %69,84 uyum verir. Önceki seçiciyle doğrudan karşılaştırılabilen 870 tek öneri içinde 14 olası düzeltmeye karşılık 246 eski doğru risk altında. Hiçbir öneri uygulanmadı. Kaynak yolu eksik 8.050 ve kapsam dışındaki 468 konum seçici yanlışı sayılmadı.

Kişi aşamalarında (yerel kayıt) 16.869 eş çiftte P514’ten P517’ye doğru kişi sayısı 1.784’ten 1.834’e çıktı. İkinci tekilin üçüncü tekile yöneldiği sekiz hata her aşamada kaldı. Kişiyle çelişen yeni öneri sayısının sıfıra inmesi bu sekiz hatayı çözmüyor.

## E koşulundaki 100 çelişki

1. **49 dal çelişkisi.** İki dalın önerilerinden en az birinde kaynak yolu 11 konumda bulunuyor. 37 konumda iki dal da doğru yolu dışarıda bırakmış. Bir konumda kaynak yolu adaylar arasında eksik. Oylardan birini zorunlu seçmek bu son 38 konumu çözemez.
2. **40 kişi ve zarf çelişkisi.** B’den C’ye geçişte 19 yanlış zarf engellendi, 21 doğru zarf da geri çekildi. Bunların 10’u A’daki dokuz “ardından” ve bir “gereğince”, 11’i B’nin ek doğruları. Örneğin “yatırım yapılmasının ardından” için kaynak eksiz zarfı, “sol bacağının üzerinde” için iyelikli adı seçiyor. Her iki yerde de üçüncü tekil iyelik olasılığı var. Kişi kısıtı bu yüzden tek başına güvenilir bir veto sağlamıyor.
3. **11 kök ve dış hâl çelişkisi.** K04.2’nin yedi “altını” ile birer “üstünü”, “tekini”, “bağını” ve “evini” önerisi engellendi. İki yolda da üçüncü tekil iyelik var. “Metnin altını çizmek” örneğinde kaynak `alt + ı + nı` yolunu, dal ise `altın + ı` yolunu destekliyor. Fark, kök sınırı ve belirtme hâlinde. 11 konumun tamamında engellenen yol yanlış. Kişi ile dal oyunun buluştuğu diğer dokuz konumda sekiz doğru yol ve bir aday eksikliği var.

## P521 için öneri

Hataların yoğunlaştığı **dört dalı tek pakette** inceleyelim. Aşağıdaki sayılar E koşulunda yalnız ilgili dalın oy verdiği, birbirini tekrar etmeyen konumlara ait. Birden fazla dalın oy verdiği adresler 18 dal tablosunda (yerel kayıt) birden çok satıra girebildiğinden iki tablonun paydaları farklı.

| Dal | Tek dalın oy verdiği konum | Doğru tek | Yanlış tek | Eski doğruya ters |
|---|---:|---:|---:|---:|
| K02.2 · Tür adı | 7.409 | 3.554 | 865 | 90 |
| K16.2 · Gelecek sıfat-fiili | 1.195 | 478 | 562 | 52 |
| K15.3 · Niteleyen -CA | 1.370 | 35 | 397 | 52 |
| K04.2 · Yalın iyelikli baş | 1.639 | 971 | 368 | 26 |
| **Toplam** | **11.613** | **5.038** | **2.192** | **220** |

Bu dört grupta E’deki 2.538 yanlışın %86,4’ü ve 246 eski doğruya ters önerinin %89,4’ü bulunuyor. 7.267 tek önerinin 37’si kaynakla karşılaştırılamadı. 5.038 doğru, 2.192 yanlış ve bu 37 konumun toplamı 7.267. Diğer konumlarda çoklu öneri veya çelişki var.

İlk soru, dalın desteklediği yolda kök, tür, ekler ve bağlam birlikte doğrulanınca hataların ne kadar azaldığı. 5.038 doğruyu, eski seçicinin doğrularını ve 100 çelişkiyi ayrı izle. Çelişki grubunun 11 konumu dört dal grubunun da içinde. Yanlıştan çekimserliğe geçişle yanlışın doğruya dönmesini ayrı raporla. Mevcut 295.907 konumda tam karşılaştırmayı sürdürmek bu ölçekte ucuz. Bu gruplar sonuç görüldükten sonra seçildi. Genelleme iddiası için ayrı veri gerekir.

[Makbuz](runs/20261222T003228266107Z/receipt.json), 11 çıktı, 3.821 kaynak, 17 paket dosyası ve kaydedilmiş 33 sınamanın sonuçları kontrol edildi. Önceki izlerle eşitlik, altı geçişte sıfır fark ve başlangıca dönüş koşu kayıtlarından doğrulandı. Bu inceleme tekrarlı TRAIN verisine dayalı ajan taslağıdır. Deney yeniden çalıştırılmadı. [P21](../early/P021/README-STABLE.md), fiziksel seçimler ve etiketler korundu. Eğitim kararı (yerel kayıt) geçerli. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
