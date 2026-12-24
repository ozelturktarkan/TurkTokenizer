# P598 · Kaynak etiketi ve bağlam kanıtı

P597 geniş tabanında 50 cümledeki 52 konum incelendi. 283 adayın 293 fiziksel yolu, konum bazında 231 farklı dizi ve 57 olası referans yolu doğrulandı.

## Kaynakla eşleşen son kararlar

| Kol | Hedefte çözümleme | Tekil dizi | Çoklu yol uyumu | Doğru kabul | Yanlış kabul | Doğru token dizisi | Kazanım | Kayıp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P597 geniş | 0/52 | 0/47 | 0/5 | 22.259/22.409 | 150 | 21.680/21.781 | 0 | 0 |
| Dar | 0/52 | 0/47 | 0/5 | 22.258/22.409 | 151 | 21.679/21.781 | 0 | 1 |
| Geniş | 0/52 | 0/47 | 0/5 | 22.258/22.409 | 151 | 21.679/21.781 | 0 | 1 |

Dokuz eski çoklu konumdan P597’de düzelmiş dördü kontrolde kaldı. Beş açık konumda olası referans yollarıyla uyum ayrı sayıldı. Tekil dizi paydası sabit kaldı.

- **Dar** · Koruma veya kapsam denetimi geçilemedi. P597 geniş tabanı korunsun. Hedef dışında 1 değişiklik, 0 farklı yanlış, 0 hizasız değişiklik ve 1 doğru dizi kaybı.
- **Geniş** · Koruma veya kapsam denetimi geçilemedi. P597 geniş tabanı korunsun. Hedef dışında 1 değişiklik, 0 farklı yanlış, 0 hizasız değişiklik ve 1 doğru dizi kaybı.

## Bağlam işaretlerinin desteklediği okumalar

Tek başına en yüksek desteği alan aday P597 seçimi, kaynak veya üçüncü bir okuma olarak gruplandı. Birden fazla aday en yüksek desteği paylaşırsa eşitlik, olumlu işaret bulunmazsa yetersiz kanıt kaydedildi. Bu tablo önceki etiketleri değiştirmez. Öneriler yukarıdaki kazanımlara eklenmez.

| Kol | Grup | P597 seçimi | Kaynak | Üçüncü aday | Eşit | Yetersiz |
|---|---|---:|---:|---:|---:|---:|
| Dar | Kaynak şüphesi | 16 | 0 | 1 | 1 | 23 |
| Dar | Önceki altı açık konum | 0 | 0 | 0 | 0 | 6 |
| Dar | Çoklu yol | 2 | 0 | 1 | 0 | 2 |
| Dar | Toplam | 18 | 0 | 2 | 1 | 31 |
| Geniş | Kaynak şüphesi | 26 | 0 | 1 | 4 | 10 |
| Geniş | Önceki altı açık konum | 1 | 0 | 2 | 1 | 2 |
| Geniş | Çoklu yol | 2 | 0 | 0 | 2 | 1 |
| Geniş | Toplam | 29 | 0 | 3 | 7 | 13 |

## Gruplar ve panel

Hücrelerde kaynak çözümlemesi ve tekil token dizisi uyumu var. Tekil referans yoksa çizgi kullanıldı.

| Küme | P597 geniş | Dar | Geniş |
|---|---:|---:|---:|
| Kaynak şüphesi | 0/41 · 0/41 | 0/41 · 0/41 | 0/41 · 0/41 |
| Önceki altı açık konum | 0/6 · 0/6 | 0/6 · 0/6 | 0/6 · 0/6 |
| Çoklu yol | 0/5 · — | 0/5 · — | 0/5 · — |
| P597 kazanımları | 4/4 · — | 4/4 · — | 4/4 · — |
| Diğer aynı yazımlar | 708/708 · 632/632 | 708/708 · 632/632 | 708/708 · 632/632 |
| A1 eksiği | 0/98 · 2/56 | 0/98 · 2/56 | 0/98 · 2/56 |
| DEV | 19.623/19.706 · 19.042/19.078 | 19.622/19.706 · 19.041/19.078 | 19.622/19.706 · 19.041/19.078 |
| P225 | 2.636/2.703 · 2.638/2.703 | 2.636/2.703 · 2.638/2.703 | 2.636/2.703 · 2.638/2.703 |
| Toplam | 22.259/22.409 · 21.680/21.781 | 22.258/22.409 · 21.679/21.781 | 22.258/22.409 · 21.679/21.781 |

## Değişmeden kalan kararlar

| Küme | Dar | Geniş |
|---|---:|---:|
| Doğru kabul | 22.258/22.259 | 22.258/22.259 |
| Doğru token dizisi | 21.679/21.680 | 21.679/21.680 |
| P597 kazanımları | 4/4 | 4/4 |
| Aynı yazımdaki doğrular | 708/708 | 708/708 |
| P596 sekiz konum | 8/8 | 8/8 |
| P594 iki kazanım | 2/2 | 2/2 |
| Engelleme | 27/27 | 27/27 |
| Tarihsel eşleşme | 489/489 | 489/489 |
| A1 eksiği | 98/98 | 98/98 |

Koruma listeleri örtüşebilir. A1 eksiği olan 98 konum yanlış kabul sayısında yer alır. Bu konumlarda kaynak anahtarı havuzda yoktur.

## Konum bazında bağlam incelemesi

Dar ve geniş sütunları bağlam desteğini gösterir. Son iki sütun geniş koldaki işaretleri ve nihai işlemi açıklar. Aday ve kaynak gerekçelerinin tümü baglam_52.tsv dosyasında yer alır.

### Kaynak şüphesi

| Konum | Sözcük | Dar | Geniş | Öne çıkan işaret | Son işlem |
|---|---|---|---|---|---|
| DEV/3.13.5/225:230 | marka | mevcut | mevcut | belirleyicinin ardından yalın ad | mevcut seçim destekli |
| DEV/3.13.9/146:151 | marka | mevcut | mevcut | belirleyicinin ardından yalın ad | mevcut seçim destekli |
| DEV/3.137.18/31:32 | o | mevcut | mevcut | bitişik ad başı yok, zamir bağımsız öge olabilir | mevcut seçim destekli |
| DEV/3.137.54/66:74 | kemerini | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.137.72/51:57 | kaleme | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.139.173/56:61 | BAKIN | yetersiz | mevcut | açıklama veya talimat bağlamında ikinci çoğul emir | mevcut seçim destekli |
| DEV/3.139.30/8:12 | içer | mevcut | mevcut | kişi ekli soru parçacığından önce geniş zaman | mevcut seçim destekli |
| DEV/3.170.19/149:162 | performansını | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.175.14/186:195 | haklarına | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.194.30/37:45 | ürünleri | mevcut | mevcut | eksiz ad ile iyelikli baş yan yana | mevcut seçim destekli |
| DEV/3.206.4/0:5 | Ersin | yetersiz | mevcut | karşıtlık ve iyelikli ad önünde kişi adı olasılığı | mevcut seçim destekli |
| DEV/3.240.59/39:41 | bu | mevcut | mevcut | belirleyiciye bağlı ad başı | mevcut seçim destekli |
| DEV/3.246.4/73:81 | tepesini | mevcut | mevcut | ilgi eki ve iyelik kişisi uyuşuyor | mevcut seçim destekli |
| DEV/3.248.74/23:35 | Çörtoğlu'nun | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.248.75/274:282 | rejimini | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.252.2/79:91 | bulunmamıştı | yetersiz | eşit | bulunma hâlli tümleç ve sözlüksel fiil | eşit destek |
| DEV/3.260.5/18:29 | saatlerinde | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.260.5/42:54 | değiştirecek | yetersiz | mevcut | bağlaç sonrasında paralel gelecek zaman | mevcut seçim destekli |
| DEV/3.270.4/25:35 | alanınızda | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.291.11/62:66 | dini | mevcut | mevcut | sağdaki ad için niteleyici, niceleme veya niteleme var, büyük harf tek başına özel ad kanıtı sağlamıyor | mevcut seçim destekli |
| DEV/3.297.34/12:17 | oyunu | yetersiz | eşit | ilgi eki ve iyelik kişisi uyuşuyor | eşit destek |
| DEV/3.34.20/226:230 | Gölü | üçüncü | üçüncü | sağdaki ad için niteleyici | inceleme önerisi |
| DEV/3.351.15/25:36 | istedikleri | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.359.22/82:87 | sarın | yetersiz | mevcut | açıklama veya talimat bağlamında ikinci çoğul emir | mevcut seçim destekli |
| DEV/3.58.22/34:39 | marka | mevcut | mevcut | sağdaki iyelikli adla belirtisiz tamlama | mevcut seçim destekli |
| DEV/3.68.100/0:2 | Bu | mevcut | mevcut | belirleyiciye bağlı ad başı | mevcut seçim destekli |
| DEV/3.68.31/29:37 | koparlar | yetersiz | eşit | koşulu izleyen çoğul yüklem | eşit destek |
| DEV/3.7.3/52:62 | numaraları | mevcut | mevcut | eksiz ad ile iyelikli baş yan yana | mevcut seçim destekli |
| DEV/3.96.6/88:95 | Yapılan | mevcut | mevcut | sağdaki ad için niteleyici | mevcut seçim destekli |
| DEV/3.96.7/51:54 | ile | yetersiz | mevcut | miktar veya araç bildiren ilgeç öbeği | mevcut seçim destekli |
| DEV/3.99.16/145:162 | kurulabileceğinin | eşit | eşit | ilgi eki ve iyelik kişisi uyuşuyor | eşit destek |
| P225/tr-blog:00000901:S005/33:40 | yılları | yetersiz | mevcut | aralık veya liste adında ayrı çoğul eki | mevcut seçim destekli |
| P225/tr-forum:00000435:S021/0:5 | Şimdi | mevcut | mevcut | derece ya da soru odağında zarf | mevcut seçim destekli |
| P225/tr-forum:00000915:S031/29:34 | şimdi | mevcut | mevcut | derece ya da soru odağında zarf, zarf ikilemesi olası | önceki müdahale sabit |
| P225/tr-forum:00000915:S031/35:40 | şimdi | yetersiz | mevcut | zarf ikilemesi olası | önceki müdahale sabit |
| P225/tr-forum:00001111:S023/29:34 | kadar | yetersiz | mevcut | miktar veya araç bildiren ilgeç öbeği | mevcut seçim destekli |
| P225/tr-forum:00002406:S038/21:30 | gerçekten | mevcut | mevcut | derece ya da soru odağında zarf, sıfat öbeğinde derece | mevcut seçim destekli |
| P225/tr-forum:00002627:S001/39:44 | şimdi | yetersiz | yetersiz | — | kanıt yok |
| P225/tr-forum:00002668:S035/55:64 | gerçekten | mevcut | mevcut | derece ya da soru odağında zarf | mevcut seçim destekli |
| P225/tr-guide:00000441:S070/85:96 | belirtileri | yetersiz | mevcut | aralık veya liste adında ayrı çoğul eki | mevcut seçim destekli |
| P225/tr-review:00000327:S012/61:70 | diliyorum | yetersiz | mevcut | belirtili nesneyle dilek bildirme olası | mevcut seçim destekli |

### Önceki altı açık konum

| Konum | Sözcük | Dar | Geniş | Öne çıkan işaret | Son işlem |
|---|---|---|---|---|---|
| DEV/3.137.56/214:220 | üstüne | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.194.32/124:135 | ettiklerini | yetersiz | eşit | adlaşmış yan cümlede özne sayısı yerel bağlamdan kesinleşmiyor | eşit destek |
| DEV/3.320.5/127:134 | notları | yetersiz | üçüncü | sıfat ve yan cümle fiili arasında belirtmeli nesne olasılığı | inceleme önerisi |
| DEV/3.58.59/82:88 | alacak | yetersiz | üçüncü | soru zarfı ve açık ad başı olmadan çekimli gelecek olasılığı | inceleme önerisi |
| DEV/3.59.8/55:59 | göre | yetersiz | yetersiz | — | kanıt yok |
| P225/tr-blog:00000911:S032/44:53 | tuşlarına | yetersiz | mevcut | aynı kök ailesiyle yönelme, sahip sayısı belirsiz | mevcut seçim destekli |

### Çoklu yol

| Konum | Sözcük | Dar | Geniş | Öne çıkan işaret | Son işlem |
|---|---|---|---|---|---|
| DEV/3.137.53/257:258 | o | yetersiz | yetersiz | — | kanıt yok |
| DEV/3.240.22/29:30 | o | mevcut | eşit | belirleyiciye bağlı ad başı / niceleme veya niteleme var, büyük harf tek başına özel ad kanıtı sağlamıyor | eşit destek |
| DEV/3.270.37/4:9 | Bütün | yetersiz | mevcut | niceleme veya niteleme var, büyük harf tek başına özel ad kanıtı sağlamıyor | mevcut seçim destekli |
| DEV/3.359.28/413:420 | Kırmızı | mevcut | mevcut | niceleme veya niteleme var, büyük harf tek başına özel ad kanıtı sağlamıyor | mevcut seçim destekli |
| DEV/3.68.32/18:23 | Bütün | üçüncü | eşit | belirleyiciye bağlı ad başı / niceleme veya niteleme var, büyük harf tek başına özel ad kanıtı sağlamıyor | eşit destek |

DEV ve P225 geliştirme verileridir. Kaynak şüphesi ve dilbilgisel işaretler inceleme önerisidir. Eğitim, kalibrasyon, kapalı TEST ve yayın işlemi yoktur.
