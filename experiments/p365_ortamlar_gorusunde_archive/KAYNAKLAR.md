# P365 · Kaynak ve karar izi

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## İki ana hedef, bir bağlı fiilimsi

[Desen kayıtları](DESENLER.md) iki ana adres ve 34 bağlam konumu aktardı. 3.303.17/5 “karşılanmadığı” bu bağlam içinde ilk hedefe “ve” ile bağlanıyor. İki ana hedefin sayısı korunarak bağlı konum ayrı işaretlendi. Bağlar (yerel kayıt) ve kararlar (yerel kayıt) her üç adresi de içeriyor.

| Adres | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaretli dizin | Tercih |
|---|---:|---:|---:|---:|---:|---:|
| 3.303.17/5 | 478697 | 25046 | 189316 | 10 | 854464 | 854460 |
| 3.303.17/7 | 478699 | 25046 | 189317 | 14 | 854489 | 854485 |
| 3.352.2/19 | 519420 | 27003 | 206020 | 38 | 927241 | 927241 |

Satırlar birden, sözcük ve aday dizinleri sıfırdan başlıyor. P8 (yerel kayıt) ile P15 (yerel kayıt) sözcükleri ve aday kümeleri eşleştirildi. Üç konumda P8, P12 ve P15 kaynak etiketleri aynı. P23 incelemesiyle kesişen “bu”, “Bu” ve “yarın” ayrı bağlam kayıtları (yerel kayıt). Bu üç fiilimside P23 önerisi yok.

## Tarama

P15 TRAIN’de 27.512 cümle ve 364.498 konum var. 3.303 ve 3.352 belgelerindeki 52 ve 37 kayıt ile karşılaştırmalar bağlam dosyasında (yerel kayıt). Toplam 254 cümle, 251 ayrı metin, 64 belge ve 4.938 adres var. Bunların 2.116’sı P364 arşivinde de bulunuyordu.

- Ölçütler (yerel kayıt) P15’te Adj ile biten grupta PastPart veya FutPart ve P3sg, Noun grubunda aynı fiilimsi etiketleri ile A3sg, P3sg ve Nom arıyor. “Ve” ile bağlanan altı dizinin yalnızca ilk hedef cümledeki örneğinde PastPart’ı FutPart izliyor.
- Edilgen ve olumsuz PastPart grubunda 19 konum, edilgen ve olumsuz yeterlikli FutPart grubunda 5 konum var. Tarama kaynak etiketini kullanıyor. Bunların hepsi eğitimde işaretli veya aynı işlevde sayılmadı.
- [Karşılaştırmalarda](karsilastirma.json) 92 ortam köklü konum, iki “görüşünde”, 12 “daha doğrusu” ve 53 “bölümü” var. Örtüşen gruplar toplanmadı. “Bankacıların” ve “bankacıların” için kayıtlı ROOT_GAP, kaynakta bankacı köküyle başlayan yolun eksikliği. P21’de banka tabanlı yollar var. Komşuların durumu hedeflere taşınmadı.

## Adaylar ve iç değerlendirme

P11 geçmiş kayıtları (yerel kayıt) ile P21 farklarından 94 yazım (yerel kayıt) okundu. 227 adresin (yerel kayıt) 215’inde eğitim üstverisi, onunda tekil sıklık anahtarı ve ikisinde kök boşluğu var. 345.127 ID’lik sözlükte 642 yolun (yerel kayıt) yüzeyleri doğrulandı.

| Sözcük | Anahtar | ID dizisi sayısı | Kaynak ve tercih için parça ID’leri |
|---|---:|---:|---|
| karşılanmadığı | 25 | 10 | 16238 + 223013 + 223888 + 223380 + 224054 |
| karşılanamayacağı | 25 | 10 | 16238 + 223013 + 224016 + 223888 + 223225 + 224054 |
| tamamlanamayacağı | 15 | 6 | 58929 + 223013 + 224016 + 223888 + 223225 + 224054 |

65 anahtarda (yerel kayıt) her başlangıç için üç iyelikli ve iki belirtmeli son var. Sıfat-fiil önerileri P15 ile P21 aday listelerinde mevcut. Son tür ve fiilimsi olayının hedef türü değişiyor. Fiil tabanı, önceki çatı adımları, iyelik ve fiziksel parçalar korunuyor.

[P259 tanımında](../p259_unseen_forms/preparation.json) NFC, Türkçe küçük harf ve kesme normalleştirmesi kullanılıyor. “Karşılanmadığı” ve “karşılanamayacağı” için iç eğitim ham sözcüğü, bağlam birimi, doğal etiket ve P17 yazım göstergeleri sıfır. Her ikisi de tam sözcükle eşleşiyor. Arama tamamlanmış ve kaynak yolu erişilebilir. P21 iç kararı ve P259 birim kaydı (yerel kayıt) her konumda aynı seçimi belgeliyor. P364’ten “karşılanmayacağı” ve P366 karşılaştırmasından bir “bölümü” kaydı ayrıca bulunuyor. Bu ikisi P365 değerlendirmesine eklenmedi.

Destek sayımı (yerel kayıt) türüyle birlikte kökü, sıralı ek olayları ile son türü ve tam anahtarı ayrı ölçüyor. Sıfat önerilerinin sayımları mevcut etiketler üzerinden alındı. Yeni etiket uygulanmadı. Kararlar ajan taslağıdır. Yeni deney, eğitim veya bağımsız değerlendirme yok.
