# P214 · Başka soyadından ön ad tanığı

Pilot hedefi karşılandı. Önceki çekimser kararlardan 1 konum tek doğru fiziksel yol kazandı. Yeni yanlış yol sayısı 0.

TRAIN kaynağında uygun bulunan 2 kayıt 1 ayrı belgeden geliyor. Panel ile ortak normalize cümle sayısı 0.

- hákimi Şenol Peker'in · belge 3.322, cümle 3.322.20, kaynak satırı 496306.
- hákimi Şenol Peker'in · belge 3.322, cümle 3.322.33, kaynak satırı 496580.

| Kol | Doğru özel ad / 105 | Çekimser özel ad | Tek doğru fiziksel özel ad yolu | Sahte özel ad / 208 |
|---|---:|---:|---:|---:|
| P213 | 13 | 92 | 12 | 0 |
| Ön ad tanığı + eylem yakınlığı | 15 | 90 | 12 | 0 |
| Ön ad tanığı + özne bağı | 14 | 91 | 13 | 0 |

| TRAIN bağlamı | Ön ad tanığı | Yakın eylem | Öznenin eylemi | P213 | Yakınlık kolu | P214 | Seçilen yol ve ID |
|---|---|---|---|---|---|---|---|
| Şenol Güneş’in çalıştırdığı Trabzonspor | 3.322 | çalıştırdığı | çalıştırdığı | abstain | PROPN | PROPN | güneş/PROPN + CASE_GEN [[98996, 223534]] |
| Şenol Güneş’in hatalarıyla oynadık | 3.322 | oynadık | — | abstain | PROPN | abstain | — |
| Güneş’in Aslan burcuna geçmesiyle | — | — | — | abstain | abstain | abstain | — |
| Yılmaz Güney’e bir film çektim | — | çektim | — | abstain | abstain | abstain | — |
| Gülden Kale’yi … ayrı tuttu | — | — | — | abstain | abstain | abstain | — |

P213'teki 12 tek doğru fiziksel yolun 12 tanesi korundu. Önceden etkin karar ve yollar 15/15, cins isimler 208/208, önceden incelenmiş karşı örnekler 4/4. Pozitif hedef dışındaki konumlar 312/312 korundu.

Bu sayımlar daha önce incelenen 313 TRAIN konumuna aittir. Bütün konumların kararları, gerekçeleri ve fiziksel ID dizileri koşu klasöründeki `decisions.jsonl` dosyasındadır.
