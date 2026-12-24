# P524 · Karar ve kaynak incelemesi

**1.022 koruma konumunun tamamı ve ilk 991 eşleşmenin tamamı korundu.** P523 ek bağlamının kaybettiği “çokça” ile “aynı” geri geldi. Bu iki grup 989 adresi paylaşıyor. 1.036 konumda özgün kaynakla eşleşme 1.028, açık uyuşmazlık sekiz. P523 dar kanıtıyla toplam aynı, ek bağlamdan bir düşük.

[Koşu raporu](SONUC.md) · 14 karar (yerel kayıt) · Sekiz olası etiket uyuşmazlığı (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json)

## Önceki yedi uyuşmazlık ve yedi “tarihi”

| Ölçüm | P523 dar kanıt | P523 ek bağlam | P524 ortak |
|---|---:|---:|---:|
| Önceki yedi uyuşmazlıkta kaynakla eşleşme | 1 | 0 | 3 |
| Yedi “tarihi” kullanımında kaynakla eşleşme | 5 | 7 | 3 |
| Tüm odakta kaynakla eşleşme | 6 | 7 | 6 |
| Tüm odakta önceki ajan taslağıyla eşleşme | 8 | 5 | 14 |
| Korunan / 1.022 | 1.022 | 1.022 | 1.022 |
| İlk 991’den korunan | 990 | 989 | 991 |
| Eski 22 kayıptan kaynakla yeniden eşleşen | 19 | 21 | 17 |
| Toplam kaynak eşleşmesi / 1.036 | 1.028 | 1.029 | 1.028 |

Dar kanıta göre altı karar değişti. “Çokça” ve “Sıkça” kaynakla eşleşti. “Tarihi Miras Listesi” ve “TARİHİ MERKEZİ” örneklerinde iyelikten sıfata geçildiği için iki kaynak eşleşmesi kaybedildi. “Bağım” ve “ehli” yeni bir yola geçti ama kaynakla farklı kalmaya devam etti. Böylece iki kazanım, iki kayıp ve iki farklı yanlış var. “Aynı” dar kanıtta zaten doğruydu.

**Kaynakla taslağın ayrıldığı sekiz konumda** ortak karar sekizinde de önceki taslağa uydu. Bu taslaklar aynı TRAIN örnekleri incelenerek hazırlandı. Bu sonuç bağımsız doğruluk ölçüsü sağlamıyor. Karar algoritmasına taslak ve adres listeleri verilmedi. Kaynak etiketleri değiştirilmedi.

| Bağlam | Özgün kaynak | Ortak kural ve önceki taslak |
|---|---|---|
| tüm aktarım işlemi | aktar + birinci tekil iyelik | eksiz “aktarım” adı |
| hiçbir bağım yoktur | bağ + bildirme + birinci tekil kişi | bağ + birinci tekil iyelik |
| kulübünün resmi sitesinden | resim + belirtme | sıfat |
| işinin ehli olmayan | ehil + belirtme | ehil + üçüncü tekil iyelik |
| tarihi eserlere, tarihi kimliği, Tarihi Miras Listesi, TARİHİ MERKEZİ | tarih + üçüncü tekil iyelik | dört sıfat okuması |

“Bugünün Tarihi”, “o günün tarihi olmasını” ve “aile planlamasının tarihi” üçüncü tekil iyelik olarak korundu. Diğer dört kullanımda sağdaki baş, sıfat okumasını destekliyor. Kaynağa göre farklar açık kalmalı.

## Tam kapsam ve önceki kontroller

- 27.512 cümlede 295.907 uygun konum için P523 kararları doğrulandı. 10.577 sabit ana ve 284.294 dış konum değişmedi. Ana 11.613 konumda 6.044 doğru ve 1.588 yanlış tek öneri var. Tam alanda 6.883 doğru ve 1.934 yanlış tek öneri var. %78,07 uyum, kaynak yolu erişilebilir 8.817 tek öneri üzerinden hesaplandı.
- K15.3’te incelenen 570 konumun hepsi kaynakla eşleşti. Diğer dallarda K02.2 için 387/389, K04.2 için 67/73, K16.2 için 4/4 eşleşme gözlendi.
- 63 hassas örnek ile 44 yapı kazanımı korundu. Yapı kazanımları tasarım gereği sabitti. 17 risk konumunun 16’sı eşleşti. Açık adres “Ankara’nın tarihi eserlere karşı” örneği. 26 eski kaynak inceleme kaydının 24’ü kaynakla uyumlu.
- 1.834 kişi kontrolünde kayıp yok. Önceki 41 zarfta 10 kayıp ve 257 eski seçici eşleşmesinde iki ters öneri sürüyor. 100 çelişki açık, bunların 11’i ana grupta. 908 karşılaştırılabilir seçici konumunda 14 olası düzeltme ve 184 ters öneri var. Üretim kararlarına dokunulmadı.

## P525 için öneri

Sekiz etiketi otomatik olarak düzeltmeden ayrı inceleme grubunda tutalım. Daha önce değişmemiş 1.580 yanlış tek öneriyi (yerel kayıt) dört dalda birlikte ele alalım. P521 geniş koşulunun bu alt kümedeki eski sonuçları aşağıda. Ertelemeler düzeltme sayısına katılmadı.

| Dal | Konum | Geniş koşulda doğru | Erteleme | Yanlış |
|---|---:|---:|---:|---:|
| K16.2 | 558 | 74 | 1 | 483 |
| K02.2 | 529 | 267 | 0 | 262 |
| K04.2 | 303 | 2 | 87 | 214 |
| K15.3 | 190 | 23 | 136 | 31 |
| **Toplam** | **1.580** | **366** | **224** | **990** |

Önce hangi kanıtların bu 366 eşleşmeyi getirdiğine bakalım. Geniş koşulun önceki doğrulara maliyetini de aynı deneyde izleyelim. 6.044 mevcut ana eşleşmenin tamamını koruma hedefiyle 295.907 konumu yeniden denetleyelim. Konum listeleri yalnız ölçüm için kullanılmalı.

## Hata ve onarım

İlk koşunun günlüğünde (yerel kayıt) tarama bitmişti. Ölçüm “boyunca” konumunda durdu. 1.036 kayıt içinde 933 boş seçici değeri P435 JSON verisinde `null`, P523 tablosunda `None` olarak temsil edilmişti. Diğer 103 kayıtta `match` vardı. Karşılaştırma artık P523’ün tablo yazıcısıyla aynı hücre biçimini kullanıyor. Sayımlar özgün JSON değerlerini kullanmaya devam ediyor. Alan denetimleri korundu.

İlk kayıtlar (yerel kayıt) saklandı. Sınamalar ve karar üretimi tekrarlanmadı. İlk koşudaki 52 sınama, karar izleri ve girdiler doğrulandı. Raporun sekiz konumluk tablosundaki “İkisi de farklı” sütunu yalnız bu sekiz örneği sayacak şekilde düzeltildi. Önceki iki koşulun bu sütundaki sayısı ikişer, P524’ünki sıfır. Son rapor düzeltmesinde 16 veri çıktısı birebir korundu. [Makbuz](runs/20261222T161601201860Z/receipt.json), 4.008 kaynak, 16 paket dosyası ve 17 çıktı doğrulandı. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
