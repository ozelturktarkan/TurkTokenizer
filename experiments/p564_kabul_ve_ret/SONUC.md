# P564 · P185’in kabul kararlarının incelenmesi

**Dar** · Kazanım 31 / 66. Engellenen yanlış 6 / 110. 21.962 / 21.975 doğru aynı kimliklerle korundu. 1 yeni yanlış ve 0 yeni belirsiz kabul var.

**Baglam** · Kazanım 46 / 66. Engellenen yanlış 17 / 110. 21.933 / 21.975 doğru aynı kimliklerle korundu. 4 yeni yanlış ve 0 yeni belirsiz kabul var.

66 fırsat içinde farklı P185 önerisi 3, korunan eski engel 2, kalan yol ayrılığı 0, aynı yolda incelenebilir konum 61. Gruplar bu sırayla ayrıldı. Son grupta ek kanıt aranır.

Önce yeni yanlışlar ve kayıplar, ardından kazanımlar değerlendirilmeli. P185’in A3 önerisi sabit. Engellenen yanlış BPE’ye döner. Bu işlem doğru çözüm üretmez.

## 258 hedef

| Konum grubu | Ölçülen | P185 | Dar | Bağlam |
|---|---|---:|---:|---:|
| 66 fırsat | Doğru kabul | 0 | 31 | 46 |
| 65 aday eksiği | Yanlış kabul | 0 | 1 | 4 |
| 13 rakip aday | Yanlış kabul | 0 | 0 | 0 |
| 4 belirsiz | Belirsiz kabul | 0 | 0 | 0 |
| 110 eski yanlış | BPE’ye dönen | 0 | 6 | 17 |
| 110 eski yanlış | Kalan yanlış | 110 | 104 | 93 |
| 4.218 ortak ret | Aynı kimlikle korunan | 4.218 | 4.205 | 4.176 |
| Hedefler dışında | Kaybedilen doğru | 0 | 13 | 42 |
| Hedefler dışında | Ek yanlış | 0 | 0 | 0 |

## Tam yol geçişleri

| Küme | Kural | Yeni doğru | Kayıp | Net doğru | Yeni yanlış | Engellenen yanlış | Net yanlış | Yeni belirsiz |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| DEV | dar | 29 | 13 | 16 | 1 | 1 | 0 | 0 |
| DEV | baglam | 41 | 41 | 0 | 4 | 10 | -6 | 0 |
| P225 | dar | 2 | 0 | 2 | 0 | 5 | -5 | 0 |
| P225 | baglam | 5 | 1 | 4 | 0 | 7 | -7 | 0 |
| Toplam | dar | 31 | 13 | 18 | 1 | 6 | -5 | 0 |
| Toplam | baglam | 46 | 42 | 4 | 4 | 17 | -13 | 0 |

## Uçtan uca kaydın yeniden sayımı

| Küme | Kural | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Doğru öneride ret | Bilinen kabullerde uyum |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| DEV tam | P185 | 19.522 | 155 | 3 | 3.688 | 110 | 1.549 | %99,212 |
| DEV tam | dar | 19.538 | 155 | 3 | 3.672 | 110 | 1.533 | %99,213 |
| DEV tam | baglam | 19.522 | 149 | 3 | 3.694 | 110 | 1.549 | %99,243 |
| Web tam | P185 | 2.453 | 260 | 1.294 | 965 | 0 | 308 | %90,417 |
| Web tam | dar | 2.455 | 255 | 1.294 | 968 | 0 | 306 | %90,590 |
| Web tam | baglam | 2.457 | 253 | 1.291 | 971 | 0 | 304 | %90,664 |
| Web kök | P185 | 2.951 | 259 | 797 | 965 | 0 | — | %91,931 |
| Web kök | dar | 2.948 | 259 | 797 | 968 | 0 | — | %91,924 |
| Web kök | baglam | 2.949 | 257 | 795 | 971 | 0 | — | %91,984 |

23.478 DEV ve 4.972 P225 web konumu. Webde 3.148 tekil tam yol, 3.788 tekil kök var. Kök tablosu genel sayıya eklenmez. BPE sayıları belirsiz referansları da içerir.

## 515 kontrol adresi

| Kural | İlk 484 kabul korundu | 5 ek hedef kabul | 489 hedefte aynı kimlikler | Hedefte BPE | Hedefte yanlış | 26 açıktan doğru |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 484 | 0 | 484 | 0 | 5 | 0 |
| dar | 484 | 0 | 484 | 3 | 2 | 0 |
| baglam | 481 | 0 | 481 | 8 | 0 | 0 |

P546 bağlam kuralının ayrı öneri denetiminde 489 / 489 tarihsel hedef anahtar ve kimlikleriyle eşleşti. Bu öneriler A2’ye aktarılmadı. Beş ek hedefi doğru kabul edebilmek için P185’in seçtiği yolun değişmesi gerekir.

258 hedefin 30’u panelle kesişir. 4.218 ortak ret, 21.975 doğru kabulün alt kümesidir. Bu gruplar tekrar eklenmedi. Sayılar geliştirme ve regresyon amaçlıdır. Eğitim, eşik araması, kapalı TEST ve otomatik model seçimi yok.

## Kayıtlar

- kontroller.json (yerel kayıt)
- izler.jsonl.gz (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261223T215403547562Z/sonuclar.json)
- kararlar.tsv.gz (yerel kayıt)
- degisenler.tsv (yerel kayıt)
- inceleme_258.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- bes_ek.tsv (yerel kayıt)
- koruma_21975.tsv.gz (yerel kayıt)
- ortak_ret_4218.tsv.gz (yerel kayıt)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- [receipt.json](runs/20261223T215403547562Z/receipt.json)
- run.log (yerel kayıt)
