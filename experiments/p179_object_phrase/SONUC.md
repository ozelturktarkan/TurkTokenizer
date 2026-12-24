# P179 · Tarif cümlelerinde nesnenin kapsamı

**Hedef ID yayımlandı · değişen örneklerde doğrudan CALIB desteği eksik**

| İncelenen hedef | Beklenen ek ID | P21 | P178 | P179 |
|---|---:|---|---|---|
| mercimeği · 3.228.16/12 | 223449 | iyelik / BPE | iyelik / BPE | belirtme / 223449 |
| suyu · 3.228.12/106 | 224952 | belirtme / 223463 | iyelik / BPE | iyelik / BPE |

Tavuk suyu için bağlamsal inceleme iyelik, özgün kaynak etiketi belirtmedir. Aşağıdaki toplu ölçüm özgün etiketleri kullanır.

| Tekrar kullanılan DEV | P21 | P178 | P179 |
|---|---:|---:|---:|
| Doğru A3 tam yolu | 512 | 420 | 421 |
| Doğru yol ve ek ID kabulü | 408 | 308 | 309 |
| Tüm yanlış kabuller | 174 | 176 | 176 |
| Referansı belirsiz kabuller | 3 | 3 | 3 |

P178’e göre 1 doğru ID kabulü eklendi, 0 kaybedildi. 0 yeni yanlış kabul oluştu, 0 yanlış kabul kalktı. 77 kaydın bağlamsal incelemesinde önceden doğru olan 0 ek işlevi bozuldu.

| CALIB belge rolü | Puanı değişen | Etiketli ve kabule uygun değişim | Tamlama |
|---|---:|---:|---:|
| fit | 0 | 0 | 0 |
| threshold | 0 | 0 | 0 |

Kuralın etkinleştiği örnekler için doğrudan CALIB desteği eksik. Bu iki DEV hedefindeki kararlar genelleme ölçümü sağlamaz.

104 tarihsel hedef P21 geçişinde. A2 eşiği 0.9352612494552034.

77 hedef, kaynak ve inceleme ayrımı, değişen kararlar ve A3 puanları comparisons.json dosyasında.
