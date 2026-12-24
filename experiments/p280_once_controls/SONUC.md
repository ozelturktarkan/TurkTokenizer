# P280 · “Önce”nin edat ve zarf kullanımları

15 Aralık 2026 · [İlk okuma](YONTEM.md) · 15 inceleme kartı (yerel kayıt) · [Sayım](summary.json) · [Makbuz](receipt.json)

**İncelediğim 10 ana örnekte kaynak etiketi iki kullanımı ayırmıyor.** Beş cümlede “önce”nin solundaki ad öbeğini zaman veya konum dayanağı olarak okudum. Diğer beşinde “önce” bir sıralamanın ilk adımını gösteriyor. P15 her iki grupta da “önce”yi zarf olarak kaydetmiş. P21 aynı hedefi taşıyor. Her konumda edat adayı da mevcut.

| İlk okuma | Örnek | P15’te zarf | P15’te edat | P21’de edat adayı var |
|---|---|---:|---:|---:|
| Ad tümlecine bağlı edat | E03 · “çarpma işlemi **toplama işleminden önce** gerçekleştirilir” | 5/5 | 0/5 | 5/5 |
| Sıralama zarfı | Z01 · “**önce** modeminizi **sonra** bilgisayarınızı kapatın” | 5/5 | 0/5 | 5/5 |
| Ayrı tutulan sınır örnekleri | S02 · “izin verilenler **listesinden önce gelir**” | 5/5 | 0/5 | 5/5 |

## Ayrımı hangi kanıt destekliyor?

**E03’te** “neyden önce?” sorusunun karşılığı “toplama işleminden”. Kaynak da “işleminden” için `işlem+Noun+A3sg+P3sg+Abl` etiketini veriyor. E grubundaki beş sol tümlecin tamamında P15 etiketi ad ve ayrılma durumu içeriyor. P21 anahtarları da bu beş konumda `CASE_ABL` ile bitiyor. E01 ve E04 yazıdaki yeri, E02, E03 ve E05 olayların göreli zamanını veya işlem sırasını anlatıyor.

**Z01’de** “modeminizi” ve “bilgisayarınızı” aynı fiilin iki nesnesi. “Önce” ile “sonra” kapatma adımlarını sıralıyor. Z grubunun beşinde de “sonra” zarf olarak kayıtlı.

**Büyük harf sonucu açıklamıyor.** “Önce” ile başlayan Z02 ve Z04’ü çıkarınca geriye beş ad tümleci ve üç sıralama örneği kalıyor. Küçük harfli sekiz konumun P21 aday listeleri bire bir aynı. Sekizinde de kayıtlı hedef zarf.

## Aday mı eksik, eğitim hedefi mi değişmiyor?

| Tür | P15 adayı | P21 tam anahtarı | Fiziksel kök |
|---|---|---|---|
| Zarf | `önce+Adverb` | `["önce","ADV",[],"ADV"]` | `ZL:18382` |
| Edat | `önce+Postp+PCAbl` | `["önce","ADP",[],"ADP"]` | `ZL:18384` |

Kaynak kayıtları (yerel kayıt) ve aday arşivi (yerel kayıt) iki ayrı kökü doğruluyor. P15’in edat adayındaki `PCAbl` ayrılma durumuyla kullanım bilgisini taşıyor. [Kaynak eşlemesi](../early/P011/morphology_p11.py) bunu alt tür olarak saklıyor. P21 anahtarında edat türü görünüyor. Küçük harfli biçim için 9, büyük harfli biçim için 12 farklı anahtar var. Büyük harfli biçimin 14 fiziksel yolu bu 12 anahtara karşılık geliyor.

Beş E konumunda ilk yorum ile hedef arasındaki fark **aday eksikliğinden kaynaklanmıyor**. Bunu modelin beş hatası olarak saymadım. Burada eğitim etiketleri ve adaylar incelendi. A3 tahminleri ölçülmedi. P15 ve P21 aynı kaynak kararını aktardığından iki bağımsız doğrulama sağlamıyor.

## Sınır örnekleri ne gösterdi?

- **S01 ve S03** “önce veya sonra” ile tek bir zaman dayanağının iki tarafını sunuyor. S01’de iyelikli adlaşma, S03’te araya giren “daha” var.
- **S02 ve S05** “önce gelmek” ile öncelik belirtiyor. S02’de “listesinden” için P15’te tek çözümleme ve aday arşivinde bununla eşleşen tek anahtar var. Bu komşu için ayrı bir P21 eğitim satırı bulunmuyor. P21 hazırlama kodu (yerel kayıt) tek adaylı örnekleri seçici eğitimine almıyor. “Önce”nin kendi eğitim satırı mevcut.
- **S04** “önce … bağlanmaya **çalıştıktan sonra**” diyor. Burada “önce” zarf, “sonra” ise P15’te `sonra+Postp+PCAbl`, P21’de `["sonra","ADP",[],"ADP"]` olarak kayıtlı. Aynı belgede “sonra” için edat etiketi de kullanılıyor. Bu tek konum “önce”nin bütün kullanımları için kural vermiyor.

## Kapsam ve karar

P279’daki etiketleri biliyordum. Yeni seçimde 2.1 belgesindeki 115 “önce” konumunun yalnız ham bağlamlarını taradım. Seçim kaydı (yerel kayıt) P279’daki 10 konumu, başka 59 “-madan / -meden” konumunu ve iki seçim koşulunu da taşımayan 31 konumu ayırıyor. İlk yorumları (yerel kayıt) yeni hedeflere bakmadan özet değerleriyle kaydettim (yerel kayıt). Sonra 15 konumun etiketlerini, dizinlerini ve adaylarını karşılaştırdım (yerel kayıt).

15 cümlenin bağlam imzaları farklı. E01 ve E04 aynı “adından önce” yapısını, E03 ve E05 “işleminden önce” yapısını paylaşıyor. Z grubunun dördü sıralama yönergeleri. Tek belgedeki bu benzer örneklerden bütün derlem için hata oranı çıkarılamaz.

**E01–E05’i inceleme farkı olarak kaydettim.** Bu ayrımın başka belgelerde de görülüp görülmediğini ve kaynağın hangi tür ölçütünü izlediğini bilmeden yeni eğitim hedefi önermedim. P279’daki 10 zaman örneği açık kalıyor. Eğitim, puanlama veya deney yapılmadı. P21 kilidi, kaynak etiketleri, A1, A2/A3 ve üretim seçimi korundu. Kapalı TEST açılmadı.
