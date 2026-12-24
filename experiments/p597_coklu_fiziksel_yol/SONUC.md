# P597 · Birden fazla token yolu olan dokuz DEV konumu

P596 geniş başlangıç alındı. 2.497 cümle ve 28.450 konumda iki gölge kol karşılaştırıldı. Dokuz hedefte 39 adayın 49 yolu var. Konum bazında 48 farklı dizi ve 19 referans yolu doğrulandı.

| Kol | Hedefte çözümleme | Olası dizilerle uyum | Doğru kabul | Yanlış kabul | Doğru token dizisi | Kazanım | Kayıp |
|---|---:|---:|---:|---:|---:|---:|---:|
| P596 geniş | 0/9 | 0/9 | 22.255/22.409 | 154 | 21.680/21.781 | 0 | 0 |
| Dar | 1/9 | 1/9 | 22.256/22.409 | 153 | 21.680/21.781 | 1 | 0 |
| Geniş | 4/9 | 4/9 | 22.259/22.409 | 150 | 21.680/21.781 | 4 | 0 |

Dokuz hedefte tekil token referansı yok. Bir dizinin olası referans yollarından biriyle eşleşmesi yalnız küme uyumu olarak sayıldı. 21.781 dizilik payda değişmedi. P21’in aynı anahtar için seçtiği temsilci dizi, doğru etiket olarak kullanılmadı.

- **Dar** · Korumalar sağlandı. Hedef dışı 0 değişim, 0 farklı yanlış, 0 hizasız değişim ve 0 doğru dizi kaybı.
- **Geniş** · Korumalar sağlandı. Hedef dışı 0 değişim, 0 farklı yanlış, 0 hizasız değişim ve 0 doğru dizi kaybı.

## Dokuz karar

Her hücre sırasıyla kaynak çözümlemesi ve olası token dizileriyle uyumu gösterir. Artı eşleşmeyi, eksi uyuşmazlığı gösterir.

| Sözcük | Konum | Aday / yol | Dar | Geniş | Kanıt veya erteleme gerekçesi |
|---|---|---:|---|---|---|
| Açık | DEV/0.1.10/30:34 | 6 / 8 | − / − | + / + | sıfat-fiilden sonra yalın ad ve büyük harfli iyelikli baş, özel ad yorumu tartışmalı |
| o | DEV/3.137.38/22:23 | 4 / 5 | − / − | + / + | öbek başı, belirtme adayı, yönelme ve üçüncü tekil yüklem |
| o | DEV/3.137.53/257:258 | 4 / 5 | − / − | − / − | bağlı bir yüklem bulunmadı |
| o | DEV/3.137.8/327:328 | 4 / 5 | + / + | + / + | bitişik üçüncü tekil çekimli fiil |
| o | DEV/3.240.22/29:30 | 4 / 5 | − / − | − / − | sağda ad öbeği olası, zamir için bağımsız kanıt yok |
| Bütün | DEV/3.270.37/4:9 | 4 / 5 | − / − | − / − | sağdaki zamirle niceleme olası, özel ad kanıtı yetersiz |
| Kırmızı | DEV/3.359.28/413:420 | 5 / 6 | − / − | − / − | baş harf tek başına özel adı doğrulamıyor |
| Bütün | DEV/3.68.32/18:23 | 4 / 5 | − / − | − / − | baş harf tek başına özel adı doğrulamıyor |
| o | DEV/3.68.65/35:36 | 4 / 5 | − / − | + / + | öbek başında üçüncü tekil iyelikli zaman yan cümlesi |

Özel ad etiketi ile bağlamda beklenen tür ayrışabilir. Büyük harf veya aday sayısı tek başına özel ad kanıtı sayılmadı. Öbek başındaki belirleyici ve zamir yorumları da bağlama göre yarışabilir. Şüpheli etiketler puanda kaldı.

## Kapsam ve karşılaştırma

Hücrelerde çözümleme ve tekil dizi uyumu var. Ölçülemeyen dizi için çizgi kullanıldı.

| Küme | P596 geniş | Dar | Geniş |
|---|---:|---:|---:|
| o | 0/5 · — | 1/5 · — | 3/5 · — |
| Bütün | 0/2 · — | 0/2 · — | 0/2 · — |
| Açık | 0/1 · — | 0/1 · — | 1/1 · — |
| Kırmızı | 0/1 · — | 0/1 · — | 0/1 · — |
| Aynı yazımdaki diğer konumlar | 62/63 · 58/59 | 62/63 · 58/59 | 62/63 · 58/59 |
| Önlenen sekiz kayıp | 8/8 · 8/8 | 8/8 · 8/8 | 8/8 · 8/8 |
| Altı açık konum | 0/6 · 0/6 | 0/6 · 0/6 | 0/6 · 0/6 |
| DEV | 19.619/19.706 · 19.042/19.078 | 19.620/19.706 · 19.042/19.078 | 19.623/19.706 · 19.042/19.078 |
| P225 | 2.636/2.703 · 2.638/2.703 | 2.636/2.703 · 2.638/2.703 | 2.636/2.703 · 2.638/2.703 |
| Toplam | 22.255/22.409 · 21.680/21.781 | 22.256/22.409 · 21.680/21.781 | 22.259/22.409 · 21.680/21.781 |

## P596 ile değişmeden kalan kararlar

| Küme | Dar | Geniş |
|---|---:|---:|
| Doğru kabul | 22.255/22.255 | 22.255/22.255 |
| Doğru token dizisi | 21.680/21.680 | 21.680/21.680 |
| P596 sekiz konum | 8/8 | 8/8 |
| P594 kazanımları | 2/2 | 2/2 |
| Aynı yazımdaki doğrular | 62/62 | 62/62 |
| Altı açık konum | 6/6 | 6/6 |
| Önceki aynı yazımlar | 41/41 | 41/41 |
| Engelleme | 27/27 | 27/27 |
| Tarihsel eşleşme | 489/489 | 489/489 |
| A1 eksiği | 98/98 | 98/98 |
| Kaynak şüphesi | 41/41 | 41/41 |

Kümeler örtüşür. Açık konumların korunması önceki kararın değişmediğini gösterir. P596'nın iki kilitsiz yeniden seçimi ve dört yapay örneği bu koşuda yeniden puanlanmadı. DEV ve P225 geliştirme verileridir. Eğitim, kalibrasyon, kapalı TEST ve yayın işlemi yoktur.
