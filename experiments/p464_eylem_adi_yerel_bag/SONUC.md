# P464 · Eylem adı, olumsuz emir ve yerel bağ

Sekiz konumda görev ve baş uyumu 8/8. 0 emir önerisi ve 0 erteleme var. Kaynak adayı bulunan altı konumda hedef ve başın birlikte desteği 6/6. İki “kapatma” örneğinde görev ve baş uyumu 2/2.

## Üç koşul

| Koşul | Öneri | Ad | Emir | Görev ve baş | Fark | Erteleme | Hedef yolu | İki kaynak yolu | Tek yol |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Yerel öbek | 4 | 4 | 0 | 4/8 | 0 | 4 | 3/6 | 3/6 | 0 |
| Eşgüdüm dahil | 7 | 7 | 0 | 7/8 | 0 | 1 | 5/6 | 5/6 | 0 |
| Paralel işlem dahil | 8 | 8 | 0 | 8/8 | 0 | 0 | 6/6 | 6/6 | 0 |

Görev ve baş uyumu, eylem adı önerisi ile beklenen dayanak adresini gerektirir. İki kaynak yolu, her iki sözcüğün ilgili anahtarlarının da desteklenmesi demektir. Tek yol, uyumlu öneride hedef için yalnız bir koşullu anahtar bulunmasıdır.

| Konum | Bağlam | Dal | Dayanak | Ad görevi ve baş | Hedef kaynağı | Baş kaynağı | Aday sayısı |
|---|---|---|---|---|---|---|---:|
| 2.1.2597/29 | için bindirme özelliğinden yararlanmak | K08.2 | iyelikli ad | evet | evet | evet | 2 |
| 2.1.5522/4 | her kapatma veya yeniden başlatmanın nedenini | K08.2 | ortak iyelikli ad | evet | — | evet | 2 |
| 2.1.5523/11 | yeniden başlatma ve kapatmaların nedenini | K08.2 | ortak iyelikli ad | evet | evet | evet | 2 |
| 2.1.5541/15 | yeniden başlatma gerektiğinde | K08.1 | gereklilik ve paralel işlem | evet | evet | evet | 2 |
| 2.1.5544/2 | Bilgisayarı yeniden başlatma ve kapatma desenlerini tanımlamak | K08.2 | ortak iyelikli ad | evet | evet | evet | 2 |
| 2.1.5544/4 | Bilgisayarı yeniden başlatma ve kapatma desenlerini tanımlamak | K08.2 | ortak iyelikli ad | evet | — | evet | 2 |
| 2.1.5605/0 | Karşılaştırma tabanı olarak | K08.2 | iyelikli ad | evet | evet | evet | 5 |
| 2.1.6007/2 | Klasör Yeniden Yönlendirme ilkesinin ayarlarını | K08.2 | iyelikli ad | evet | evet | evet | 3 |

## İki eksik kaynak adayı

2.1.5522/4 ve 2.1.5544/4 için kaynakta eksiz “kapatma” adı var. P21 havuzunda bu anahtar yok. Her birinde “kapa + ettirgenlik + eylem adı” ile “kapat + eylem adı” yolları ayrı tutuldu. Bu iki örnek altı konumluk tam kaynak hesabına ve seçici hata sayısına girmiyor. Eksik aday tablosu (yerel kayıt) olası emir yollarını da gösterir.

## “Yeniden başlatma ve kapatma desenlerini”

P463’te yerel başın konumu “başlatma” idi. İki baş için yalnız emir yolları önerilmişti.

| Koşul | Karar | Baş adresi korundu | Emir kullanıldı | İki işlem adı ve ortak baş |
|---|---|---|---|---|
| Yerel öbek | Erteleme | hayır | hayır | hayır |
| Eşgüdüm dahil | Eylem adı | evet | hayır | evet |
| Paralel işlem dahil | Eylem adı | evet | hayır | evet |

## Koruma ve kapsam

- P463’teki beş yerel bağ 5/5, olumsuz kaynak yolları 6/6 ve ortak başlar 7/7 oranında korundu.
- Üç kaynak yolu desteği 5/7. P317 desteği 2/2. Ayrı eylemler korundu mu? evet. Sayılan ad korundu mu? evet.
- P451’de görev ve tercih edilen yol 33/33. Bunların içindeki olumsuz emirler 26/26. Tasarım uyumu 16/16. Karar kaydı tüm alanlarıyla aynı olanlar 49/49. Farklı kayıtlar yok.
- Ana sekiz konumun dışında 31 puanlanmamış K08 veya nesne önerisi var. 84 cümle ve 1.220 sözcükte fiziksel adaylar aynı. 50 yapay sınama geçti.

Önceden görülen TRAIN örnekleri ve tasarımlar için geliştirme kaydıdır. Bağımsız doğruluk ölçülmedi. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.

İnceleme (yerel kayıt) · Koruma (yerel kayıt) · İzler (yerel kayıt) · P451 izleri (yerel kayıt) · Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt) · [Sonuç verisi](runs/20261220T141457510903Z/result.json) · [Makbuz](runs/20261220T141457510903Z/receipt.json)
