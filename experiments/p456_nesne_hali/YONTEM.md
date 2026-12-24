# P456 · Nesne görevini belirtme ekinden ayırma

## Sabit kapsam

P455’in [inceleme makbuzundaki](../p455_iyelik_belirtme/kosu_inceleme_makbuzu.json) kaynaklar ve çıktılar sabitlenir. P453’ün 84 cümlesindeki 1.220 sözcükte yalnız ham birimler, grup sınırları, tamamlanma bilgisi ve donmuş P21 adayları kullanılır. P416’nın üç yazım önerisi ve 52 eski aday eksikliği için kontrol adresleri hariç tutulur. Hedef listesi, P435 etiketleri ve P455 kararları tahmin işlevine verilmez.

P455’in 12 ana konumu dışında öbek aşamasına giren 17 konumun tamamı önceden ayrıldı. 13 öneri ve dört erteleme, 15 cümle kaydı ve 14 içerik imzası var. “Bilgisayarı kapatamaz” içeren aynı metin iki kez geçiyor. İçerik imzası ve sözcük başlangıcı birlikte tekilleştirilince 16 konum kalıyor. Sonuçlar hem tüm konumlarda hem tekrarsız grupta verilir.

## Karşılaştırma taslağı

| Dış yapı | Beklenen sayı | Örnek |
|---|---:|---|
| Belirtme | 7 | “özellikleri seçerek” |
| Yalın iyelik | 1 | “bir olay deseni aramak” |
| İyelik ve belirtme | 9 | “bir veri kaynağını açın” |

Bunlar ajanın geliştirme amaçlı bağlam okumalarıdır. İnsan etiketi sayılmaz. 17 hedef de nesne olasılığı nedeniyle seçildiği için tablo genel nesne bulma başarısı ölçmez. Hedefteki kaynak anahtarı değişmeden saklanır. P400, P349 ve P383/P391 tercihleri mevcut oldukları dört adreste ayrıca izlenir. İki “olayları” ile “bilgileri” ve “nedenleri” için ajan taslağı belirtme, kaynak iyelik gösteriyor. “Günlüğünü” için kök ve türetim farkını dış hâl uyuşmazlığından ayır.

## Ortak algoritma

1. **Yönetici adayını bul.** P455’in sınırlı geçişli fiil listesi, aynı gruptaki yakın eylem ve iki “hem” ile kurulu ara öbek korunur. Edilgen, sınır, eksik arama ve kontrol engelleri aşılmaz. İlgi hâlli adın sağında iyelikli baş varsa hedefe nesne bağı kurulmaz. Eylem adresi bu aşamada bir varsayımdır.
2. **Eylem okumasını ayır.** Doğrudan fiil tabanındaki -mA ile hemen sağındaki iyelikli ad başı, “olayları görüntüleme biçimini” gibi yapılarda eylem adını destekler. Olumsuz emir rakibi, devam eden belirsiz öbekte ertelenir. Aynı yazımda geçişli kökün son t sesine karşılık gelen ettirgen aday yalnız çekim olaylarının devamı ve son tür eşleşirse ikinci yol olarak tutulur. Bu karşılaştırma yeni kök üretmez.
3. **Dış hâlsiz başı sına.** “Bir” belirleyicisi, sıfat rakibi olmayan yalın ad ve üçüncü tekil iyelikli baş birlikte aranır. Aynı sözcükte iyelikten sonra belirtme alternatifi varsa bu kısa yol kullanılmaz. Öbek nesne adayı olarak kalabilir. K04.2 yalnız dış hâlsiz adayları alır. Tek başına “bir” veya yakın bir fiil iki okuma arasında karar verdirmez.
4. **Belirtmeyi aynı yolda denetle.** K04.1 için belirtme en dışta bulunur. K04.3 ayrıca aynı anahtarda önce iyelik arar. Bir adaydan iyelik, başka bir adaydan hâl alınmaz. K04.1’in 16 konumuyla K04.3’ün dokuz konumu örtüşür. Hedefte doğrudan ad veya özel ad tabanı aranır. İç türetimli yollar fiziksel kümede kalır.
5. **Tamlayan kanıtını sınırla.** Açık ilgi hâli, yalın ad, iç içe tamlama ve “ilgi + sıfat veya odak zarfı + bir + baş” yapıları ayrı kaydedilir. En fazla üç sözcük geriye bakılır. “Geçmişinizi” türünde bütün fiziksel adaylar ikinci çoğul iyelik ve belirtmeyle bitiyorsa örtük kişi denenir. Niteleyici ve adın yarıştığı “geçmiş” ve “günlük” gibi sol komşularda alternatif anahtarların bulunması tek başına tam uyum sayılmaz.
6. **Yan cümleyi ayır.** “Bilgileri kaydederken standart nedenleri kullanın” örneğinde -ken, niteleyici, belirtme adayı ve çekimli eylem dizisi ilk nesne için destek sağlar. İlk eylem atlanmaz. “İzleyicisi’ne” ve “Görüntüleyicisi’nin” gibi boş adaylı komşulara çözümleme eklenmez.

## Ölçüm

[Karşılaştırma](olcum.py) iz dosyası kapandıktan sonra başlar. Birinci aşama kayıtlı P455 önerileridir. İkinci aşama aynı önerilerde yalnız eylem ve eylem adının başını günceller. Üçüncü aşama P456’nın ortak önerisidir. P455’te kayıtlı 13 önerinin yedisinde kaynak hedef anahtarı, beşinde kaynak hedef ve eylem anahtarları birlikte bulunuyordu. Bu sayılar karşılaştırma başlangıcıdır.

Hedef çözümlemesi, eylem adresi, eylemin tam anahtarı, tek hedef, tek çift, sol dayanak ve varsa sağ baş ayrıdır. Kaynak çifti için hedef anahtarı ile doğru adresteki eylemin tam kaynak anahtarı birlikte önerilmelidir. Taslak bağ için dış yapı, tam eylem ve gerekiyorsa sağ baş aranır. Bu ölçümlerden hiçbiri tek başına tekil ve doğru kök seçimini kanıtlamaz. Ayrı çoğul tercihi kullanılmaz. Eski eşleşmeler kaybolursa raporda görünür.

P455’in on çifti, beş tek hedefi, iki ayrı konumu ve iki sol farkı ana paydaya eklenmez. P454’teki 36 eşleşme, 27 tek öneri ve bir erteleme yalnız kayıttan denetlenir. 49 kontrol ve iki ek konumdaki yeni öneriler gösterilir. Kalan hedef dışı öneriler puanlanmaz. Aynı TRAIN verisi tekrar kullanıldığı için sonuçlar bağımsız değerlendirme sayılmaz.

[Yapay sınamalar](kontrol.py) ve deney kullanıcı başlatınca çalışır. P21, sözlük, adaylar, kaynak etiketleri ve üretim korunur. A1–A2–A3 eğitimi, kalibrasyon ve kapalı TEST yok.
