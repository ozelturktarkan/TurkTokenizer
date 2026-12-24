# P522 · 89 uyuşmazlığın ve 947 eşleşmenin incelemesi

**Sonraki karşılaştırma için yapı koşulunu öneriyorum.** Kaynakla eşleşen tek öneri sayısı 1.036 konumda 947’den 991’e çıktı. Önceki 947 eşleşmenin tamamı korundu. Bağlamın eklenmesi 24 uyuşmazlığı daha düzeltti, ancak 63 eşleşmeyi kaybettirdi. Böylece yapı koşuluna göre 39 daha az doğru öneri kaldı.

[Koşu raporu](SONUC.md) · 44 düzeltme (yerel kayıt) · Kalan 45 (yerel kayıt) · Bağlamla kaybedilen 63 (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json)

## Yapı neyi çözdü?

| Dal | Başlangıçta uyuşmayan | Yapıyla düzelen | Yapıda açık | Bağlamın ek düzeltmesi | Bağlamın kaybı |
|---|---:|---:|---:|---:|---:|
| K02.2 · Tür adı | 14 | 0 | 14 | 12 | 21 |
| K16.2 · Gelecek sıfat-fiili | 0 | 0 | 0 | 0 | 0 |
| K15.3 · Niteleyen -CA | 62 | 44 | 18 | 5 | 31 |
| K04.2 · Yalın iyelikli baş | 13 | 0 | 13 | 7 | 11 |
| **Toplam** | **89** | **44** | **45** | **24** | **63** |

K15.3’teki 44 düzeltmenin 19’u zamir ve eşitlik hâli, 13’ü sıfat tabanından tarz zarfı, altısı yoksunluk ve niteleme zinciri, altısı özel ad ayrımıyla geldi. Örneğin “Bu evlilik bence gayet doğru” cümlesinde “bence” için kaynakla uyumlu yol *ben + eşitlik hâli* oldu.

P520 E’ye göre bu 44 konumun 38’i çoklu, altısı yanlış tek öneriydi. P521 dar koşulunun kaybettiği **22 eski doğru** da kalan 45’in içinde. Bu yüzden 947 eşleşmenin korunması, eski bütün kayıpların giderildiği anlamına gelmez.

## Bağlam nerede zarar verdi?

| Yapıdan sonra devreye giren kanıt | Ek doğru | Kayıp | Başka yanlışa geçiş |
|---|---:|---:|---:|
| Derece veya ad önünde eksiz zarf | 8 | 0 | 0 |
| Derece veya ad önünde eksiz sıfat | 4 | 21 | 0 |
| Hâl ekli ad ve yakın eylem | 5 | 31 | 0 |
| Eylem adı veya başlık sınırında iyelik | 6 | 7 | 1 |
| Sonraki adın bağımsız hâli ve eylem | 0 | 4 | 0 |
| İlgeç rakibi ve emir önünde nesne | 1 | 0 | 0 |

Sekiz zarf kazanımının tamamı “erken” yazımında. Bu grupta başka köklere aktarımı henüz bilmiyoruz. “Sadece” 23, “kadın” 17, “böylece” yedi kayıp verdi. “Seri iletişim bağlantı noktası” örneğinde sıfat önerisi *ser + üçüncü tekil iyelik* yoluna geçti. Kaynak “seri” için eksiz ad gösteriyor. Bu değişim yanlış kaldı.

## Tam kapsam ve kontroller

P521 dar kararları 27.512 cümledeki 295.907 uygun TRAIN konumunda tekrarlandı. Karar farkı sıfır. Yapı ve bağlam karşılaştırmalarında dört dalın diğer 10.577 konumu ve dışarıdaki 284.294 konum sabit kaldı. Kaynakla karşılaştırılabilen tek öneriler şu şekilde dağıldı.

| Kapsam | P521 dar | Yapı | Yapı ve bağlam |
|---|---:|---:|---:|
| 11.613 ana konumda doğru / yanlış tek | 5.963 / 1.669 | 6.007 / 1.625 | 5.968 / 1.664 |
| Tüm alanda doğru / yanlış tek | 6.802 / 2.015 | 6.846 / 1.971 | 6.807 / 2.010 |

- Dokuz seçici riskinden sekizi ve dokuz çoklu destek kaybından altısı düzeldi. Ortak konum bir kez sayılınca 17 adresin 13’ü düzeldi. “Hafifçe”, “Yavaşça”, “Etraflıca” ve “tarihi” kaldı.
- 1.834 kişi kontrolünde kayıp yok. 41 zarf kontrolündeki önceki 10 kayıp ve 257 eski seçici eşleşmesindeki iki risk değişmedi. 100 çelişki açık kaldı. Bunların 11’i ana grupta.
- Yapı koşulunda önceki doğru seçime ters düşen öneri sayısı 193’ten 185’e indi. Yeni risk oluşmadı. Yapı ve bağlam koşulunda iki yeni risk oluştu, dokuz risk giderildi. Toplam 186 oldu.
- Sabit ana konumlardaki 1.580 yanlış tek öneri ayrı kaldı. Kaynak incelemesindeki 26 konum (yerel kayıt) otomatik etiket düzeltmesi için kullanılmadı.

**P523 önerisi** — Yapı koşulunu temel alarak kalan 45 konumu tek pakette inceleyelim. 991 eşleşmenin içindeki 63 hassas örneği ayrıca izleyelim. Önceliği kaybedilmiş 22 eski doğruya verelim. 295.907 konumda yeni kayıpları ve kazanımları ayrı sayalım. Adresler ve kaynak yanıtları yalnız ölçümde kullanılmalı.

## Raporun onarımı

İlk günlüğe (yerel kayıt) göre 44 yapay sınama ve tarama tamamlandı. Sekiz tablo yazıldıktan sonra `olcum.py` içindeki `save` adı tanımlı olmadığı için `kontroller.json` kaydedilemedi. Eksik içe aktarma düzeltildi. İlk hazırlık ve hata kayıtları (yerel kayıt) korundu.

Onarım kaydı (yerel kayıt) ayrı bir rapor sürümünü gösterir. Karar izleri, girdiler ve sekiz tablo ilk koşuyla bayt düzeyinde aynı. Kontrol sayıları kayıtlı izlerden doğrulandı. [Koşu makbuzundaki](runs/20261222T133039031444Z/receipt.json) 13 çıktı denetlendi. Tarama ve yapay sınamalar tekrarlanmadı. İlk raporlama süresi bilinmiyor.

Bu bir iç TRAIN geliştirme incelemesidir. P21, üretim, etiketler ve seçici kararları değişmedi. Eğitim veya kalibrasyon yapılmadı. Kapalı TEST açılmadı.
