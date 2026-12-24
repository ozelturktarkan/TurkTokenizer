# P571 · P185 ve P568 ortak motoru

**Canlı motor P568 ile eşleşti.**
22.021/22.021 doğru kabul, 27/27 engelleme ve 489/489 tarihsel konum aynı kimliklerle korundu.
28.450 konumda 0 fark, 0 eski doğru kaybı.

## Uçtan uca karşılaştırma

| Sistem | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| P185 | 21.975 | 415 | 1.297 | 4.653 | 110 |
| P568 kayıtlı | 22.021 | 388 | 1.297 | 4.634 | 110 |
| P571 canlı | 22.021 | 388 | 1.297 | 4.634 | 110 |

P185’e göre BPE’den gelen 46 doğru kabul, BPE’ye dönen 27 yanlış kabul, 0 kayıp var. Karşılaştırma tam morfolojik yola göre yapıldı.

| Veri | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |
|---|---:|---:|---:|---:|
| DEV_full | 19.563 | 143 | 3 | 3.659 | 110 |
| P225_full | 2.458 | 245 | 1.294 | 975 | 0 |
| P225_root | 2.950 | 250 | 797 | 975 | 0 |

## Korumalar ve motor

- 46/46 kazanım ve 42/42 geri alınan doğru korundu.
- Panelde 515/515 konum aynı. 489 tarihsel öneri içinde 484 doğru kabul ve aynı kalan 5 ek BPE kararı var.
- 2.497/2.497 cümlenin tam çıkış dizisi P568 ile aynı. 28.065 sözcük birimi ve 99.685 çıktı kimliği işlendi.
- P563 ile eşleşen cümle sayıları P185 2.497/2.497, A 2.497/2.497, B 2.497/2.497.
- Toplam cümle işleme süresi 997.9 saniye. Model yükleme, ön sınama ve sonuç denetimi hariç.

P185, A ve B metni canlı olarak işler. Yalnız P185’in seçtiği yol kabul edilebilir. A ve B kendi A2 kapılarını kullanır. Öneri ve çıkış kimlikleri, yollar, aday sırası ve tam metin geri çözümü denetlenir. P570’in önerileri uygulanmadı. Kararlı P21 ve üretim seçimi değişmedi.

DEV ve P225 geliştirme ve regresyon verisidir. Eğitim, kalibrasyon, bağımsız başarım ölçümü, kapalı TEST erişimi veya yayın yapılmadı.

## Dosyalar

- kontroller.json (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261224T015500786974Z/sonuclar.json)
- kaynak_olcumleri.tsv (yerel kayıt)
- cumleler.tsv (yerel kayıt)
- rotalar.tsv (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- koruma_22021.tsv.gz (yerel kayıt)
- engellenen_27.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- kazanim_46.tsv (yerel kayıt)
- geri_alinan_42.tsv (yerel kayıt)
- degisenler.tsv (yerel kayıt)
- kayiplar.tsv (yerel kayıt)
- p185_farklari.tsv (yerel kayıt)
- [receipt.json](runs/20261224T015500786974Z/receipt.json)
- run.log (yerel kayıt)
