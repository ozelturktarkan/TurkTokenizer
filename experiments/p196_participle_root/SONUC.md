# P196 · Sıfat-fiil kökü ve tam yol kabulü

İki hedef ve gerileme ölçütü karşılanmadı.

| Hedef | Kök doğru | Kanonik tam yol doğru | Fiziksel aday ID’leri doğru | A2 doğru yolu yayımladı | Gerekçe |
|---|---|---|---|---|---|
| varanlar | evet | evet | evet | hayır | P196_no_fit_examples |
| doğanlar | evet | evet | evet | hayır | P196_no_fit_examples |

**varanlar** · Onların havadaki hareketlerini takip ediyor , yöneldikleri tarafı hızlı bir biçimde algılayıp o yöne doğru koşuyordu , Leşin yanına önce varanlar en iyi ve en besleyici parçaları da almış oluyordu .
- P185 seçimi `["varan","NOUN",[["NUMBER_PL","-"]],"NOUN"]`
- P196 seçimi `["var","VERB",[["PART_AN","ADJ"],["ZERO_NOUN","NOUN"],["NUMBER_PL","-"]],"NOUN"]`
- Referans `["var","VERB",[["PART_AN","ADJ"],["ZERO_NOUN","NOUN"],["NUMBER_PL","-"]],"NOUN"]`
- Seçili fiziksel yol [67848, 223171, 222970], yayımlanan ID’ler [399, 268, 279].

**doğanlar** · Şimdi 1975'in ikinci yarısı ve 1976 yıllarında doğanlar için çok önemli bir dönem başlıyor .
- P185 seçimi `["doğan","NOUN",[["NUMBER_PL","-"]],"NOUN"]`
- P196 seçimi `["doğ","VERB",[["PART_AN","ADJ"],["ZERO_NOUN","NOUN"],["NUMBER_PL","-"]],"NOUN"]`
- Referans `["doğ","VERB",[["PART_AN","ADJ"],["ZERO_NOUN","NOUN"],["NUMBER_PL","-"]],"NOUN"]`
- Seçili fiziksel yol [193036, 223171, 222970], yayımlanan ID’ler [2061, 279].

Eski 261 doğru seçimin 261 tanesi tam yol, fiziksel ID, yayımlanan ID ve kapı kararıyla korundu. P185’in üç kazanım ve veto denetimi 4/4.

| Sürüm | DEV sözcüğü | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |
|---|---:|---:|---:|---:|---:|---:|---:|
| P185 | 23478 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P196 | 23478 | 19522 | 155 | 3 | 3688 | 110 | 2 |

DEV’de 2 A3 değişimi, 2 tam yol düzeltmesi, 0 tam yol kaybı.

## A2 için tam yol tanıkları

| Bağlam / zincir / rekabet | Uyum doğru / yanlış / belirsiz | Ayrı eşik doğru / yanlış / belirsiz | Eşiği geçen belge | Etkin eşik | Durum |
|---|---|---|---:|---|---|
| dative/adj_zero_plural/single | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |
| dative/adj_zero_plural/competing | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |
| dative/noun_plural/single | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |
| dative/noun_plural/competing | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |
| dated_locative/adj_zero_plural/single | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |
| dated_locative/adj_zero_plural/competing | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |
| dated_locative/noun_plural/single | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |
| dated_locative/noun_plural/competing | 0 / 0 / 0 | 0 / 0 / 0 | 0 | kapalı | no_fit_examples |

no_fit_examples uyum örneği bulunmadığını, no_safe_fit_cut güvenli uyum eşiği çıkmadığını, insufficient_held_documents ayrı belgelerde yeterli tanık olmadığını, held_conflict ayrı belgelerde yanlış veya belirsiz bir tam yolun eşiği geçtiğini belirtir. below_cut seçili yolun etkin eşiğin altında kaldığını gösterir.

Tam DEV geliştirmede kullanılmıştır. targets.json iki hedefin rakip yollarını, puanlarını ve fiziksel ID’lerini içerir.
