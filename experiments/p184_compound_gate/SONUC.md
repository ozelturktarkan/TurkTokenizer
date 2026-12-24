# P184 · Tamlama kanıtıyla A2 kabulü

P181D’nin sabit A3 yolu ile destekli 118 iyelik adayından **3** tanesi beklenen fiziksel ek ID’siyle yayımlandı. 53 şüpheli yolun **0** tanesi açıldı.

| P183 bağlamsal incelemesi | Kayıt | Kapı öncesi kanıt | A2 kabulü |
|---|---:|---:|---:|
| Destekli iyelik | 118 | 3 | 3 |
| Şüpheli tam yol | 53 | 0 | 0 |
| Tam yol açık | 25 | 0 | 0 |
| Destekli belirtme | 18 | 0 | 0 |

Şüpheli iyelikte 0/46, şüpheli belirtmede 0/7 kabul.
Bu 214 konumun özgün referansı P181D’nin seçtiği yolla eşleşir. Şüpheli bir yol açılırsa resmi sayımda doğru kabul olarak görünür. P183 sütunları ajanın bağlamsal okumasını kullanır.

| Tüm DEV | Sözcük | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji¹ |
|---|---:|---:|---:|---:|---:|---:|---:|
| P181D | 23478 | 19519 | 155 | 3 | 3691 | 110 | 2 |
| P184 | 23478 | 19522 | 156 | 3 | 3687 | 110 | 2 |
| Fark | 0 | 3 | 1 | 0 | -4 | 0 | 0 |

¹ Bölünmüş sözcüklerin içinde sayılır.

| Önceki ret / kanıt | CALIB doğru | Uyuşmaz | Belirsiz | Hizasız | Etkin | DEV biriminde ham kanıt |
|---|---:|---:|---:|---:|---|---:|
| P180_BPE/linked_pair | 4 | 0 | 0 | 0 | Evet | 4 |
| P180_BPE/genitive_at_end | 0 | 0 | 0 | 0 | Hayır | 0 |
| P180_BPE/compound_roles_at_end | 0 | 0 | 0 | 0 | Hayır | 0 |
| P181_PATH_VETO/linked_pair | 0 | 0 | 0 | 0 | Hayır | 0 |
| P181_PATH_VETO/genitive_at_end | 0 | 0 | 0 | 0 | Hayır | 0 |
| P181_PATH_VETO/compound_roles_at_end | 0 | 0 | 0 | 0 | Hayır | 0 |

Pilot ölçütü **karşılanmadı**. En az bir destekli iyelik kazanımı, tüm DEV’de doğru kabul artışı, şüpheli veya açık yollarda sıfır açılış ve uyuşmaz, belirsiz veya kısmi kabulde sıfır artış arandı.
Canlı giriş ve geri çözüm 215 ayrı cümle-konum çiftinde denetlendi. Bu ölçüm tekrar kullanılan DEV üzerindedir. P21 üretim seçimi sürüyor.
