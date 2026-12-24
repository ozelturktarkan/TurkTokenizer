# P285 · Kaynaklar ve adresler

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Makbuz](receipt.json) · [Önceki arşiv](../p284a_foundations/SONUC.md)

Kayıtlı P246–P251 koşularının hazırlık ve çıktı dosyaları kendi makbuzlarıyla karşılaştırıldı. P250 ve P251 panelleri aile, cümle kimliği, metin, hedefler ve başlangıç konumuyla eşleştirildi. P251’in önceki karar alanı P250 kaydıyla kontrol edildi. Model çalıştırılmadı.

| Koşu | Sonuç ve kaynak | Doğrulama |
|---|---|---|
| P246 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p246_vocal_witnesses/runs/20261212T123027928662Z/result.json) | [Makbuz](../p246_vocal_witnesses/runs/20261212T123027928662Z/receipt.json) |
| P247 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p247_vocal_yap/runs/20261212T125920171414Z/result.json) | [Makbuz](../p247_vocal_yap/runs/20261212T125920171414Z/receipt.json) |
| P248 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p248_vocal_candidate/runs/20261214T160902332461Z/result.json) | [Makbuz](../p248_vocal_candidate/runs/20261214T160902332461Z/receipt.json) |
| P249 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p249_vocal_noun/runs/20261214T210344406294Z/result.json) | [Makbuz](../p249_vocal_noun/runs/20261214T210344406294Z/receipt.json) |
| P250 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p250_regression/runs/20261215T024930610319Z/result.json) | [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p251_scoped_pairs/runs/20261215T034803953856Z/result.json) | [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |

## Arşiv dosyaları

- 378 çift (yerel kayıt) için dış TRAIN kaynak dosyası ve satır kimliği ile “geri” başlangıcını birlikte kullandık. İkinci adres aynı cümlede sağ sözcüğün başlangıcı. P250 ve P251 için hem seçilen anahtar hem rota ve yayımlanan ID dizisi var.
- 16 üçlü (yerel kayıt) ve 43 kontrol (yerel kayıt) P249 panelini bölüşüyor. 16 üçlü ve 18 kontrol aynı zamanda 378 çift arasında. Altı kontrol farkından Marco Hietala aynı zamanda sağdaki 11 BPE dönüşünden biri.
- 20 kurmaca kullanım (yerel kayıt) P250 ve P251’in özel kuralı açıp açmadığını gösteriyor. Yazılmış kontrolün kimliği korunuyor.
- 26 belge tanığı (yerel kayıt) eğitim için seçilen konumlar. P246–P248 için aynı 12 adres bir kez sayıldı. P249 için başka 14 tanığın adresi “vokal”e ait.
- Erken kayıtlar (yerel kayıt) içinde P15 TRAIN, P21 rakip adaylı eğitim üstverisi ve P21 iç, CALIB, DEV dosyalarından 212 adres var. Tam “geri” ve “vokal” ile başlayan biçimler arandı. “Vokalisti” bu yüzden ayrı kökle görünüyor. P21 iç kayıtları TRAIN ile aynı adresi paylaşıyor. Yedi kontrol bu erken adreslerle birleşti.
- [Desen kayıtları](DESENLER.md) P7’den bir ve P55’ten üç örnek ekledi. P21 DEV’deki “vokalisti” de zaten arşivdeydi. P14–P129 için [önceki derlemenin](../p283a_early_archive/KAYNAKLAR.md) sözcükleri ve seçili P15, P21 kayıtları kullanıldı. Tüm eski metinler için eksiksiz bir tarama iddiası yok.

## İnceleme notları

P244 kaynak bağları (yerel kayıt) · P246 dış belge arşivi (yerel kayıt) · P246 yap bağı (yerel kayıt) · [P251 yönlendirme kodu](../p251_scoped_pairs/model.py)

Yeni dış adresler kaynak kimliğinin sonuna @ ve sıfır tabanlı karakter başlangıcı eklenerek yazıldı. Eski adresler korundu. Ayrıntılı aday listesi yalnız kaynağında bulunan konumlar için kullanıldı. P251’de sağ sözcük özel yönlendirme listesinde bulunmuyorsa P185 kolu geçerli. Bu bilgi P249 modeliyle P251’deki nihai kararın karşılaştırılmasını sağlıyor.

[Sayım](summary.json) ve [altı kartın verisi](desenler.json) raporla birlikte kayıtlı. Kartlar örtüşür. Makbuzdaki kaynak özetleri mevcut dosyaları, çıktı özetleri P285 kopyasını tanımlar.
