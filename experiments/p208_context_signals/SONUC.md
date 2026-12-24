# P208 · Aynı yazımda özel ad ve cins isim

56 yazım, 313 konum, 92 TRAIN belgesi. Özel adlar kontrollü olarak küçük harfe çevrilip kesmeleri kaldırılmıştır. Cins isimler kaynakta doğal küçük harflidir. Karşılaştırma referans etiketlerine göredir.

| İşaret | Özel adda doğru PROPN | Cins isimde sahte PROPN | Cins isimde doğru NOUN | Özel adda yanlış NOUN | Çekimser (özel / cins) | Çelişki (özel / cins) |
|---|---:|---:|---:|---:|---:|---:|
| Kişi adı bağı | 4/105 (%3,8) | 3/208 (%1,4) | 0/208 (%0,0) | 0/105 (%0,0) | 101 / 205 | 0 / 0 |
| Aynı türden sıralama | 1/105 (%1,0) | 0/208 (%0,0) | 1/208 (%0,5) | 0/105 (%0,0) | 104 / 206 | 0 / 1 |
| İki işaret birlikte | 5/105 (%4,8) | 3/208 (%1,4) | 1/208 (%0,5) | 0/105 (%0,0) | 100 / 203 | 0 / 1 |
| Kontrol · soldaki büyük harf | 55/105 (%52,4) | 36/208 (%17,3) | 0/208 (%0,0) | 0/105 (%0,0) | 50 / 172 | 0 / 0 |
| Kontrol · komşu bağlaç/virgül | 16/105 (%15,2) | 50/208 (%24,0) | 0/208 (%0,0) | 0/105 (%0,0) | 89 / 158 | 0 / 0 |

Aşağıdaki fark, her yazımda özel ad desteğinin iki taraftaki oranları çıkarılıp yazımlara eşit ağırlık verilerek hesaplanır. Pozitif değer, aynı yazımda işaretin özel ad cümlelerinde daha sık özel adı desteklediğini gösterir. İki tarafı da doğru sütunu, en az bir özel adı ve en az bir cins ismi açıkça doğru desteklenen yazımları sayar.

| İşaret | Yazım başına ortalama fark (yüzde puan) | İki tarafı da doğru (yazım) | Doğru / sahte özel ad desteği görülen belge |
|---|---:|---:|---:|
| Kişi adı bağı | +3,61 | 0/56 | 3 / 2 |
| Aynı türden sıralama | +1,79 | 1/56 | 1 / 0 |
| İki işaret birlikte | +5,40 | 1/56 | 4 / 2 |
| Kontrol · soldaki büyük harf | +37,14 | 0/56 | 26 / 19 |
| Kontrol · komşu bağlaç/virgül | -7,37 | 0/56 | 7 / 17 |

## Kök ve tam ek yolu

| İşaret | Tek doğru kanonik yol | Tek yanlış kanonik yol | Birden çok yol kaldı | Çoklu yolların içinde referans var | Tek doğru fiziksel PROPN yolu |
|---|---:|---:|---:|---:|---:|
| Kişi adı bağı | 1 | 1 | 5 | 3 | 1 |
| Aynı türden sıralama | 1 | 0 | 1 | 1 | 0 |
| İki işaret birlikte | 2 | 1 | 6 | 4 | 1 |
| Kontrol · soldaki büyük harf | 24 | 12 | 55 | 31 | 24 |
| Kontrol · komşu bağlaç/virgül | 3 | 14 | 49 | 13 | 3 |

Son sütun, kaynakta geri döndüğü doğrulanmış fiziksel kök ve ek ID dizisinin tek başına kaldığı özel ad konumlarını sayar. Bir sınıf içinde birkaç yol açık kalabilir. 1 cins isim konumunda tam NOUN referansı özgün havuzda bulunmuyor.

## Desteği hangi bağ verdi?

| İşaret | Bağ | Doğru PROPN | Sahte PROPN | Doğru NOUN | Yanlış NOUN | Kararsız veya çelişkili |
|---|---|---:|---:|---:|---:|---:|
| Aynı türden sıralama | bağlaçla bağlı öğe sözlükte tanınmadı | 0 | 0 | 0 | 0 | 34 |
| Aynı türden sıralama | paralel öğe: material | 0 | 0 | 1 | 0 | 0 |
| Aynı türden sıralama | paralel öğe: month | 0 | 0 | 0 | 0 | 1 |
| Aynı türden sıralama | paralel öğe: person | 0 | 0 | 0 | 0 | 3 |
| Aynı türden sıralama | paralel öğe: territory | 1 | 0 | 0 | 0 | 0 |
| Kişi adı bağı | bitişik kişi adı | 4 | 3 | 0 | 0 | 0 |

Her işaret ve karar yönü için kayıtlardaki ilk iki farklı yazımdan kısa bağlamlar.

- Aynı türden sıralama · referans NOUN, destek NOUN · 3.355.32 · Fiber epoksi polyester ve [çini] birleşimi malzemeyle yapılan heykelin yeni halinin beğenildiğini anlatan
- Aynı türden sıralama · referans NOUN, destek abstain · 1.11.166 · eski bayan arkadaşlarına da rastlayınca , parlamak ve [sarayında] şölenler vermek isteyecektir .
- Aynı türden sıralama · referans NOUN, destek abstain · 2.1.134 · Erişim denetimi , kullanıcıları , [grupları] ve bilgisayarları bilgisayar veya ağ üzerindeki nesnelere erişmek
- Aynı türden sıralama · referans NOUN, destek conflict · 3.119.15 · yapmak , kalanı da iki taksitte nisan ve [mayısta] vererek soruna çözüm sağlayabildik .
- Aynı türden sıralama · referans PROPN, destek PROPN · 3.283.9 · Fiat bu projenin lider ülkesi olarak Brezilya ve [çini] düşünüyordu .
- Aynı türden sıralama · referans PROPN, destek abstain · 2.1.774 · dosya bulunursa , program giriş klasörünü açar ve [belgeleri] yok sayar .
- Aynı türden sıralama · referans PROPN, destek abstain · 2.1.781 · Yerel Kullanıcılar ve [grupları] , yerel olarak bilgisayarda depolanan kullanıcı ve □
- Kişi adı bağı · referans NOUN, destek PROPN · 2.1.810 · Yerel [grupları] yönetmek için aşağıdaki tabloda bulunan komut satırı aracını
- Kişi adı bağı · referans NOUN, destek PROPN · 2.1.3295 · Hedef [aralıkta] , kaynak aralıkla aynı sayıda satır ve sütun
- Kişi adı bağı · referans PROPN, destek PROPN · 3.40.41 · Bahattin Yücel , İstanbul'a dikkat çekmek için Murat [belgenin] meşhur kültür turlarına İstanbullu milletvekillerini davet etmeyi öneriyor
- Kişi adı bağı · referans PROPN, destek PROPN · 3.101.16 · Takımın başına da tam yetki ile inandığı Fatih [terimi] getirmiş .

Kararlar yalnız bu tanı panelinde ölçüldü. Bu oranlar doğal küçük harfli kişi adı başarısı veya üretimdeki A2 kabul artışı için tahmin vermez.

Koşu dizinindeki `decisions.jsonl` her özgün cümleyi, hedefi, tanığı, işaretin yönünü ve açık kalan tam yolları içerir. `by-form.json` her yazımın kaynak envanterini ve iki tarafının sayımlarını, `result.json` belge dağılımını ve iki işaretin birlikte verdikleri kararları içerir.
