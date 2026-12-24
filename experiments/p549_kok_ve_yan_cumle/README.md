# P549 · Kök ve yan cümle görevleri

[Başlatıcı](BASLAT.cmd) · [Plan](plan.json) · [Durum](status.json) · [P548 incelemesi](../p548_dik_iki_yon/KOSU-INCELEMESI.md)

Bu klasördeki **BASLAT.cmd** ile tek yerel CPU koşusunu başlat. Günlük runs altındaki koşu klasöründe run.log dosyasına, durum hem oraya hem buraya status.json dosyasına yazılır. SONUC.md sayıları, ETIKETLER.md her hedefin bağlamını gösterir. Başlatıcı aynı hazırlık için kapanmış önerileri ve tamamlanmış koşuyu makbuz üzerinden tekrar kullanır.

## Dört grup

| Konum | İlk seçim | İnceleme |
|---:|---|---|
| 4 | P185 | “Sandığın” gibi bir yazımda ad kökü ve ilgi eki ile fiil kökü ve -DIK yolları |
| 10 | P185 | Aynı iki sözcük ve ek dizisi için karşıt etiketli bağlamlar |
| 6 | P543 A | P548’in bozduğu ad seçimleri |
| 7 | P543 A | P548’in değiştirmediği sıfat-fiil seçimleri ve kaynaktaki karşı aday |

27 adresin tümünde kaynak son türü ad. Burada bir kuralı yalnız bu sayıya göre seçmek yanlış yönlendirebilir. Kapsama 20 farklı karşıt örnek ve P543 A’nın ayrılmış değerlendirmesindeki 146 tam çiftli konum eklenir. 13 adres ana grupta da vardır. 180 tekil TRAIN adresi okunur. 146 içinde 46 ad ve 100 sıfat-fiil referansı vardır. Hedef dışındaki 133 ayrıca ölçülür. 20 karşıt örneğin 10 hedefle 25 bağlantısı vardır. Karşıt örnekler için baştan model tercihi uydurulmaz. Yalnızca iki bağlamın işaretleri karşılaştırılır.

## Karar yöntemi

1. P548 makbuzuna bağlı adres listelerinden başlanır. Etiket, grup, puan farkı, başarı bilgisi ve önceki inceleme notları karar işlevinin girdisi değildir. P21’in kayıtlı adayları ve ham komşuları kullanılır. Önbellekte eksik yüzeyler aynı dondurulmuş çözümleyiciyle sorgulanır.
2. Hedefte yalın bir ad kökü ve ilgi eki ayrı yol oluşturuyorsa üçüncü kişi iyeliği taşıyan baş veya belirleyici ile yan cümle öznesi ilişkisi aranır. Kök önerisi yalnızca inceleme sütununa gider. Kesin dilsel doğruluk iddiası taşımaz.
3. Fiil kökü, çatı, türetim ve iyeliği aynı kalan ad ve sıfat-fiil yolları karşılaştırılır. Niteleme, adlaşma, içerik, ortak baş, alıntı, zaman ve ilişki işaretleri ayrı kaydedilir. Birbirinden farklı adayların ekleri birleştirilmez. Çekimli bir bildirimin edilgenliği, zamanı ve kişisi aynı yolda aranır.
4. Geniş okumada zayıf kanıt da görülebilir. Dar seçim yalnızca güçlü destekli tam çiftte değişir. Sağdaki sözcüğün çoğul veya hâl adayı tek başına yeterli olmaz. Rakip ilgi yolu, yetersiz destek veya eksik bağlamda dar seçim başlangıçta kalır. P548’in önceki önerisi de kıyaslama için ayrıca kaydedilir. Sözlük kümeleri ve bağlam kuralları geliştirme verisi görülerek tasarlandı.
5. oneriler.json makbuzla kapatıldıktan sonra özgün kaynaklar ve P548 taslaklarıyla karşılaştırma yapılır. Ajan yorumları kaynak etiketinin yerine geçmez. Aynı bağlamda farklı etiketler inceleme gerektirebilir.

## Koruma

515 konumda P548’in devraldığı P547 kararları ve fiziksel kimlikler sabittir. Yeni öneriler bunlarla karşılaştırılır. İkinci kol -DIK için P185’ten başlar, diğer iki P547 desenini korur. Önceki üç sıfat-fiil kazanımının yeniden bulunması ayrı sayılır. Yeni adayın fiziksel dizisi tekil değilse o değişiklik ertelenir. DEV’de yol ve webde yol ile dizi referansla karşılaştırılır. Önceki 489 doğru için iki panelde de hem anahtar hem dizi aynılığı aranır. İlk 484, ek beş, üç sıfat-fiil, 25 benzer kontrol ve 15 eksik yol kesişimleri gözetilerek raporlanır. Olumsuz sonuç da kayda geçer.

## Çıktılar

- hedef_27.tsv dört grubu, kök alternatiflerini, cümle görevini ve başlangıçlara göre değişimleri içerir.
- karsit_25.tsv bağlı iki bağlamı ve destek yönlerini, kontrol_146.tsv ana gruptan bağımsız raporlanan ayrılmış kontrol listesini sunar. Hedeflerle ortak satırlar işaretlenir.
- panel_515.tsv iki başlangıcı ve fiziksel kimlikleri gösterir. P547 sütunu, P548’in aynen devraldığı yolu gösterir.
- sonuclar.json, kontroller.json, oneri_makbuzu.json ve receipt.json makine denetimi içindir.

P21 ve kaynak dosyaları korunur. P185 deney tabanı, P543 A iç karşılaştırmadır. Eğitim, yeniden puanlama, A2 kalibrasyonu, üretim değişikliği ve kapalı TEST kullanımı yoktur. Bu sonuçlar bağımsız doğruluk veya BPE performansı göstermez.
