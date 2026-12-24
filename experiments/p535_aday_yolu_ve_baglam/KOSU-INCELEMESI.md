# P535 · Koşu incelemesi

**6.856 eşleşmenin tümü korundu. 28 kazanımla dört ana dalda 6.884 kaynak eşleşmesine ulaşıldı.** Değişen 28 seçimin tümü 134 odak konumunda. Başka bir yanlışa geçiş, puan dışı değişim veya odak dışı kayıp yok. 295.907 uygun TRAIN konumu üzerinden kayıtlar doğrulandı.

[Koşu raporu](SONUC.md) · 28 kazanım (yerel kayıt) · 15 yol (yerel kayıt) · 44 açık (yerel kayıt)

## Rapor onarımı

Kullanıcının ilk koşusunda (yerel kayıt) 69 sınama ve 27.512 cümlenin taraması tamamlandı. Ölçümde çelişki denetimi, yedi koşulun durum sözlüğünde bulunmayan `ek32` alanını okudu. Onarımda `ek34` temel alındı. Yedi koşulun çelişki adresleri ve P534’le ortak üç koşulun kayıtlı yolları karşılaştırıldı. 100 çelişkinin tümü doğrulandı.

İlk kayıt (yerel kayıt) ve hata günlüğü saklandı. Yalnız ölçüm dosyası düzeltildi. Yeni rapor dizinindeki izlerin ve girdi kaydının özetleri ilk koşuyla aynı. Tarama, yapay sınamalar ve aday kararları tekrarlanmadı. [46 çıktının makbuzu](runs/20261222T210754299597Z/receipt.json) doğrulandı.

## Kazanımlar

| P534 grubu | Konum | P535 ortak eşleşme | Açık |
|---|---:|---:|---:|
| Önceki kazanımlar | 62 | 62 | 0 |
| Yeni kayıplar | 18 | 14 | 4 |
| Önceki hedefler | 38 | 5 | 33 |
| Önerilmiş fakat seçilmemiş “arama” | 1 | 1 | 0 |
| Eski önerilerde bulunmayan yollar | 15 | 8 | 7 |
| Toplam | 134 | 90 | 44 |

Eski seçeneklerin bağlamla yeniden değerlendirilmesi 20, yeni yolların değerlendirilmesi 8 eşleşme getirdi. Ortak seçimde K02.2’de 24, K04.2’de 4 kazanım var. 18 eski kayıptan “göreli”, “maçı”, “taklidi” ve “futbolu” açık kaldı.

Önceki havuzda bulunmayan 15 kaynak yolunun tamamı bu kez önerildi. Altı çok aşamalı türetim ile “eskiden” ve “önce” seçildi. “İlke”, “girişi”, iki “özelliği”, “ehli” ve iki “aslı” için bağlam kaynak yolunu seçmeye yetmedi. Örneğin “kararın aslı” ifadesinde kaynakta işaretlenen sıfat okuması, iyelik okumasıyla yarışıyor. Kaynak etiketleri aynen korundu.

## Sonraki çalışma önerisi

363 konum (yerel kayıt) içinde 227 farklı yazım var. 44 açık odak konumu bu listeye dahildir. 363 konumun tamamında kaynak adayı mevcut ve izinli. 6.884 eşleşme (yerel kayıt) ayrı koruma listesindedir.

| Aşama | Konum | Araştırılacak ayrım |
|---|---:|---|
| Eski öneride var | 37 | Bağlamın aday sıralamasına etkisi |
| Yeni öneri yalnız incelemede | 93 | 90 hâl, iki sıfat ve bir eksiz ad için bağımsız kanıt |
| K02.2 önerileri dışında | 139 | Eksiz sözcük, kök ve çekim seçenekleri |
| K04.2 önerileri dışında | 94 | İyelik, belirtme ve tür seçenekleri |

P536 için öneri, bu dört grubu aynı deneyde ele alarak öneriye giriş ve seçimi ayrı ölçmek. Korumayı tüm 295.907 konumda doğrulamak ve 18 aday eksiğini puan dışında tutmak. Dört ana dalda 748 uyuşmazlık var. Bunların 363’ü bu iki dalda, kalan 385’i diğer iki dalda.

Bu çalışma mevcut TRAIN üzerinde bir regresyon incelemesidir. Eşleşme, kayıtlı kaynak yoluyla uyum anlamındadır. Bağımsız doğruluk ölçülmedi. Üretime aktarım, eğitim ve kalibrasyon yapılmadı.
