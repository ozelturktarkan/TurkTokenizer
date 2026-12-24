# P195 · Aynı kökte rakip ek zincirleri

Pilot ölçütü karşılanmadı.

| Sürüm | DEV sözcüğü | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 23478 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P195 | 23478 | 19531 | 156 | 3 | 3678 | 110 | 2 |

| A3 kararı | Kapsam | Düzeltti | Bozdu | İkisi de uyuşmadı | Çözümsüz | Yeni doğru | Yeni yanlış | Belirsiz/hizasız kabul |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Eski yol korundu | 859 | 0 | 0 | 0 | 0 | 9 | 1 | 0 |
| Ek zinciri değişti | 26 | 14 | 11 | 1 | 0 | 0 | 0 | 0 |

Korunan P185 kazanım ve veto sayısı 4. Güvenli doğru açılışlar 8 köke ve 7 belgeye yayılıyor.
Kapsam ve güvenlik ölçütü karşılanmadı.
A3 net seçim kazancı ve en az bir yayımlanmış doğru zincir değişimi ölçütü karşılanmadı.

## Yeni A2'nin kalibrasyonu

| Kanal | Uyum belgeleri | Uyum (doğru / yanlış / belirsiz) | Eşik belgeleri | Eşik (doğru / yanlış / belirsiz) | Eşik | Kabul tanığı |
|---|---:|---|---:|---|---|---:|
| Korundu | 24 | 377 / 185 / 0 | 17 | 239 / 129 / 0 | 2.1120296119792665 | 3 |
| Değişti | 7 | 8 / 4 / 0 | 9 | 2 / 7 / 0 | kapalı | 0 |

DEV daha önce geliştirmede kullanılmıştır. Doğru ve uyuşmaz sayıları özgün tam yol referansına göredir. Kapsamdaki A1 eksikleri, A3 hataları ve A2 retleri result.json içinde ayrı sayılır. Değişen yollar, cümleleri ve yayımlanan fiziksel ID’ler changes.json içindedir.
