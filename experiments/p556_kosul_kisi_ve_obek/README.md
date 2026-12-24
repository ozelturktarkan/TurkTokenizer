# P556 · TRAIN’de koşul, iyelik ve yüklem

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P555 incelemesi](../p555_soru_parcacigi_ve_yuklem/KOSU-INCELEMESI.md)

**BASLAT.cmd** tek bir yerel CPU koşusu başlatır. Günlük runs altındaki run.log dosyasındadır. status.json ilerlemeyi gösterir. Aynı hazırlıkla devam edilirse kapanmış öneriler yeniden üretilmez. Çıktı denetimi tamamlanınca SONUC.md ve BAGLANTILAR.md yayımlanır. COMPLETE durumunda ölçüm bitmiştir. Kazanımların korunduğu ayrıca raporlanır.

## Kapsam ve konum

27.512 TRAIN cümlesinin ham sözcüklerinde “takdirde”, “hâlinde”, “halinde” ve “durumunda” bağımsız yazımları aranır. Türkçe büyük ve küçük harfler eşlenir. “Hâlinde” ve “halinde” aynı yapının ayrı yazım satırlarıdır. Özgün yazım korunur. Sözcük içi alt diziler sayılmaz. Noktalama ile bitişik yazımlar ham geçiş listesinde kalır.

Her geçişe kaynak sözcüğünün adresi ve sözcük içi başlangıç konumu verilir. Aynı öbekte hemen soldaki sözcüğün tek bir kaynak konumuna bağlanması gerekir. Aradaki noktalama atlanmaz. İşareti veya önceki sözcüğü ayrılamayan konumlar gerekçeleriyle saklanır. Sayım birimi yüzey geçişidir. 22 doğal kayıt toplamın içinde ayrı bir kontrol grubudur.

- **Tüm geçişler** için aday kapsamı, eylem adı, gelecek sıfat-fiili ve diğer kaynak türleri ayrı gösterilir. Eksik arama, eksik kaynak adayı, eş adayı bulunmayan kaynak ve ölçülemeyen kayıtlar ayrıca sayılır.
- **Eş çiftte** fiil kökü, türetim zinciri ve iyelik aynı kalır. Yalnız PART_DIK aşamasında ve sonuçta ad veya sıfat-fiil ayrımı vardır. Aynı konumda birden fazla aday çifti varsa her birine aynı kural uygulanır. Tam kaynak yolu bulunan çift, öneriler kapandıktan sonra bir kez puanlanır.
- **Bağ için** virgül, çift tire, tek tire, diğer sınırlar ve noktalamasız devam izlenir. P555 soru parçacığı yolunu kullanıyorsa kişi oradan alınır. Çoklu çekim ve eksik yargı ayrı kalır. Eş çift bulunmayan iyelikli fiilimsiler için de uygun işarette bağ gözlemi saklanır. Bunlara tür önerilmez.

## Üç karşılaştırma

1. **P555** aynı çifti iki başlangıçtan değerlendirir.
2. **Yalnız kişi** önceki 22 kaynak kaydının dağılımını varsayım olarak sınar. Üçüncü tekil iyelikte ad, birinci tekil ve üçüncü çoğul iyelikte sıfat-fiil yönünde oy verir. Diğer kişilerde ve birden çok kişi adayı olduğunda çekimser kalır.
3. **Birlikte** kolu P555 her iki başlangıçta aynı sonuca vardıysa bu kararı korur. Aksi durumda ek oy için tek çift, doğrulanmış işaret, rakip tamlayan kökü bulunmaması, öbek sınırı, yerel eylem, açık yüklem ve uyuşan tek kişi aranır. Ara virgül köprüsü ve eksik bağlamda ek oy verilmez. Özneler farklı olabilir. Kişi uyumsuzluğu hata sayılmaz.

Doğru başlangıçtan hangi kararın bozulduğu ve yanlış başlangıçtan hangisinin düzeldiği ayrı ölçülür. İki giriş aynı konuma aittir. 22 eski konumda elde edilmiş varsayımın kapsamı diğer TRAIN konumlarında ayrı gösterilir. “Diğer TRAIN” daha önce hiçbir çalışmada kullanılmamış veri anlamına gelmez.

## Koruma ve kayıtlar

P555’in 17 geri kazanımı ve 22 doğal başlangıç seçimi aynı adreslerde karşılaştırılır. 146 kontrol içinde kalan üç koşul tekrar sayılmaz. P555’in 142 eşleşmesi ile 515 paneldeki 489 eşleşme denetlenir. Panelde her iki başlangıç için anahtar ve fiziksel ID dizisi aranır. P555’in dokuz karşıtı, 110 sıfat-fiili, 21 eski bağı ve iki sorusu yeniden kontrol edilir. Yeni ek oyun uygulandığı adresler P555 tekrarından ayrı incelenir.

Koşu dizininde geçişler gecisler.tsv ve kaynak_dagilimi.tsv dosyalarına, adaylar ciftler.tsv dosyasına yazılır. dagilim.tsv kişi, sınır ve yüklem ilişkisini, karsit_tur.tsv aynı kişide iki türün görüldüğü adresleri, kollar.tsv başlangıçlara göre sonuçları gösterir. koruma_22.tsv önceki kararlarla karşılaştırmadır. tarama.json ve oneriler.json özetleri oneri_makbuzu.json içinde sabitlendikten sonra P435 etiketleriyle sonuçlar hesaplanır.

P21 adayları, kimlikler ve üretim kararı sabittir. Yeni sözdizimsel bağlarda kaynak adayının bulunması, bağın doğruluğuna dair bağımsız bir etiket değildir. Eğitim, A2 kalibrasyonu, etiket değişikliği ve kapalı TEST kullanımı yok.
