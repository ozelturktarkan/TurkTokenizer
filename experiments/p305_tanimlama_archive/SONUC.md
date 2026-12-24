# P305 · “tanımlama” ve “Tanımlama” için bağlam incelemesi

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Kaynak altı örneği de “sen tanımlama” anlamında olumsuz emir olarak etiketlemiş. Dört örnekte adlaşma için güçlü kanıt var. İki kısa satırda da adlaşma daha olası, ancak ikinci bir okuma gerekiyor.** Bu iki satırı dört düzeltme önerisine katmadım.

| TRAIN adresi | Örnek | Karar | Belirleyici bağlam |
|---|---|---|---|
| 1.8.94/14 | canlı bir tanımlama becerisi | Güçlü öneri | Yazarın hangi beceriye sahip olduğu anlatılıyor. |
| 2.1.541/14 | ad alanlarını tanımlama | İkinci okuma | Bir sonraki satırda benzer bir iş olan “güven oluşturma” var. |
| 2.1.1938/3 | Kimin üye olmadığını tanımlama | İkinci okuma | Devamında üye olmayanların nasıl çıkarıldığı açıklanıyor. |
| 2.1.5172/7 | tanımlama bilgileriniz | Güçlü öneri | Silinen öğeler arasında bir terim olarak sıralanıyor. |
| 2.1.5202/0 | Tanımlama bilgilerini nasıl silerim? | Güçlü öneri | Aynı terim bu kez sorunun nesnesi. |
| 3.84.84/6 | bir tanımlama yapıyor | Güçlü öneri | “Bir tanımlama” yapılan işi ve sonucunu adlandırıyor. |

## Kısa satırlardaki belirsizlik

[Desen kayıtları](DESENLER.md) örneğinde nesne iki okumaya da uyuyor. “Ad alanlarını tanımlama” sözü tek başına bir yasak olabilir. Sonraki satırda yine sertifika hiyerarşilerinden söz edilmesi ve “güven oluşturma”nın eylem adı olması, iki işin sıralandığını düşündürüyor.

[Desen kayıtları](DESENLER.md) örneğinde “olmadığını” kendi içinde olumsuz. “Tanımlama”nın kipini belirlemek için devamına bakmak gerekiyor. Sonraki iki cümle üyeliğin hesaplanmasını ve bu işlemin otomatik yapıldığını açıklıyor. İki kayıtta da özgün sayfa düzeni görünmüyor.

Aynı teknik belgedeki [Desen kayıtları](DESENLER.md) hem eylem adı hem ikinci tekil olumsuz emir adayı içeriyor. Kaynağın olumsuz emir verdiği iki satır yukarıdakiler. Geriye kalan 48 örneğin 40’ında eylem adı, sekizinde başka ad çözümlemeleri seçilmiş. Bu karşılaştırma yorumu destekliyor. Tek başına kural koymak için yeterli kanıt sağlamıyor.

## Kök ve ek ayrımı

[Desen kayıtları](DESENLER.md) **tanımla/VERB + VN_MA → NOUN**. P15’teki fiil kökünü koruyor. “Biyometrik tanımlama yazılımı” için BOUN TRAIN de aynı kökü ve eylem adını veriyor. P21’in `tanım/NOUN + MAKE + VN_MA` adayı da aynı yüzeyi üretiyor. Bağlamın en güçlü kanıtı sözcüğün öbek içinde ad olarak kullanılması.

Beş küçük harfli yazılışta dörder P21 adayı var. Büyük harfli tek yazılışta iki özel ad yolu da ekleniyor. İki yazılışta da önerilen yol aday listesinde mevcut. Tam ve iç eğitim sayımlarında bu yolun etiket frekansı sıfır. Altı konum da iç eğitimde. İç değerlendirme, CALIB ve DEV hizalamalarında hedef yazılış için seçim yok. Bu yüzden sonuçtan seçici hata oranı çıkarılamaz.

## Kayıt ve devam

Üç belgedeki altı farklı cümleyi kapsayan bu ajan taslağı hiçbir etiketi değiştirmedi. [D210–D219](DESENLER.md) ile arşiv 25.179 konuma ve 219 karta ulaştı. 184 adresten 166’sı yeni. P21 ve kilit korundu. Deney, eğitim ve kapalı TEST çalıştırılmadı.

P306 için [Desen kayıtları](DESENLER.md) ve [Desen kayıtları](DESENLER.md) kaydını birlikte incelemeyi öneriyorum. Dokuzunda da P21 `NO_NATIVE_PATH` bildirmiş. Bir özellik adının ekiyle tıklanan düğmenin adını karşılaştırabiliriz.
