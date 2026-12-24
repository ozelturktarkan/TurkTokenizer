# P224 · Çekimli yer ve kurum başları

Pilot ölçütü **geçti**. İki ana hedefte kapanan eski kişi bağı **2/2**. P223 ile aynı doğru fiziksel ID’yi veren kabul **9/9**.

| TRAIN örneği | P223 kişi tanığı | P224 kişi bağı | Tanınan baş | P185 → P224 (yol ve ID) |
|---|---|---|---|---|
| Sağlık Bakanı Adnan Menderes Üniversitesine bu kadroları vermediği takdirde, bana göre, üç ay sonra halkımıza hizmet etmeyecek duruma düşecek. | bitişik ön ad: Adnan | kapalı | Üniversitesine | BPE [85, 276, 456, 404] → BPE [85, 276, 456, 404] |
| Yine, ünlü bir Kürt sanatçı Mem Ararat’ın 4 Aralıkta Ankara’nın Keçiören ilçesinde, Neşet Ertaş Kültür Merkezi’nde yapacağı konser Kürtçe müzik yapacağı gerekçesiyle iptal edildi ve açıkçası bu, Kürt diline, Kürtlere yönelik düşmanlık Türkiye’nin her yerinde yaygınlaşmaya devam ediyor. | bitişik ön ad: Neşet | kapalı | Kültür Merkezi’nde | BPE [686, 1373] → BPE [686, 1373] |
| Mimar Sinan Köprüsü’nün ayaklarını, o kısmı da tahkim edeceğiz. | bitişik unvan | kapalı | Köprüsü’nün | MORPH [177641] → MORPH [177641] |
| a) Mimar Sinan Güzel Sanatlar Üniversitesi 2012 Yılı Merkezî Yönetim Bütçesi | bitişik unvan | kapalı | Güzel Sanatlar Üniversitesi | MORPH [177641] → MORPH [177641] |

İki ek yer/kurum örneğinde kapanan bağ **2/2**. Bu dört soyadı konumunda P223 dış belge oyu uygulanmaz. Burada ölçülen kazanım, yanlış bağlam tanığının elenmesidir.

| Kişi | P223 ID | P224 ID | P224 kabulü |
|---|---:|---:|---|
| Serdaroğlu | [176172] | [176172] | MORPH |
| Çakmakoğlu | [122545] | [122545] | MORPH |
| Canalioğlu | [118004] | [118004] | MORPH |
| Kadıoğlu | [145966] | [145966] | MORPH |
| Behramoğlu | [112778] | [112778] | MORPH |
| Çavuşoğlu | [122806] | [122806] | MORPH |
| Tabanlıoğlu | [181929] | [181929] | MORPH |
| Babaoğlu | [110459] | [110459] | MORPH |
| Eroğlu | [129760] | [129760] | MORPH |

Tabanlıoğlu Mimarlık için kişi denetimi olmadan MORPH, P223 ile BPE [1238, 728, 294, 865], P224 ile BPE [1238, 728, 294, 865]. Diğer yer/kurum kontrollerinde aynı BPE ID’lerini koruyan **33/33**.

Bu sonuç, geliştirme sırasında görülmüş TRAIN cümlelerinde ölçüldü. Cümle konumları, A2 puanları ve tekil kararlar decisions.jsonl dosyasındadır.
