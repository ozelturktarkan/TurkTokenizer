# P582 · İlk sırayı paylaşan morfolojik adaylar

**BASLAT.cmd** dosyasına çift tıklayın. Dar ve geniş kol tek koşuda aynı P581 koşul ve yüklem seçimlerinden başlar. Deney yerel CPU üzerinde çalışır. Eğitim, kalibrasyon, kapalı TEST ve yayına aktarım yoktur.

## Dört grup

İlk fark P581 tabanı ile kayıtlı kaynak çözümlemesi arasındadır. Gruplama yalnız ölçümde kullanılır.

| İlk fark | Konum |
|---|---:|
| Kök | 59 |
| Kök türü | 56 |
| Ek zinciri | 53 |
| Son tür | 10 |
| Toplam | 178 |

Hedeflerin 59'u DEV'de, 119'u P225'tedir. 173 konumda kaynak adayının tek ve farklı token dizisi, iki konumda mevcut seçimle ortak dizi, üç konumda birden çok fiziksel yolu var. İki “şimdi” konumu 173'ün içinde ve P578'in bitişik tekrar korumasında. 178 hedefin tamamı raporlanır. Ortak dizi, çoklu yol ve bitişik tekrar nedeniyle bu yedi konumda kaynak adayına geçiş beklenmez.

## Karar ve sınırlar

1. P21 kilidi ile P578 ve P581 kayıtları doğrulanır. 2.497 cümlenin 23.708 kabul birimindeki 73.014 kanonik aday kayıtlı yollardan okunur. P581 seçimi komşular için sabit tutulur.
2. P578'de 13.374 konumda birden çok aday en yüksek puanı paylaşır. 33 bitişik tekrar ve 23 önceki seçim sabittir. Kalan 13.318 konumun 12.237'si P581'de doğru, 250'si yanlış ve 831'i belirsizdir. Kararlar tüm bu bağlamlara uygulanır. Kaynak, adres, önceki doğruluk ve hedef listesi seçimde kullanılmaz.
3. P578 puanları P581 komşularıyla yeniden kontrol edilir. Bir adayın önceki puanı değişirse seçim ertelenir. Eşit liderlerin kökü, türü, ek zinciri, kişi ve hâl uyumu, komşu adlar ve eylem bağlantıları incelenir. Aday sırası ve sıklık eşitliği bozmaz.
4. **Dar kol** tek bir alternatif güçlü destek aldığında ve başka bir alternatif destek almadığında değişim önerir. **Geniş kol** daha zayıf destekle de tek başına öne çıkan alternatifi deneyebilir. En güçlü ek kanıt eşitse iki kol da erteler. Tekil ve tabanın yollarından farklı bir fiziksel dizi olmadan değişim yapılmaz. İki kol da özgün metne geri çözülmelidir.
5. Karar izleri kaydedildikten sonra kaynak ve gruplar açılır. 28.450 konumda eski seçimler, token kimlikleri ve kaynak uyumu karşılaştırılır. Hedef dışı değişimler, farklı bir yanlışa geçişler ve belirsiz kayıtlardaki değişimler ayrıca sayılır. Bir koldaki kayıp veya riskli değişim raporda inceleme gerektirir. Tamamlanma durumu yalnız koşunun bittiğini gösterir.

## Koruma ve yorum

Başlangıçta 22.078 doğru, 331 yanlış kabul, 4.634 BPE, 1.297 belirsiz ve 110 ayrık konum bulunur. 27 engel, 489 tarihsel eşleşme (484 doğru ve beş BPE), önceki 57 kazanım, son sekiz kazanım, önlenen iki kayıp ve “insan kaynakları” ayrıca izlenir. Kalan 153 yanlış kabulün 46'sında kaynak adayı geride, ikisinde önceki ortak kimlikli okumalar, yedisinde eski alternatifler ve 98'inde aday eksikliği vardır. Koruma grupları örtüşür. Kolların kazanımları toplanmaz. DEV ve P225 geliştirme verisidir. Örnekler kural tasarımında görülmüştür.

## Kayıtlar

- `status.json` durum, `SONUC.md` özet, `runs/<koşu>/run.log` günlüktür. Koşu klasöründe `sonuclar.json` ölçümleri, `receipt.json` 26 çıktının dosya özetlerini içerir.
- `gruplar.tsv`, `inceleme_178.tsv` ve `adaylar_178.tsv.gz` grup, konum ve aday düzeylerini gösterir. `tek_farkli_173.tsv`, `ortak_2.tsv` ve `cok_yollu_3.tsv` fiziksel ayrımı gösterir. `lock` sütunu korunan eski kararları belirtir.
- `esitlikler.tsv.gz` tüm eşitlikleri, `kararlar.tsv.gz` tüm konumları, `degisimler.tsv` ve `kayiplar.tsv` en az bir kolda yapılan değişimleri ve kayıpları içerir. `kosul` P581 tabanı, `dar` ve `genis` P582 kollarıdır.
- Kesintide aynı başlatıcı kapatılmış izleri doğrulayıp ölçüme devam eder. Makbuzu bulunan koşu yeniden hesaplanmaz.
