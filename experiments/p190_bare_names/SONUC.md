# P190 · Eksiz özel adların kabulü

P185’in 241 reddinden 0 tanesi referanstaki kök ID yoluyla yayımlandı. 4 hedefte kabul öncesi TRAIN kanıtı bulundu. Pilot ölçütü karşılanmadı.

| 23.478 DEV sözcüğü | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P190 | 19522 | 155 | 3 | 3688 | 110 | 2 |

Hedeflerle harf büyüklüğünden bağımsız aynı yazıma sahip 0 yalın cins isim kontrolünün 0 tanesi birebir aynı yazımdadır. Toplam yeni yanlış özel ad kabulü bu kontrollerde 0. Tam hizasız yeni kabul 0. P185’in üç kazanımı ve çoğul sahip vetosu fiziksel ID dizileriyle denetlendi.

| TRAIN kanıtı | CALIB bölümü | Doğru | Uyuşmaz | Belirsiz | Hizasız | Etkin |
|---|---|---:|---:|---:|---:|---|
| Aynı ad | fit | 2 | 0 | 0 | 0 | Hayır |
| Aynı ad | threshold | 0 | 0 | 0 | 0 | Hayır |
| Bitişik sözcük | fit | 1 | 0 | 0 | 0 | Hayır |
| Bitişik sözcük | threshold | 2 | 1 | 0 | 0 | Hayır |

Tam yollar ve açılan fiziksel ID’ler tarihli koşunun decisions.json dosyasındadır. DEV daha önce geliştirmede kullanılmıştır. Rakamlar donmuş referansla eşleşmeyi ölçer.
