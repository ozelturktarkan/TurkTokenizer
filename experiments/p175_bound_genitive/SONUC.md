# P175 · Başka bir isme bağlanan tamlayan

**Gideni** için A3 seçimi **belirtme**, A2 sonrasında çıktı **BPE**. Birinci ve ikinci adayın puan farkı 0.004192.

| TRAIN kaydı | Sözcük | P21 → P175 çıktısı | Aday puanları ve eski kabul korundu |
|---|---|---|---|
| bio_118 | gideni | MORPH → BPE | hayır |
| 1.13.104 | gideni | MORPH → MORPH | evet |
| news_1748 | çalışanı | BPE → BPE | evet |
| news_1913 | kalanı | BPE → BPE | evet |
| 3.159.24 | çalışanı | BPE → BPE | evet |
| 3.89.22 | Kalanı | BPE → BPE | evet |
| news_482 | olanıydı | BPE → BPE | evet |
| 3.253.28 | kazanı | MORPH → MORPH | evet |
| ins_34 | olanı | MORPH → MORPH | evet |
| 1.13.333 | biteni | MORPH → MORPH | evet |

Şirketin çalışanı ve cadı kazanı dahil dokuz kontrol eski tam yol, puan, kabul ve sözcük ID’leriyle denetlendi. Şüpheli referanslar yalnız değişmezlik kontrolüne girdi.

| Ölçüm | CALIB | Tekrar kullanılan DEV |
|---|---:|---:|
| Değişen puan dizisi | 0 | 0 |
| Kaybedilen doğru seçim | 0 | 0 |
| Kazanılan doğru kabul | 0 | 0 |
| Kaybedilen doğru kabul | 0 | 0 |
| Eklenen yanlış kabul | 0 | 0 |

A2 fit bölümünde 15987 birimin 0 tanesinde puan değişti. Bunların 0 tanesi etiketli ve kabule uygundu.

A2 threshold bölümünde 11349 birimin 0 tanesinde puan değişti. Bunların 0 tanesi etiketli ve kabule uygundu.

Değişen puanlar için doğrudan kalibrasyon desteği eksik. Odakta alınan A2 kararı tekil bir gözlemdir.

Pilot değerlendirmesi **A3 DÜZELTTİ · A2 ÇEKİMSER**. Süre 82.7 saniye.
Ayrıntılar train-evidence.json, activations.json, regressions.json ve result.json dosyalarında.
