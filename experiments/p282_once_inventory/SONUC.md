# P282 · İç TRAIN’de “önce”nin adayları ve hedefleri

15 Aralık 2026 · 449 konum (yerel kayıt) · Adaylar (yerel kayıt) · [Sayım ve tekrarlar](summary.json) · [Makbuz](receipt.json)

**“Önce” için 449 konumun tamamında edat adayı var. Edat hedefi sıfır.** P15 ve P21 bu konumların tamamında zarfı hedef gösteriyor. P21’in eğitim dizisinde edat anahtarının bulunduğunu ve olumlu hedef olarak işaretlenmediğini her konum için doğruladım.

| Yazılış | Konum | P15 edat adayı | P15 edat hedefi | P21 edat adayı | P21 edat hedefi | P21 zarf hedefi | Tekrarlar ayrılınca |
|---|---:|---:|---:|---:|---:|---:|---:|
| önce | 410 | 410 | 0 | 410 | 0 | 410 | 405 |
| Önce | 37 | 37 | 0 | 37 | 0 | 37 | 35 |
| ÖNCE | 2 | 2 | 0 | 2 | 0 | 2 | 2 |
| **Toplam** | **449** | **449** | **0** | **449** | **0** | **449** | **442** |

## Hangi veri sayıldı?

P280 taramasındaki (yerel kayıt) 115 konum ile P281 taramasındaki (yerel kayıt) 334 konumun adresleri çakışmıyor. Bu iki listenin tamamını kullandım. Önceki küçük incelemeler bu listelerin içinde. Onları toplamın üzerine eklemedim.

- **131 belge, 438 cümle, 431 farklı bağlam imzası.** Aynı bağlam imzası ve aynı P21 hedef dizinindeki yedi tekrarın beşi 3.217, ikisi 3.304 belgesinde. 11 cümlede iki ayrı “önce” var. Bu 22 konumun her iki hedefini de korudum.
- **442 farklı bağlam ve konum eşleşmesi.** Bu sayımda da P15 ve P21’de edat adayı 442, edat hedefi 0, zarf hedefi 442. İmza eşitliği tam tekrarları yakalıyor. Benzer anlamdaki farklı cümleleri bağımsız kanıt saymak için yeterli değil.
- **Eksik kaynak, eksik P21 eğitim satırı ve karantina sayıları sıfır.** P15’te 449 kayıt da özgün etiketi koruyor. Hepsi P21 belge planında iç TRAIN ve doğrudan sözcük hizasında. On konumda P21 bağlam dizini ile kaynak sözcük sırası ayrılıyor. Eşleştirmede metin birimi ve bağlam imzası da denetlendi.

## Bu bulgu neyi değiştiriyor?

P15’te `önce+Postp+PCAbl` ve `önce+Adverb` iki ayrı aday. P21’deki karşılıkları `["önce","ADP",[],"ADP"]` ve `["önce","ADV",[],"ADV"]`. Küçük harfli yazımın dokuz, diğer iki yazımın on ikişer kanonik adayı var. Aday dosyası (yerel kayıt) her yazılışın listesini içeriyor. Konum kayıtlarındaki (yerel kayıt) aday dizinleri sıfırdan başlıyor. Eğitim aralığının sağ ucu dışarıda.

“Seyahatten önce” ve “önce şehir turları … daha sonra …” (yerel kayıt) örneklerinde işlevi farklı yorumlamıştık. Bu iki işlevi **aynı sözcüğe farklı hedef vererek öğreten bir çift** incelenen 449 konumda bulunmuyor. “Belediye tarafından önce mühürlendiğini” örneğinde ise soldaki “-dan” eylemi yapanı gösteren öbeğin parçası. Buna dayanarak bütün “-dan önce” dizilerini topluca edata çevirmek güvenilir olmaz.

Edat hedefi bulunmadığı için kaynakta edat olarak seçilmiş bir “önce” örneği gösterilemiyor. P15 ve P21 aynı kaynak kararını aktarıyor. Sonuç 449 yanlış etiket anlamına gelmiyor ve modelin edatı hiç seçemeyeceğini göstermiyor. Başka sözcüklerden aktarım ölçülmedi. [P279’daki](../p279_madan_once/SONUC.md) “-madan önce” için açık kalan on tam yol kararı değişmedi.

Bu arşiv artık hedefleri görülmüş geliştirme verisi. Model puanlaması, eğitim, etiket değişikliği veya bağımsız başarı ölçümü yapılmadı. P21 korundu. Kapalı TEST açılmadı.
