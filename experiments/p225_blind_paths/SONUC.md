# P225 · Kör morfoloji karşılaştırması

Turkish Web Treebank web bölümünden 512 farklı belgede birer cümle. 4972 sözcüğün 3148 tanesinde tam yol fiziksel ID’lere tekil eşlendi.

| Ölçü | Puanlanabilir sözcük | P21 doğru | P185 doğru | Kazanılan | Kaybedilen | Net doğru | P21 yanlış kabul | P185 yanlış kabul | Yeni yanlış | Düzeltilen/geri çekilen yanlış | Net yanlış |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Kök türü ve fiziksel kök ID’si | 3788 | 2872 | 2951 | 105 | 26 | 79 | 259 | 259 | 7 | 7 | 0 |
| Kanonik kök ve sıralı tam ek ID yolu | 3148 | 2379 | 2453 | 96 | 22 | 74 | 258 | 260 | 7 | 5 | 2 |

Net fark P185 eksi P21 olarak sayıldı. Aynı sözcüğün iki sonucu eşlendi. Sözcüğün yalnız bir bölümünde morfoloji kabulü, karşılaştırılabilir referansta tam sözcük hatasıdır.

- Kök için 2.000 eşlenmiş belge örneklemesinde %95 aralık, net doğru sayısında [55, 103], net yanlış kabul sayısında [-7, 8]. Referansı çözülemeyen 1184 sözcükte morfolojiye geçen konumlar P21 için 781, P185 için 797. Bu konumların olası etkisi dahil bütün panelde net yanlış farkının sınırları [-8, 24]. Salt BPE konumları P21 için 1060, P185 için 965.
- Tam yol için 2.000 eşlenmiş belge örneklemesinde %95 aralık, net doğru sayısında [51, 97], net yanlış kabul sayısında [-5, 9]. Referansı çözülemeyen 1824 sözcükte morfolojiye geçen konumlar P21 için 1275, P185 için 1294. Bu konumların olası etkisi dahil bütün panelde net yanlış farkının sınırları [-12, 35]. Salt BPE konumları P21 için 1060, P185 için 965.

Puanlanabilir tam yollarda gözlenen sonuç aşağıdadır.

Ek doğru tam yol ve yanlış kabulü artırmama koşulları birlikte karşılanmadı.

Gözlem birimi kaynak sözcüğüdür. Yanlış kabul sayıları dış referans ve sabit ID eşlemesiyle uyuşmazlıkları gösterir. Bir belgeden bir cümle kullanıldı. Güven aralıkları bu web örneklemindeki belge değişkenliğini yansıtır. Tekil kaynak eşlemesi olmayan sözcükler ve kapsamları tablodan ayrı raporlandı. Başka alanlara ve görülmemiş bütün metinlere sıfır ek hata garantisi çıkarılamaz.

Her geçişin kaynak aralığı, iki kararı ve karşılaştırma durumu pairs.jsonl dosyasındadır.
