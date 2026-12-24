# P420 · Koşu incelemesi

17 Aralık 2026 · Ana TRAIN · Koşu sonucu (yerel kayıt) · [32 ilişkinin kanıtları](kosu_incelemesi.json) · [Denetim makbuzu](kosu_inceleme_makbuzu.json)

**P419’daki 22 hedef eşleşmesinin tamamı korundu.** Hedef dışındaki altı uygun varsayım da kaldı. Önceki incelemede yanıltıcı bulunan üç bağlantı ve belirsiz bulunan bir bağlantı askıya alındı. Doğru baş veya morfolojik yol otomatik olarak seçilmedi.

## Hangi bilgi etkili oldu?

| Denetim | Korunan hedef | Hedef dışı uygun | Yanıltıcı kalan | Belirsiz kalan | Askıya alınan |
|---|---:|---:|---:|---:|---:|
| P419 başlangıcı | 22 | 6 | 3 | 1 | 0 |
| T · Sözcük türü | 22 | 6 | 1 | 1 | 2 |
| K · Aynı tamlayanın kişi uyumu | 22 | 6 | 3 | 0 | 1 |
| TK · Birlikte ve zamir etkileşimi | 22 | 6 | 0 | 0 | 4 |

T ve K ayrı ayrı üç farklı ilişkiyi askıya aldı. **Yalnız TK ile ayrılan örnek “benim suç duyurusunda bulunmamı” oldu.** Burada ilk sözcüğün türü değişince iyelikte beklenen kişi de değişiyor.

| Baş adresi | Örnek | Kaydedilmiş gerekçe |
|---|---|---|
| 2.1.2004/11 | dizin hizmeti | “Diz + ilgi” yoluna karşı “dizin” yalın adı ve hemen ardından gelen iyelikli “hizmeti” birlikte belirtisiz tamlama olasılığı veriyor. |
| 2.1.6122/3 | daraltmak için diski | “Daraltmak” mastarı, “için” ilgeci ve “diski”nin belirtme hâli aynı anda mevcut. “İç + ilgi” yoluyla kurulan bağ askıda. |
| 3.148.7/10 | benim suç duyurusunda bulunmamı | Yerel eşleşme “ben”i ad sayıyor. Zamir okuması “suç duyurusu” iç tamlamasının ardından gelen “bulunmamı”nın birinci tekil iyeliğine uyuyor. İki fiil yolu var. “Bul-” ile “bulun-” arasında seçim yapılmadı. |
| 3.352.6/25 | işlerin rayına gireceğini | Aynı çoğul ilgi anahtarı “rayına” ve “gireceğini” için üçüncü tekil iyelikle uyuşuyor. Kişi uyumu tek bir başı belirlemedi. |

İki uzak fiilimsi için de P418’de kaydedilmiş ikişer aday çifti bulunuyor. P420 bunları rakip yorum olarak kaydetti. Uzak bağlantılar kapalı kaldı.

## Kontrol ve kapsam

- 97 cümledeki 196 çiftin 164’ü baştan kapalıydı. Kalan 32 varsayımın 28’i korundu, 4’ü askıya alındı. Aynı disk örneği iki adreste geçtiği için korunan 28 bağlantı 27 farklı metin ve konum çiftine karşılık geliyor.
- Hedeflerde 22 koşullu eşleşme, 35 engelli konum ve yerel çifti olmayan 44 konum var. Tekrarsız 98 hedefte de 22 eşleşme korundu. Önceki açık tamlayanlı 55 hedefteki koşullu kapsam **22/55 (%40)** olarak kaldı. Hedefteki kazanım kayıpsız korumadır.
- P418’deki ilk beş varsayım korundu. Fazladan 12 çift ve bütün yolları fiilimsi işaretli dört kontrol açılmadı. Üç yazım önerisi ve 52 eski aday eksikliği kapsam dışında kaldı.
- Denetimler aynı örneklere bakılarak geliştirildi. Hedef dışı uygunluk değerlendirmeleri önceki ajan notlarıdır. Bağımsız başarı ölçülmedi.

## P421 önerisi · Doğru bağlantıları da sınayalım

“Evin o bölümü” kaydında (1.10.31/2) hem “ev + ilgi” hem de “evin” yalın ad adayı var. Araya “o” girdiği için T’nin bitişiklik koşulu sağlanmıyor. Bu olumlu örneğin korunması, aynı kuralın bitişik bir tamlamayı da koruyacağını göstermiyor.

P421’de P420 kurallarını sabit tutarak **yanlış askıya alma** riskini eşleştirilmiş olumlu ve olumsuz örneklerle ölçmeyi öneriyorum. İlk karşılaştırma “Evin kapısı açıldı” ile “Evin o kapısı açıldı” olabilir. “Benim suç duyurum” ile “benim suç duyurusunda bulunmamı” da iyeliğin hangi başta olduğunu sınar. Bu cümleler deney önerisidir. Henüz çalıştırılmadı. İlgili adayların gerçekten bulunup bulunmadığını ayrıca raporlamak gerekir.

## Doğrulama

[Koşu makbuzu](runs/20261217T192836605452Z/receipt.json), [hazırlık](preparation.json), 69 kaynak, 10 paket dosyası, dört çıktı ve 30 yapay sınamanın kaydı doğrulandı. [Kayıt denetimi](kosu_denetimi.py) aynı çiftleri P418, P419 ve P420 dosyalarında karşılaştırır. Deney yeniden başlatılmadı. P21, modeller ve etiketler korundu. Kapalı TEST kullanılmadı.
