# P567 · Dört grupta 398 yanlış kabul

**10/398 yanlış kabul BPE’ye döndü, 388 yanlış kabul kaldı.** Doğru adayın bulunduğu 299 konumda 51 doğru alternatif saptandı.
Koruma kaybı var. Değişen kararları inceleyin. Aynı kimliklerle 22.012/22.021 doğru ve 17/17 engelleme korundu. 489/489 tarihsel öneri doğrulandı, 484 doğru kabul var.
9 doğru kaybı ve 0 yeni yanlış kabul var. P566’ya göre BPE farkı +19.

## Dört grup

| Grup | Konum | Rakip önerisi | Doğru rakip | BPE’ye dönüş | İkisi birden | Kalan yanlış |
|---|---:|---:|---:|---:|---:|---:|
| aday eksik | 99 | 0 | 0 | 1 | 0 | 98 |
| kök | 76 | 6 | 6 | 4 | 4 | 72 |
| kök türü | 120 | 24 | 22 | 4 | 4 | 116 |
| ek zinciri veya son tür | 103 | 24 | 23 | 1 | 1 | 102 |
| Adayı olan toplam | 299 | 54 | 51 | 9 | 9 | 290 |
| Tümü | 398 | 54 | 51 | 10 | 9 | 388 |

Doğru rakip, kaynakla eşleşen ve P21’de fiziksel olarak doğrulanmış alternatif öneridir. Mevcut A3 ve A2 sabit. Alternatifler çıktıya aktarılmadı. Bir konumda hem doğru rakip bulunabilir hem de eski yanlış kabul BPE’ye dönebilir. İki sütun toplanmaz.

Tüm veride önerilen 444 rakibin 51 tanesi kaynakla eşleşti. 376 anahtar uyuşmazlığı, 0 kimlik uyuşmazlığı, 2 fiziksel belirsizlik ve 15 etiketsiz öneri var. Rakipleri doğrudan kabul etmek 374 mevcut doğruyu yanlışla değiştirirdi.

Parçacık ve sıfır ek fiil grubunda 94 konumun 72 tanesi doğru, 22 tanesi yanlış kabul. Bu gözlem tek başına BPE gerekçesi olmadı.

## P566 korumaları

- 46/46 kazanım ve 42/42 geri alınan doğru korundu. İki sayı da 22.021 doğrunun içindedir.
- Önceki dört ek yanlışın 4/4 tanesi BPE’de. 398 dışında 28.043/28.052 karar ve kimlik aynı kaldı.
- 515 panel konumunun 515 tanesinde karar ve kimlikler aynı. İlk grupta 484/484 doğru kabul, ek beş öneride 5/5 BPE, diğer 26 konumda 26 yanlış kabul var.

## DEV ve web toplamları

| Sistem | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| P185 | 21.975 | 415 | 1.297 | 4.653 | 110 |
| P566 | 22.021 | 398 | 1.297 | 4.624 | 110 |
| P567 | 22.012 | 388 | 1.297 | 4.643 | 110 |

| Kapsam | Sistem | Konum | Etiketli | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru öneriye ret | Kabul uyumu |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV tam | P185 | 23.478 | 23.298 | 19.522 | 155 | 3 | 3.688 | 110 | 1.549 | %99,212 |
| DEV tam | P566 | 23.478 | 23.298 | 19.563 | 145 | 3 | 3.657 | 110 | 1.508 | %99,264 |
| DEV tam | P567 | 23.478 | 23.298 | 19.554 | 143 | 3 | 3.668 | 110 | 1.517 | %99,274 |
| Web tam | P185 | 4.972 | 3.148 | 2.453 | 260 | 1.294 | 965 | 0 | 308 | %90,417 |
| Web tam | P566 | 4.972 | 3.148 | 2.458 | 253 | 1.294 | 967 | 0 | 303 | %90,668 |
| Web tam | P567 | 4.972 | 3.148 | 2.458 | 245 | 1.294 | 975 | 0 | 303 | %90,936 |
| Web kök | P185 | 4.972 | 3.788 | 2.951 | 259 | 797 | 965 | 0 | — | %91,931 |
| Web kök | P566 | 4.972 | 3.788 | 2.951 | 257 | 797 | 967 | 0 | — | %91,989 |
| Web kök | P567 | 4.972 | 3.788 | 2.950 | 250 | 797 | 975 | 0 | — | %92,188 |

Kabul uyumu doğru ve yanlış kabuller üzerinden hesaplandı. Web kök ve tam yol düzeyleri örtüşür. DEV ile P225 geliştirme verisidir. Kapalı TEST, eğitim, kalibrasyon ve üretim değişikliği yok.

## Kayıtlar

- kontroller.json (yerel kayıt)
- izler.jsonl.gz (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261223T224504190559Z/sonuclar.json)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- inceleme_398.tsv (yerel kayıt)
- aday_eksik_99.tsv (yerel kayıt)
- kok_76.tsv (yerel kayıt)
- tur_120.tsv (yerel kayıt)
- zincir_103.tsv (yerel kayıt)
- degisenler.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- koruma_22021.tsv.gz (yerel kayıt)
- engellenen_17.tsv (yerel kayıt)
- kazanim_46.tsv (yerel kayıt)
- geri_alinan_42.tsv (yerel kayıt)
- alternatifler.tsv (yerel kayıt)
- soru_parcacigi.tsv (yerel kayıt)
- kayiplar.tsv (yerel kayıt)
- [receipt.json](runs/20261223T224504190559Z/receipt.json)
- run.log (yerel kayıt)
