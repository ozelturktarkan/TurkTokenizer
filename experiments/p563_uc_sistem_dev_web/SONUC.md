# P563 · P185 ile iki A3 ve A2 çiftinin karşılaştırması

DEV · P185 19.522 doğru, 155 yanlış, 3.688 BPE · A 15.794 doğru, 151 yanlış, 7.421 BPE · B 15.722 doğru, 145 yanlış, 7.499 BPE

P225 tam yol · P185 2.453 doğru, 260 yanlış, 965 BPE · A 1.969 doğru, 229 yanlış, 1.752 BPE · B 1.956 doğru, 227 yanlış, 1.770 BPE

489 eski eşleşmeden son çıktıda korunanlar P185 484, A 33, B 33.

P185 kendi kapısıyla çalıştı. A ve B, P561’in en iyi ağırlıkları ve P562’nin iki ayrı sabit eşiğini kullandı. Eşikler ve modeller değiştirilmedi. Bu çalışma daha önce incelenmiş geliştirme verileriyle sınırlı.

## DEV · tam yol

| Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Bilinen kabullerde uyum | Doğru / tüm konumlar |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 19.522 | 155 | 3 | 3.688 | 110 | %99,212 | %83,150 |
| A | 15.794 | 151 | 2 | 7.421 | 110 | %99,053 | %67,271 |
| B | 15.722 | 145 | 2 | 7.499 | 110 | %99,086 | %66,965 |

23.478 sözcük ve 36 belge. P250 ile aynı kaynak hizası kullanıldı. Birden fazla birime bölünen sözcükler ayrı sayıldı. Kabulde kanonik yol karşılaştırıldı.

| Sistem | Doğru yol önerildi | Doğru yol BPE’ye döndü | Eşik nedeniyle | Aday eksikliğinde yanlış kabul |
|---|---:|---:|---:|---:|
| P185 | 21.071 | 1.549 | — | 43 |
| A | 21.008 | 5.214 | 5.199 | 79 |
| B | 21.013 | 5.291 | 5.276 | 76 |

Doğru öneride ret, tam hizalı ve kodlanabilir doğru bir yolun BPE’ye dönmesidir. P185’te birden çok kural ve güven denetimi olduğundan yalnız eşik etkisi ayrılmadı.

| Fark | Doğru + / − | Net doğru [%95] | Yanlış + / − | Net yanlış [%95] | Net belirsiz | Net BPE |
|---|---:|---:|---:|---:|---:|---:|
| A-P185 | 54 / 3782 | -3728 [-4340.07, -3103.98] | 71 / 75 | -4 [-27.00, 21.02] | -1 | +3733 |
| B-P185 | 32 / 3832 | -3800 [-4417.02, -3181.90] | 67 / 77 | -10 [-33.00, 15.00] | -1 | +3811 |
| B-A | 58 / 130 | -72 [-93.00, -51.00] | 1 / 7 | -6 [-11.00, -2.00] | +0 | +78 |

## P225 web · tam yol

| Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Bilinen kabullerde uyum | Doğru / tüm konumlar |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 2.453 | 260 | 1.294 | 965 | 0 | %90,417 | %49,336 |
| A | 1.969 | 229 | 1.022 | 1.752 | 0 | %89,581 | %39,602 |
| B | 1.956 | 227 | 1.019 | 1.770 | 0 | %89,601 | %39,340 |

4.972 kaynak sözcüğünün 3.148 tanesinde bu düzeyde tekil referans var. P225 kuralıyla kısmi morfoloji kabulü, puanlanabilir bir konumda uyuşmazlıktır. BPE sütunu referansı belirsiz sözcükleri de kapsar. Tekil referansı olan konumlarda doğru kabul payı P185 %77,922, A %62,548, B %62,135.

| Sistem | Doğru yol önerildi | Doğru yol BPE’ye döndü | Eşik nedeniyle | Aday eksikliğinde yanlış kabul |
|---|---:|---:|---:|---:|
| P185 | 2.761 | 308 | — | 56 |
| A | 2.763 | 794 | 770 | 53 |
| B | 2.765 | 809 | 785 | 53 |

Doğru öneride ret, tam hizalı ve kodlanabilir doğru bir yolun BPE’ye dönmesidir. P185’te birden çok kural ve güven denetimi olduğundan yalnız eşik etkisi ayrılmadı.

| Fark | Doğru + / − | Net doğru [%95] | Yanlış + / − | Net yanlış [%95] | Net belirsiz | Net BPE |
|---|---:|---:|---:|---:|---:|---:|
| A-P185 | 9 / 493 | -484 [-535.00, -437.98] | 7 / 38 | -31 [-45.00, -17.00] | -272 | +787 |
| B-P185 | 8 / 505 | -497 [-548.02, -450.00] | 4 / 37 | -33 [-47.00, -19.00] | -275 | +805 |
| B-A | 2 / 15 | -13 [-21.00, -6.00] | 2 / 4 | -2 [-7.00, 3.00] | -3 | +18 |

## P225 web · kök

| Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Bilinen kabullerde uyum | Doğru / tüm konumlar |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 2.951 | 259 | 797 | 965 | 0 | %91,931 | %59,352 |
| A | 2.371 | 221 | 628 | 1.752 | 0 | %91,474 | %47,687 |
| B | 2.359 | 219 | 624 | 1.770 | 0 | %91,505 | %47,446 |

4.972 kaynak sözcüğünün 3.788 tanesinde bu düzeyde tekil referans var. P225 kuralıyla kısmi morfoloji kabulü, puanlanabilir bir konumda uyuşmazlıktır. BPE sütunu referansı belirsiz sözcükleri de kapsar. Tekil referansı olan konumlarda doğru kabul payı P185 %77,904, A %62,592, B %62,276.

| Fark | Doğru + / − | Net doğru [%95] | Yanlış + / − | Net yanlış [%95] | Net belirsiz | Net BPE |
|---|---:|---:|---:|---:|---:|---:|
| A-P185 | 9 / 589 | -580 [-634.00, -529.00] | 7 / 45 | -38 [-53.00, -23.00] | -169 | +787 |
| B-P185 | 8 / 600 | -592 [-647.00, -539.00] | 4 / 44 | -40 [-55.00, -26.00] | -173 | +805 |
| B-A | 3 / 15 | -12 [-20.00, -4.00] | 4 / 6 | -2 [-8.00, 4.00] | -4 | +18 |

Farklar soldaki sistem eksi sağdaki sistemdir. Her veri kümesinde aynı belgelerle 2.000 eşlenmiş örnekleme yapıldı. Aralıklar adet farkının %2,5 ve %97,5 yüzdelikleridir. Belirsiz kabulde doğruluk bilinmiyor.

## 515 adres · tarihsel öneri ve son kabul

| Sistem | A3 önerisi / 489 | Korunan / 489 | Aynı kimliklerle | BPE’ye giden | Yanlış kabul | Kazanılan / 26 | Doğru / 515 |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 484 | 484 | 484 | 0 | 5 | 0 | 484 |
| A | 484 | 33 | 33 | 456 | 0 | 0 | 33 |
| B | 485 | 33 | 33 | 456 | 0 | 0 | 33 |

| Alt grup | Konum | P185 doğru | A doğru | B doğru |
|---|---:|---:|---:|---:|
| İlk kazanımlar | 484 | 484 | 33 | 33 |
| Sonraki beş | 5 | 0 | 0 | 0 |
| Eski uyuşmazlıklar | 26 | 0 | 0 | 0 |
| DEV paneli | 412 | 388 | 29 | 29 |
| Web paneli | 103 | 96 | 4 | 4 |

P185’in 484 doğru kabulüne daha sonraki bağlam incelemelerinde beş doğru öneri eklenmişti. 489, o önerilerin kontrol sayısıdır. Önceki kuralları yeni sistemlere eklemedik. Kaynakla doğru eşleşen kabuller ve eski kimlik dizisini de koruyanlar ayrı gösterildi. Bu seçilmiş 515 konum genel sonuçların içindedir, toplamlara yeniden eklenmez.

## Ham metinden çıktıya

| Küme | Sistem | Cümle | Toplam kimlik | 1.000 bayt başına kimlik | Süre (sn) |
|---|---|---:|---:|---:|---:|
| DEV | P185 | 1.985 | 82.746 | 418.80 | 763.6 |
| DEV | A | 1.985 | 86.505 | 437.83 | 769.0 |
| DEV | B | 1.985 | 86.539 | 438.00 | 773.2 |
| P225 | P185 | 512 | 16.925 | 417.64 | 158.0 |
| P225 | A | 512 | 17.585 | 433.93 | 157.9 |
| P225 | B | 512 | 17.583 | 433.88 | 158.1 |

Süreye aday izleme ek yükü dahildir. Kimlik sayısı tüm cümleyi kapsar ve dil modeli bit/bayt ölçümünden ayrıdır. Öncelik yanlış ve belirsiz kabullerdedir. Otomatik seçim veya üretim değişikliği yapılmadı.

## Kayıtlar

- kontroller.json (yerel kayıt)
- tarama_makbuzu.json (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- panel_degisimi.tsv (yerel kayıt)
- bes_kazanim.tsv (yerel kayıt)
- degisimler.tsv.gz (yerel kayıt)
- yanlis_kabuller.tsv (yerel kayıt)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- gecisler.tsv (yerel kayıt)
- sonuclar.json (yerel kayıt)
- [receipt.json](runs/20261223T204230089233Z/receipt.json)
- run.log (yerel kayıt)
