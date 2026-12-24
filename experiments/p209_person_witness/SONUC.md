# P209 · Unvan veya meslek tanığı

Ana ölçümde hedef karşılandı. Dört doğru desteğin **4/4** kadarı aynı yollarla korundu. Üç yanlış desteğin **3/3** kadarı çekimsere döndü. Diğer konumlarda kişi kararı ve sıralamayla birleşen sonuç **306/306** kez P208 ile aynı kaldı.

| Ölçüm | Doğru PROPN / 105 | Sahte PROPN / 208 | Çekimser (özel / cins) | Tek doğru fiziksel özel ad yolu |
|---|---:|---:|---:|---:|
| P208 kişi adı bağı | 4 | 3 | 101 / 205 | 1 |
| Yalnız aynı cümle | 2 | 0 | 103 / 208 | 1 |
| Yalnız başka TRAIN belgesi | 2 | 0 | 103 / 208 | 0 |
| Aynı cümle veya başka belge | 4 | 0 | 101 / 208 | 1 |
| Belge kimliği eksik TRAIN tanıkları da dahil | 4 | 0 | 101 / 208 | 1 |
| P208 kişi bağı ve sıralama | 5 | 3 | 100 / 203 | 1 |
| P209 kişi bağı ve P208 sıralaması | 5 | 0 | 100 / 206 | 1 |

## Yedi eski destek

| Hedef ve kaynak cümle | Referans | Aynı cümle | Başka TRAIN belgesi | Belge kimliği eksik | Ana karar | Kalan yol |
|---|---|---|---|---|---|---:|
| Yerel [grupları] · 2.1.810 | NOUN | — | — | — | çekimser | 0 |
| Hedef [aralıkta] · 2.1.3295 | NOUN | — | — | — | çekimser | 0 |
| Türk [gruplarını] · 3.33.7 | NOUN | — | — | — | çekimser | 0 |
| Murat [belgenin] · 3.40.41 | PROPN | — | Öğretmen Murat Karamutlu (IMST:20710000, cümle 20710000_25) | — | özel ad | 2 |
| Fatih [terimi] · 3.101.16 | PROPN | — | Yönetmeni Fatih Altaylı (trmor:3.131, cümle 3.131.1) | Ekonomisti Fatih Birol (BOUN:*, cümle news_1249) | özel ad | 2 |
| Tarık [kalenin] · 3.108.27 | PROPN | Albay Tarık kalenin | — | — | özel ad | 2 |
| Tarık [kaleye] · 3.108.41 | PROPN | Albay Tarık kaleye | — | — | özel ad | 1 |

Her tanık sütunu ilk uygun örneği gösterir. Bütün tanıklar, belge ve cümle kimlikleri, kanonik yollar ve her karşılaştırmanın kararı koşudaki `decisions.jsonl` dosyasındadır.

BOUN TRAIN özgün belge kimliğini sağlamıyor. Bu kaynağın etkisi ek satırda gösterilmiştir. Ana ölçümde yerel tanık veya kimliği bilinen, hedef belgeden ayrı TRAIN belgesi gerekir.

Panel 56 yazım, 313 konum ve 92 TRAIN belgesini içerir. Özel adlar kontrollü olarak küçültülmüş ve kesmeleri kaldırılmıştır. Bulgular P208’de incelenmiş geliştirme örnekleri içindir. P185 üretim kapısı bu ölçümde karar yayımlamaz.
