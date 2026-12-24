# P463 · Yerel bağ ve olumsuz çekim

Beş “yeniden” konumunda 5 yerel bağ beklentiyle uyumlu. 0 fark ve 0 erteleme var. Olumsuz kaynak yolları 0/6 düzeyinden 6/6 düzeyine geldi. Önceki yedi ortak baştan 7 tanesi aynı kaldı.

## Yerel baş ve kaynak yolları

| Koşul | Öneri | Uyum | Fark | Erteleme | Kalıp | Kaynak çifti | Tek baş yolu |
|---|---:|---:|---:|---:|---:|---:|---:|
| İlk çekimli fiil | 5 | 5 | 0 | 0 | 3/3 | 4 | 0 |
| Yerel çekimli fiil | 5 | 5 | 0 | 0 | 3/3 | 4 | 0 |
| Yerel bağ ve sıfat-fiil desteği | 5 | 5 | 0 | 0 | 3/3 | 5 | 0 |

İlk satır yalnız başın adresini karşılaştırır. Diğer iki satır bağlacı, tarafı ve karşı başın adresini de gerektirir. Kaynak çifti, zarf ve yerel başın kaynak anahtarlarının birlikte desteklendiğini gösterir. Tek baş yolu, önerideki baş için tek çözümleme bulunmasıdır.

| Zarf | Bağlam | Yan | Yerel baş | Kaynak türü | Çekimli yollar | Ek sıfat-fiil yolları | Çift |
|---|---|---|---|---|---:|---:|---|
| 2.1.5531/11 | kapatamaz veya yeniden başlatamaz | sağ | 2.1.5531/12 | VERB | 2 | 0 | evet |
| 2.1.5537/11 | kapatamaz veya yeniden başlatamaz | sağ | 2.1.5537/12 | VERB | 2 | 0 | evet |
| 2.1.5532/11 | kapanır veya yeniden başlarsa | sağ | 2.1.5532/12 | VERB | 2 | 0 | evet |
| 2.1.5538/11 | kapanır veya yeniden başlarsa | sağ | 2.1.5538/12 | VERB | 2 | 0 | evet |
| 2.1.5511/10 | yeniden başlamış veya kapanmışsa | sol | 2.1.5511/11 | ADJ | 2 | 2 | evet |

Karşı başın kaynak yolu 5/5 konumda desteklendi. Sıfat-fiil desteğiyle kazanılan kaynak çiftleri 2.1.5511/10. İki “kapatamaz veya yeniden başlatamaz” kaydı aynı cümleyi tekrarlar. Kalıp uyumu için bütün geçişlerin uyuşması gerekir.

## Olumsuzluk

| Konum | Fiil | P462 kaynak yolu | P463 kaynak yolu | Eski yol kaybı |
|---|---|---|---|---|
| 2.1.5531/9 | kapatamaz | hayır | evet | hayır |
| 2.1.5531/12 | başlatamaz | hayır | evet | hayır |
| 2.1.5537/9 | kapatamaz | hayır | evet | hayır |
| 2.1.5537/12 | başlatamaz | hayır | evet | hayır |
| 2.1.5620/3 | oluşturamaz | hayır | evet | hayır |
| 2.1.5620/5 | değiştiremez | hayır | evet | hayır |

İki fiili de desteklenen çift sayısı 3/3. Yanlış ortak baş önerisi 0. Olumsuzluk değişikliğinden etkilenen 14 konum var. Altı hedef dışındaki değişimler 2.1.2597/29, 2.1.5522/4, 2.1.5523/11, 2.1.5541/15, 2.1.5544/2, 2.1.5544/4, 2.1.5605/0, 2.1.6007/2. Önceki ettirgen yol kaybı bulunan konum sayısı 0.

## Koruma ve kapsam

- K18.2 bağlantılarının 7/7 tanesi aynı. Üçlü kaynak desteği 5/7. P317 belirtme ve tekrar desteği 2/2.
- Ayrı eylemler korundu mu? evet. Sayılan ad korundu mu? evet. Önceki koruma ölçüleri sağlandı mı? evet.
- Hedef dışındaki 11 “yeniden” konumunda 1 ek yerel öneri var. Tüm zarf adayları içinde puanlanmamış yerel öneriler 2.1.5544/1. Yeni ortak başlar yok.
- 84 cümle, 1.220 sözcük ve 38 bağlaç incelendi. 54 yapay sınama geçti. Fiziksel adaylar korundu.

Önceden görülen TRAIN kayıtları kullanıldı. Bağımsız ilişki başarımı ölçülmedi. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.

Yerel bağlar (yerel kayıt) · Olumsuzluk (yerel kayıt) · Koruma (yerel kayıt) · İzler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt) · [Veri](runs/20261220T134227856428Z/result.json) · [Makbuz](runs/20261220T134227856428Z/receipt.json)
