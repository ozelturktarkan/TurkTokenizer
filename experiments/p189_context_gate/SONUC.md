# P189 · TRAIN bağlamıyla BPE retleri

BPE sayısı 3688 → 3684. Pilot ölçütü karşılanmadı.

| Aynı DEV sözcükleri | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P189 | 19524 | 157 | 3 | 3684 | 110 | 2 |

## İncelenmiş 214 konum

Önceden kapalı destekli iyelikte 2/115, belirtmede 0/18 yeni kabul. Şüpheli grupta 0/53, okuması açık grupta 0/25 yeni kabul. P185’in üç fiziksel kazanımı ve çoğul sahip vetosu doğrulandı.

## P185’teki bütün BPE dönüşleri

| Kaynak sözcüğünün durumu | Sayı |
|---|---:|
| A3 referansi secti A2 retti | 1549 |
| referans A1 adaylarinda yok | 1160 |
| aday var A3 secmedi | 451 |
| morfoloji disi | 450 |
| referans belirsiz | 78 |

## Kalibrasyon

| Ek işlevi | Bölüm | Doğru | Uyuşmaz | Belirsiz | Hizasız | Kol etkin |
|---|---|---:|---:|---:|---:|---|
| POSS_3_SING | fit | 2 | 0 | 0 | 0 | Evet |
| POSS_3_SING | threshold | 5 | 0 | 0 | 0 | Evet |
| CASE_ACC | fit | 0 | 0 | 0 | 0 | Hayır |
| CASE_ACC | threshold | 0 | 0 | 0 | 0 | Hayır |

Kaynak sözcüğe tam hizalanmayan yeni birim kabulleri 0.
Bütün yeni yayınlar ve ek ID’leri koşunun decisions.json dosyasında. Bağlam sınıfları önceki ajan incelemesinden gelir. DEV yeniden kullanılan geliştirme verisidir.
