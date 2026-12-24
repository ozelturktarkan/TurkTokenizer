# P568 · İkilemeler ve özel adlar

**9/9 doğru geri alındı. P567’nin 10/10 yeni engellemesi korundu.** 0 eski yanlış yeniden kabul edildi. 8/8 kontrol aynı kaldı.
P566’nın 22.021/22.021 doğrusu ve 17/17 engellemesi aynı kimliklerle duruyor. P567’nin 22.012/22.012 doğrusu korundu.
Panelde 489/489 tarihsel öneri doğrulandı. 484 doğru kabul var.

## 27 konum

| Grup | Konum | Doğru | Yanlış | BPE | P566 ile aynı | P567 ile aynı |
|---|---:|---:|---:|---:|---:|---:|
| Kayıplar | 9 | 9 | 0 | 0 | 9 | 0 |
| Engellemeler | 10 | 0 | 0 | 10 | 0 | 10 |
| Ek kontroller | 8 | 6 | 2 | 0 | 8 | 8 |
| Toplam | 27 | 15 | 2 | 10 | 17 | 18 |

Diğer 28.423 konumun 28.423 tanesinde çıktı aynı kaldı. P566’nın 46/46 kazanımı ve 42/42 geri alınan doğrusu korundu.
515 panel adresinin 515 tanesi P567 ile aynı. İlk 484 konumda 484 doğru kabul, beş ek öneride 5 BPE, diğer 26 konumda 26 yanlış kabul var.

## Kaynak etiketlerini karşılaştırma

Aynı kısa öbekte farklı kaynak yolları görülen 14 konum ayrıca işaretlendi. Bunlar inceleme adaylarıdır. Kaynaklar ve ölçüm paydaları değişmedi.

| Öbek | Konum | Cümle | DEV etiketi | P225 etiketi | Farklı yol |
|---|---:|---:|---|---|---|
| açık açık | 2 | 1 | açık + ADJ → ADJ | — | Hayır |
| ele alan | 1 | 1 | — | al + VERB + PART_AN → ADJ | Hayır |
| kolay kolay | 2 | 1 | kolay + ADJ → ADJ | — | Hayır |
| sık sık | 10 | 5 | sık + ADJ → ADJ | sık + ADV → ADV | Evet |
| tek tek | 2 | 1 | tek + ADJ → ADJ | — | Hayır |
| yavaş yavaş | 2 | 1 | — | yavaş + ADV → ADV | Hayır |
| yer alan | 4 | 4 | alan + NOUN → NOUN | al + VERB + PART_AN → ADJ | Evet |

Bir ikilemenin cümledeki zarf görevi ile tek sözcüğün sözlük türü farklı olabilir. Hâl ekli özel ad, önündeki sözcüğün ad okumasını tek başına kanıtlamaz. Aynı sözcükler farklı cümlelerde farklı görevler üstlenebilir.

Bu koşullar P567 örnekleri incelendikten sonra geliştirildi. P566 kabulünü geri almak yalnız kayıtlı kaynakla uyumu gösterir.

## DEV ve web toplamları

| Sistem | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| P185 | 21.975 | 415 | 1.297 | 4.653 | 110 |
| P566 | 22.021 | 398 | 1.297 | 4.624 | 110 |
| P567 | 22.012 | 388 | 1.297 | 4.643 | 110 |
| P568 | 22.021 | 388 | 1.297 | 4.634 | 110 |

| Kapsam | Sistem | Konum | Etiketli | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru öneriye ret | Kabul uyumu |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV tam | P185 | 23.478 | 23.298 | 19.522 | 155 | 3 | 3.688 | 110 | 1.549 | %99,212 |
| DEV tam | P566 | 23.478 | 23.298 | 19.563 | 145 | 3 | 3.657 | 110 | 1.508 | %99,264 |
| DEV tam | P567 | 23.478 | 23.298 | 19.554 | 143 | 3 | 3.668 | 110 | 1.517 | %99,274 |
| DEV tam | P568 | 23.478 | 23.298 | 19.563 | 143 | 3 | 3.659 | 110 | 1.508 | %99,274 |
| Web tam | P185 | 4.972 | 3.148 | 2.453 | 260 | 1.294 | 965 | 0 | 308 | %90,417 |
| Web tam | P566 | 4.972 | 3.148 | 2.458 | 253 | 1.294 | 967 | 0 | 303 | %90,668 |
| Web tam | P567 | 4.972 | 3.148 | 2.458 | 245 | 1.294 | 975 | 0 | 303 | %90,936 |
| Web tam | P568 | 4.972 | 3.148 | 2.458 | 245 | 1.294 | 975 | 0 | 303 | %90,936 |
| Web kök | P185 | 4.972 | 3.788 | 2.951 | 259 | 797 | 965 | 0 | — | %91,931 |
| Web kök | P566 | 4.972 | 3.788 | 2.951 | 257 | 797 | 967 | 0 | — | %91,989 |
| Web kök | P567 | 4.972 | 3.788 | 2.950 | 250 | 797 | 975 | 0 | — | %92,188 |
| Web kök | P568 | 4.972 | 3.788 | 2.950 | 250 | 797 | 975 | 0 | — | %92,188 |

Kabul uyumu doğru ve yanlış kabuller üzerinden hesaplandı. Web kök ve tam yol düzeyleri örtüşür. DEV ile P225 geliştirme verisidir. Kapalı TEST, eğitim, kalibrasyon ve üretim değişikliği yok.

## Kayıtlar

- kontroller.json (yerel kayıt)
- izler.jsonl.gz (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261223T225904506771Z/sonuclar.json)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- inceleme_27.tsv (yerel kayıt)
- kayip_9.tsv (yerel kayıt)
- engel_10.tsv (yerel kayıt)
- kontrol_8.tsv (yerel kayıt)
- etiket_inceleme.tsv (yerel kayıt)
- ortak_etiket_farklari.tsv (yerel kayıt)
- degisenler.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- koruma_22021.tsv.gz (yerel kayıt)
- koruma_22012.tsv.gz (yerel kayıt)
- engellenen_17.tsv (yerel kayıt)
- kazanim_46.tsv (yerel kayıt)
- geri_alinan_42.tsv (yerel kayıt)
- [receipt.json](runs/20261223T225904506771Z/receipt.json)
- run.log (yerel kayıt)
