# P249 · “Geri vokal yapmak” ifadesinde vokalin isim olarak seçilmesi

A3 yalın vokal/NOUN yolunu **16/16** konumda seçti. A2, **16/16** konumda 68886 yayımladı. İki komşunun çıktısı korunarak üç sözcüğün de MORPH aldığı konum sayısı 16/16.

Kaynakta yalın isim etiketli 14 konumun **14** tanesinde isim kabul edildi. Kaynakla uyuşmayan isim kabulü sayısı **2**. Stefan Olsdal belgesinde VERB, Creeping Death belgesinde ADJ etiketi korunuyor. Bu iki cümledeki isim yorumu ajan değerlendirmesidir.

| P248 seçimi | Konum | P249 isim seçimi | 68886 çıktı | Kaynakla uyumlu kabul |
|---|---:|---:|---:|---:|
| İsim | 10 | 10 | 10 | 9 |
| Sıfat | 6 | 6 | 6 | 5 |

## Kararlar

Eşik 0,876515. Yeni yolda tanık katkısı olmadan bu eşiği geçen 0/16 konum var. İki komşusu korunan konum sayısı 16/16.

| Belge | Eylem | Kaynak | P248 A3 | P249 A3 ID | Tanıksız A2 | Son A2 | Yayımlanan | Kaynak karşılaştırması |
|---|---|---|---|---|---:|---:|---|---|
| Stefan Olsdal | yapar | VERB | ADJ | [68886] | 0,586083 | 0,985284 | MORPH [68886] | **uyuşmuyor** |
| Amy Lee | yapsa | NOUN | NOUN | [68886] | 0,778265 | 0,994011 | MORPH [68886] | uyumlu |
| Enya | yaptı | NOUN | NOUN | [68886] | 0,699278 | 0,990987 | MORPH [68886] | uyumlu |
| Christopher Wolstenholme | yapmaktadır | NOUN | NOUN | [68886] | 0,645804 | 0,988534 | MORPH [68886] | uyumlu |
| Deniz Seki | yapmış | NOUN | NOUN | [68886] | 0,839181 | 0,995964 | MORPH [68886] | uyumlu |
| Mirkelam | yaptı | NOUN | ADJ | [68886] | 0,586083 | 0,985284 | MORPH [68886] | uyumlu |
| Jeordie White | yaptı | NOUN | NOUN | [68886] | 0,678959 | 0,990099 | MORPH [68886] | uyumlu |
| Rain Phoenix | yaptı | NOUN | NOUN | [68886] | 0,642402 | 0,988365 | MORPH [68886] | uyumlu |
| No Doubt | yapmasıyla | NOUN | ADJ | [68886] | 0,586083 | 0,985284 | MORPH [68886] | uyumlu |
| Harvest | yapmıştır | NOUN | NOUN | [68886] | 0,611932 | 0,986766 | MORPH [68886] | uyumlu |
| Creeping Death | yapmaya | ADJ | NOUN | [68886] | 0,717547 | 0,991744 | MORPH [68886] | **uyuşmuyor** |
| B2K | yaparken | NOUN | NOUN | [68886] | 0,701363 | 0,991076 | MORPH [68886] | uyumlu |
| Orhan Atasoy | yaptı | NOUN | ADJ | [68886] | 0,586083 | 0,985284 | MORPH [68886] | uyumlu |
| Fettah Can | yapması | NOUN | NOUN | [68886] | 0,760475 | 0,993383 | MORPH [68886] | uyumlu |
| Meghan Trainor | yaptı | NOUN | ADJ | [68886] | 0,586083 | 0,985284 | MORPH [68886] | uyumlu |
| Oyuna Devam | yapan | NOUN | ADJ | [68886] | 0,586083 | 0,985284 | MORPH [68886] | uyumlu |

## P248 ile karşılaştırma

Kararı ve cümle ID’leri korunan kontrol sayısı **43/43**. Kontrollerde 0 tetikleme var. Hedef vokal konumları dışında değişen fiziksel karar sayısı **0**.

| Kontrol | Aynı kaldı | Tetiklendi |
|---|---:|---:|
| Zarflar | 14/14 | 0 |
| Sıralı yapı | 1/1 | 0 |
| Farklı nesne | 1/1 | 0 |
| P246 kazanımları | 3/3 | 0 |
| Gerisin geri | 1/1 | 0 |
| Diğer isim bağları | 6/6 | 0 |
| Vokalden sonra başka sözcük | 12/12 | 0 |
| Geri kalanın | 1/1 | 0 |
| Ayrık yapılar | 2/2 | 0 |
| Kaynakta VERB veya X olan iki ek kontrol | 2/2 | 0 |

## Kapsam

Hedefler incelenmiş TRAIN örnekleridir. Kontrollerden “geri kalanın” eski eşik belgesindendir. Bağımsız doğruluk ölçülmedi. P21 seçimi değişmedi.

P246 arşivindeki 20 uygun müzik kaydından belge başına bir olumlu isim tanığı seçildi. 14 belgenin 1 tanesinde eğitim için adayın koşullu olarak yeniden sıralanması gerekti. Tek katsayı 3,856214. Bu örnekler isim kullanımını destekler. İçlerinde doğrudan geri vokal yap… üçlüsü yoktur.

CALIB’de 2440 cümlede zorunlu yüzey koşulu görülmedi. P247’nin tanık katkısı öncesindeki temel puan modeli ve eşiği kullanıldı. A2 puanları bu kalıp için bağımsız doğrulanmış olasılıklar değildir. Ayrıntılar koşu dizinindeki `decisions.json` ve `witnesses.json` dosyalarındadır.
