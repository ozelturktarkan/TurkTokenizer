# P536 · Aday, bağlam ve seçim

## Başlangıç

P535’in kullanıcı tarafından tamamlanan taramasının [onarılan raporu](../p535_aday_yolu_ve_baglam/SONUC.md) ve inceleme listesi (yerel kayıt) sabit girdilerdir. 227 farklı yazımın 363 konumunda kaynak yolu P21’de var ve izinli. Bunların 166’sı K02.2, 197’si K04.2 içindedir. P535’in 44 açık konumu bu sayıların içindedir.

| Önceki durum | Konum | Tek başına koşul | Sınanacak bağlam |
|---|---:|---|---|
| Önceki seçim havuzunda | 37 | eski36 | Türetilmiş biçimle yarışan doğrudan ad çekimleri, tamlayan ve iyelik |
| Yalnız inceleme düzeyinde | 93 | incele36 | 90 hâl, iki sıfat ve bir eksiz ad için bağımsız sağ bağ kanıtı |
| K02.2 önerileri dışında | 139 | ad36 | Eksiz ad, niteleyici, zarf, zamir ve fiil okumaları |
| K04.2 önerileri dışında | 94 | iyelik36 | İyelikli baş, belirtme, zamir ve kesmeli özel ad okumaları |

## Karar sırası

1. Aynı P21 kilidi, P501 gözlemleri ve P508 önbelleğiyle önceki kayıtlar cümle sırasına göre yeniden üretilir. Bir fark bulunursa koşu durur.
2. İki dalda 5.828 konumun tamamına aynı işlem uygulanır. İzinli tam aday anahtarları içinde önceki seçimle yarışan yollar değerlendirilir. Her rakip kendi öneri geçmişinden bir gruba girer. Bir adreste farklı gruptan rakipler bulunabilir. Kaynak yolunun grubu ölçüm sırasında belirlenir. Seçiciye adres listesi, kaynak işareti ve koruma bilgisi verilmez.
3. Kökün farklı ad çekimleri, tamlamanın sağ başı, eylem türü, çatı ve kişi uyumu araştırılır. Örneğin “incelikle” için doğrudan ad ile sıfattan türetim aynı dış çekimle karşılaştırılır. “Görevi çalıştırması” benzeri yapılarda nesne olasılığı için etkin çatı ve iyelikli fiilimsi aranır. Sağ pencere en çok üç bitişik sözcüktür. Öbek dışına ve noktalama ötesine geçilmez.
4. Düzey 0 inceleme için kaydedilir. Düzey 1 geniş, düzey 2 dar seçime de girebilir. P535’in olumlu kanıtı en az aynı düzeydeyse yeni rakip incelemede kalır. En yüksek düzeyde farklı yollar eşitse veya geçerli rakip yoksa P535 seçimi korunur. Yalnız mevcut kanonik aday seçilebilir.
5. Dört tekil koşul, `dar36` ve `ek36` aynı kararlardan ölçülür. Temel `ek35`, önceki karşılaştırma `ek34` olur. Sekiz koşulun ölçümleri tarama kapandıktan sonra oluşturulur. 363 adresin her biri için öneri dışında kalma, yalnız inceleme, seçimde elenme ve eşleşme ayrılır.

## Koruma ve denetimler

- 27.512 cümlede 295.907 uygun TRAIN konumu izlenir. Dört ana dal 11.613 konum, dış karşılaştırma 284.294 konumdur.
- İki etkin dalda 5.447 eski eşleşme, 363 açık ve 18 puan dışı aday eksiği vardır. Diğer iki dalda 1.437 eşleşme sabit kalır. Toplam koruma 6.884’tür. Önceki 28 kazanım ayrı gösterilir.
- Toplam eşleşme, 6.884’e kazanımlar eklenip kayıplar çıkarılarak ayrıca doğrulanır. Koruma listesindeki adresler kararları dondurmak için kullanılmaz. Kayıplar, başka yanlışa geçiş ve puan dışı değişimler ayrı raporlanır.
- 100 çelişki tüm koşullarda aynı adreslerde kalmalıdır. Önceki tabloyla yalnız iki ortak referans sütunu karşılaştırılır. Eksik sütun, farklı adres ve farklı yol yapay sınamalarla denetlenir. Önceki 373 açık, kişi, zarf, etiket ve kaynak incelemeleri ayrı izlenir.
- Eşleşme kayıtlı kaynak yoluna göredir. Çok anlamlı örneklerde kaynak yorumu tartışmalı olabilir. Tekrarlı TRAIN denetimi bağımsız doğruluğu veya görülmemiş sözcüklere aktarımı ölçmez. CALIB, DEV ve kapalı TEST kullanılmaz.
