# P206 · Kişi adı ve cins isim

Üç hedefte doğru özel ad ID’si 0/3. Koruma ölçütü geçti.

| Kişi bağlamı | P185 ID | Kuralın önerdiği ID* | P206 çıktı ID | Beklenen |
|---|---:|---:|---:|---:|
| Deniz | [173286] | 336762 | [173286] | 336762 |
| İlham | [10043] | 199750 | [10043] | 199750 |
| Kaya | [17242] | 302321 | [17242] | 302321 |

*Öneri sütunu bütün bağlam kuralları açıkken alınan tanıdır. Yayımlanan fiziksel ID için P206 sütunu kullanılır.

Cins isimler 10/10, görev, kurum ve başlık kontrolleri 9/9, P185’in üç kazanımı ve bir vetosu 4/4 korundu.

| DEV | Doğru kabul | Referansla uyuşmayan | Belirsiz | BPE |
|---|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 |
| P206 | 19522 | 155 | 3 | 3688 |

DEV’de değişen konum 0, kaybedilen doğru kabul 0, yeni yanlış, belirsiz veya hizasız yayın 0. CALIB’de 0 müdahalenin 0 tanesi kabul veya tam referans denetimini geçemedi.

| Kural | TRAIN fit (doğru/toplam, belge) | TRAIN eşik (doğru/toplam, belge) | Açık |
|---|---:|---:|---|
| title/given | 0/12, 9 | 0/13, 10 | hayır |
| title/surname | 0/14, 9 | 0/11, 9 | hayır |
| action/given | 0/2, 1 | 0/0, 0 | hayır |
| action/surname | 0/0, 0 | 0/0, 0 | hayır |
| speech/given | 0/1, 1 | 0/4, 4 | hayır |
| speech/surname | 0/1, 1 | 0/1, 1 | hayır |

Bütün odak cümleleri, tartışmalı referanslar ve iki kolun fiziksel ID’leri `focus.json` içindedir. Bu hedefler ve DEV daha önce geliştirmede kullanıldı.
