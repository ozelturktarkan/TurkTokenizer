# P455 · K04.1 ve K04.3 nasıl birlikte sınanacak?

[P454’te](../p454_arac_baglami/KOSU-INCELEMESI.md) “Performans İzleyicisi” doğru sınırla bulunurken “performans verilerini” öbeği için ilk uygun “veri” anahtarı kaydedildi. Kaynak yolunda çoğul, üçüncü tekil iyelik ve belirtme var. Önceki yardımcı yol fiilleşme, sıfat-fiil, sıfır geçiş, ikinci tekil iyelik ve belirtme içeriyor. P455, kök ortak olduğunda da ek dizisini ve eylem bağını denetler.

## Kapsam ve karşılıklar

[Önceki önerideki](../p454_arac_baglami/kosu_incelemesi.json) 12 konum 10 ayrı cümlede yer alır. Her hedefte sekiz donmuş aday vardır. P435’ten alınan mevcut anahtarlar ile sözdizimsel bağlantılar için hazırlanan ajan taslağı hedef tablosunda (yerel kayıt) ayrı alanlarda tutulur.

| Grup | Konum | Ölçülen ilişki |
|---|---:|---|
| “verilerini” | 6 | İyelikten sonra belirtme ve eylem bağı. Tamlayanın veya hemen soldaki niteleyicinin anahtarı ayrıca denetlenir. |
| “verileri” | 4 | İyelik gerektirmeyen belirtili nesne ile geçişli eylem. |
| “günlük verileri kaynağına” | 1 | Belirtme etiketi kayıtlı. Nesne görevini doğrulayacak eylem bağlantısı açık. Sağdaki yönelme ekli baş ayrıca denetlenir. |
| “verilerinin görsel bir temsilini” | 1 | İlgi ekli öğe ve sağdaki iyelikli baş. Belirtme ekini taşıyan öğe “temsilini”. |

On nesne için eylem bağlantısı bir geliştirme taslağıdır. Son iki konum aynı 12 hedef içinde ayrıca gösterilir. Açık öbekte ertelemeyi doğruluk olarak sayma. İlgi ekli hedefe nesne önerilirse raporda göster. “Geçmiş” ve “günlük” hem sıfat hem ad olarak yorumlanabildiği için solda olası bir ad bulunması kaynak türüyle uyuşmayı garanti etmez.

## Etiketlerden ayrı karar geçişi

P453 aday izleri (yerel kayıt) ve aynı 84 ham cümle kullanılır. Hedef adresleri ve kaynak etiketleri karar geçişine verilmez. 1.220 sözcüğün tamamına aynı yordam uygulanır. Eylem geçişliliği [önceden belirlenmiş kısa bir fiil listesinden](bag.py) gelir. Geçişlilik anlamı ve bütün sözdizimsel bağıntılar bu koşuda öğrenilmez. Eksik arama, noktalama ve korunan aralık geçişi durdurur. P416’nın üç yazım ve 52 eski aday eksikliği adresi ayrıdır.

1. **Sağ komşu.** Hemen sağda geçişli çekimli fiil, eylem adı veya zarf-fiil adayı aranır. Edilgen ve yalnız sıfat-fiil olan yollar nesne yöneticisi olarak kullanılmaz. Eylem bulunursa K04.1 ile belirtme anahtarları toplanır.
2. **Ara öbek.** “Hem … hem de …” düzeninde ilk parçanın zarf olarak bitebilmesi, ikinci parçanın ayrılma hâlli adla kapanması ve hemen ardından geçişli eylem gelmesi aranır. Başka belirtme adayı veya geçişli eylem içeri girerse geçiş durur. Bu sınırlı biçim “performans verilerini hem gerçek zamanlı olarak hem de günlük dosyalarından görüntülemek” bağlantısını sınar. Genel amaçlı uzak fiil araması yapılmaz.
3. **Ortak koşul.** K04.1 nesne için gerekli belirtme yollarını verir. Solda ilgi veya yalın ad kanıtı ve hedefte iyelikli nesne adayı varsa K04.3 ayrı sorgulanır. İki koşul aynı anahtarda buluşmalıdır. Doğrudan ad tabanındaki çoğul, iyelik ve en dıştaki hâl sırası korunur. İç türetimli adaylar özgün kümede tutulur. İlgi hâlli başta nesne önerisi yerine sağdaki iyelikli başa bakılır. Tekil tamlayan, çoğul tamlayan ve kişi rakipleri ayrılır. Sıfat ve ad rekabetinde açık nesne ile iyelikli nesne birden mümkünse karar ertelenebilir.
4. **Ayrı temsil tercihi.** Aynı kökten birden çok üçüncü kişi yolu kaldığında açık çoğul + üçüncü tekil iyelik + belirtme taşıyan tek aday varsa ayrı bir karşılaştırmada önerilir. Bu gösterim tercihi ana sonucun tekil seçim sayısına eklenmez. Sözcüğün sahiplik anlamını kesinleştirmez.

## Ölçüm ve koruma

İzler kapandıktan sonra beklenen eylemin adresi ve kaynak anahtarı, hedefin kaynak yolu ve tek öneri durumu karşılaştırılır. Eylem ve hedef yolu birlikte destekleniyorsa uyum sayılır. Sol anahtarla uyum ve sağdaki tamlanan ayrıca gösterilir. Adaylar arasındaki eşleşme tek seçim anlamına gelmez. Kaynakta farklı olan olası analizler korunur.

P454’ün 36 eşleşmesi, 27 tek önerisi, bir ertelemesi, 49 ayrı kontrolü ve iki ek örneği kayıtlı K19.1 izleri üzerinden doğrulanır. K04 önerileri eski kararlara uygulanmaz. “Verilerini” için P454’teki eski yardımcı yolun ortak koşulda kalıp kalmadığı ve kaynak yolunun hangi aşamada tek öneriye dönüştüğü ayrıca ölçülür. Aynı belgede tekrarlı inceleme yapıldığı için bağımsız genelleme iddiası yoktur.

[Yapay sınamalar](kontrol.py) yalnız kullanıcı başlatınca çalışır. P21, sözlük, etiketler ve modeller değiştirilmez.
