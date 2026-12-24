# P265 · İlk notlar ve eğitimdeki karşılıkları

[Sonuç](SONUC.md) · Etiketsiz okuma (yerel kayıt) · P15 ve P21 kayıtları (yerel kayıt) · Tam anahtarlar (yerel kayıt) · [Karşılaştırma verisi](karsilastirma.json)

## 18 doğal çift

Tüm çiftlerde yazılış, kanonik aday kümesi ve A3’ün öğrendiği hedef anahtarı iki tarafta aynı. A fiilden adlaşma ve ayrılma, N doğrudan ad ve ayrılma, Z zarf-fiil. İlk yorumdaki AD, A ve N yollarının ortak işlevini gösterir. T+ açık zaman, T0 örtük zaman, K kalıp ve B kararsız okuma. Aynı konum birden fazla çiftte yer alır. Bir çiftin iki tarafında farklı işlev bulunması, iki farklı doğru etiket gerektirdiğini tek başına göstermez.

| Çift | Yazılış | Sol | Sağ | Belge | Ortak hedef | İlk not |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | görüşmeden | B01 · AD | B05 · Z | Farklı | N | Belirli bir görüşme ve henüz yapılmaması ayrılmayı engelleyen görüşme. Koşul ve sıra iç içe. N ile A açık. |
| C02 | görüşmeden | B02 · AD | B05 · Z | Farklı | N | İmza öncesi yapılmış görüşme ve ayrılışın koşulu. B01 ile B02 aynı belgeden. |
| C03 | görüşmeden | B01 · AD | B03 · K | Farklı | N | Gerçekleşmiş olay ve “yapamamak” kalıbı. İkincisini otomatik zarf-fiil sayma. |
| C04 | görüşmeden | B01 · AD | B04 · B | Farklı | N | “Bu” ilkinde gönderimi açıklaştırıyor. İkincisi gerçekleşmeden sonuç alma ile görüşmenin sonucunu sorma arasında açık. |
| C05 | uygulamadan | B06 · Z | B07 · AD | Aynı | A | Aynı iki adayla iki ayrı işlev. İkincide yazılımı karşılayan doğrudan ad yolu ayrıca eksik. Aynı belge. |
| C06 | dönüştürmeden | B08 · T+ | B10 · AD | Aynı | A | Dönüşüm öncesinde kapatma ile verinin dönüşümden etkilenmemesi. Aynı belge. |
| C07 | dönüştürmeden | B09 · T+ | B10 · AD | Aynı | A | Yedekleme sırası ile etkilenmenin kaynağı. Aynı belge. |
| C08 | çalışmadan | B12 · AD | B13 · T+ | Farklı | A | Süresi verilmiş olay ve deneme öncesindeki eylem. “Çalışma” kökü açık. |
| C09 | çalışmadan | B12 · AD | B14 · T+ | Farklı | A | Bir çalışma olayı ile eşitlemeyi denemenin zaman sınırı. |
| C10 | sıralamadan | B15 · T+ | B16 · AD | Aynı | A | Verileri sıralamadan önce yapılacak iş ile sıralama türleri arasında geçiş. Aynı belge. |
| C11 | oynamadan | B17 · T+ | B18 · AD | Farklı | A | Oyuna devamdan önce ve yer hareketi nedeniyle. Kök aynı olsa da anlamlar uzak. |
| C12 | kaydetmeden | B23 · Z | B24 · T+ | Aynı | A | Nesne iki tarafta var. Kaydetmeksizin kapatma ve kayıt öncesi denetim ayrı. Aynı belge. |
| C13 | tamamlanmadan | B25 · B | B26 · T0 | Farklı | A | Bitmeme ve bitişten önce olma iç içe. İkincide “henüz” zaman okumasını güçlendiriyor. |
| C14 | söylemeden | B27 · Z | B28 · K | Farklı | A | Olumsuz emirle koşul ve söz söyleme kalıbı. |
| C15 | söylemeden | B28 · K | B30 · Z | Farklı | A | Bir sözü dile getiren kalıp ile söz söylemeksizin gerçekleşen eylem. |
| C16 | söylemeden | B29 · K | B30 · Z | Farklı | A | B28’deki kalıbın aynı belgedeki diğer kullanımı. |
| C17 | açıklamadan | B33 · AD | B35 · Z | Farklı | A | Listenin bir parçası olan açıklama ile ayrılırken açıklama yapmama. Ortak kök adaylı ek grup. |
| C18 | açıklamadan | B34 · AD | B35 · Z | Farklı | A | Önceden yapılmış açıklama ve yapılmayan açıklama. Ortak kök adaylı ek grup. |

## 35 konumun denetimi

İlk işlev Z ise beklenen aile Z, AD ise A veya N. “Ortak” yalnız işlev yakınlığıdır. “İncele” bir okuma uyuşmazlığıdır. “Açık” satırları iki gruba da eklenmedi. “N yok” satırında ad işlevi örtüşse bile doğrudan ad kökü eksik. P15 sıra numarası arşivdeki source_line alanı, P21 dizini sıfırdan başlayan eğitim örneği sırasıdır.

| No | Biçim | İlk okuma | P15 sıra | P21 dizini | Hedef | İşlev | Ek not |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B01 | görüşmeden | AD | 262733 | 121335 | N | Ortak | N veya A açık |
| B02 | görüşmeden | AD | 262817 | 121369 | N | Ortak | N veya A açık |
| B03 | görüşmeden | K | 429789 | 174787 | N | Açık | — |
| B04 | görüşmeden | B | 443538 | 178600 | N | Açık | — |
| B05 | görüşmeden | Z | 494421 | 196671 | N | İncele | Ön koşul ve zaman |
| B06 | uygulamadan | Z | 153907 | 72136 | A | İncele | — |
| B07 | uygulamadan | AD | 212107 | 105043 | A | Ortak | N yok |
| B08 | dönüştürmeden | T+ | 119593 | 52719 | A | Açık | — |
| B09 | dönüştürmeden | T+ | 156295 | 73441 | A | Açık | — |
| B10 | dönüştürmeden | AD | 163410 | 77471 | A | Ortak | — |
| B11 | dönüştürmeden | AD | 163766 | 77667 | A | Ortak | B10 tekrarı |
| B12 | çalışmadan | AD | 96743 | 43204 | A | Ortak | N veya A açık |
| B13 | çalışmadan | T+ | 127919 | 57376 | A | Açık | — |
| B14 | çalışmadan | T+ | 144909 | 67012 | A | Açık | — |
| B15 | sıralamadan | T+ | 169727 | 81027 | A | Açık | — |
| B16 | sıralamadan | AD | 182398 | 88052 | A | Ortak | — |
| B17 | oynamadan | T+ | 184013 | 88939 | A | Açık | — |
| B18 | oynamadan | AD | 249061 | 116757 | A | Ortak | — |
| B19 | gelişmeden | AD | 369888 | 153726 | A | Ortak | — |
| B20 | gelişmeden | AD | 372835 | 155136 | A | Ortak | — |
| B21 | eşitlemeden | AD | 128702 | 57840 | A | Ortak | — |
| B22 | eşitlemeden | AD | 147116 | 68230 | A | Ortak | — |
| B23 | kaydetmeden | Z | 140910 | 64644 | A | İncele | — |
| B24 | kaydetmeden | T+ | 187495 | 90831 | A | Açık | — |
| B25 | tamamlanmadan | B | 116324 | 50850 | A | Açık | — |
| B26 | tamamlanmadan | T0 | 251437 | 117824 | A | Açık | — |
| B27 | söylemeden | Z | 91397 | 40157 | A | İncele | Ön koşul ve zaman |
| B28 | söylemeden | K | 369547 | 153546 | A | Açık | — |
| B29 | söylemeden | K | 369860 | 153710 | A | Açık | — |
| B30 | söylemeden | Z | 458997 | 183265 | A | İncele | — |
| B31 | düşmeden | T0 | 479970 | 189970 | A | Açık | — |
| B32 | düşmeden | T0 | 481131 | 190542 | A | Açık | B31 tekrarı |
| B33 | açıklamadan | AD | 141618 | 65065 | A | Ortak | N veya A açık, Ek grup |
| B34 | açıklamadan | AD | 236119 | 113294 | A | Ortak | N veya A açık, Ek grup |
| B35 | açıklamadan | Z | 292855 | 130705 | A | İncele | Ek grup |

## Tam hedef ve aday sayıları

Her yolun kökü, türü, çatı bilgisi ve olayları tam anahtarda saklı. Adaylar (yerel kayıt) dosyasında her yazılış için tüm anahtarlar ve kökü, türü, önceki ek dizisi aynı olan Z/A çiftleri ayrı kayıtlı. N bu çiftlere katılmaz. P15 ve P21 aday kümeleri birebir aynı olmak zorunda değildir.

| Yazılış | Konum | Belge | Aday | Z/A çifti | İç eğitim hedefi |
| --- | --- | --- | --- | --- | --- |
| görüşmeden | 5 | 4 | 5 | 2 | `["görüşme","NOUN",[["CASE_ABL","-"]],"NOUN"]` |
| uygulamadan | 2 | 1 | 2 | 1 | `["uygula","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| dönüştürmeden | 4 | 1 | 2 | 1 | `["dönüş","VERB",[["VOICE_CAUS","VERB"],["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| çalışmadan | 3 | 2 | 3 | 1 | `["çalış","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| sıralamadan | 2 | 1 | 4 | 2 | `["sırala","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| oynamadan | 2 | 2 | 2 | 1 | `["oyna","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| gelişmeden | 2 | 2 | 2 | 1 | `["geliş","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| eşitlemeden | 2 | 1 | 4 | 2 | `["eşitle","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| kaydetmeden | 2 | 1 | 2 | 1 | `["kaydet","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| tamamlanmadan | 2 | 2 | 6 | 3 | `["tamamla","VERB",[["VOICE_PASS","VERB"],["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| söylemeden | 4 | 3 | 2 | 1 | `["söyle","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| düşmeden | 2 | 1 | 2 | 1 | `["düş","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
| açıklamadan | 3 | 3 | 9 | 4 | `["açıkla","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` |
