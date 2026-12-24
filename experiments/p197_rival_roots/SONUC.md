# P197 · Rakip kök ve normal ek ID’leri

Pilot ölçütü karşılanmadı. P185 model ölçümünün tabanıdır.

| Kol | DEV sözcüğü | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 23478 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P197 | 23478 | 19525 | 156 | 3 | 3684 | 110 | 2 |

| A3 kanıtı | Değişen öneri | Doğru kök | Doğru tam yol | Doğru aday ID dizisi | Yeni doğru kabul | Yeni yanlış kabul |
|---|---:|---:|---:|---:|---:|---:|
| TRAIN komşu bağlamı | 27 | 26 | 12 | 12 | 3 | 1 |
| Sıfat-fiil bağı | 2 | 2 | 2 | 2 | 0 | 0 |
| İkisi birlikte | 0 | 0 | 0 | 0 | 0 | 0 |

| P196 hedefi | Kök doğru | Tam yol doğru | Fiziksel yol doğru | A2 kabulü | Karar |
|---|---|---|---|---|---|
| varanlar | evet | evet | evet | hayır | P197_no_fit_examples |
| doğanlar | evet | evet | evet | hayır | P197_no_fit_examples |

Tam yol ve yayım kontrolleri 261/261. Önceki P185 korumaları 4/4. DEV genelinde kaybedilen doğru seçim 1.
Özel ad okuması bulunan DEV birimleri 3651. Ek Tarkan ve Hakan kontrolleri 4/4.

| Kol | Morfolojik tek parça -ı | Morfolojik tek parça -i |
|---|---:|---:|
| P185 | 978 | 946 |
| P197 | 978 | 946 |

Sözlük 345127 fiziksel ID içeriyor. Ek sayıları yayımlanan parça adedidir.

| A2 kanalı | Uyum (doğru / yanlış / belirsiz) | Ayrı eşik (doğru / yanlış / belirsiz) | Eşiği geçen belge | Durum |
|---|---|---|---:|---|
| train_context/one_id_path | 12 / 7 / 0 | 4 / 1 / 0 | 2 | open |
| train_context/many_id_paths | 0 / 0 / 0 | 0 / 0 / 0 | 0 | no_fit_examples |
| participle/one_id_path | 0 / 0 / 0 | 0 / 0 / 0 | 0 | no_fit_examples |
| participle/many_id_paths | 0 / 0 / 0 | 0 / 0 / 0 | 0 | no_fit_examples |
| both/one_id_path | 0 / 0 / 0 | 0 / 0 / 0 | 0 | no_fit_examples |
| both/many_id_paths | 0 / 0 / 0 | 0 / 0 / 0 | 0 | no_fit_examples |

no_fit_examples uyum örneği bulunmadığını, unsafe_fit güvenli sınır çıkmadığını, held_conflict ayrı belgelerde hata görüldüğünü, insufficient_held_documents ayrı belge desteğinin yetersiz kaldığını gösterir.

Bu koşu daha önce kullanılan DEV üzerinde seçiciyi ölçer. Küçük modelin öğrenme karşılaştırması sonraki aşamadır.
