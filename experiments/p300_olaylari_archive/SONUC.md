# P300 · “Olayları” hangi görevde?

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Tek tek gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**63 TRAIN konumunun 31’inde iyelikten belirtme durumuna geçiş öneriyoruz. 31’inde kaynak yolunu koruyoruz. Bir konumda iyelik ilişkisi açık, kişi ve sayı etiketini kesinleştirmedik.** Bu sayılar bağlam incelemesine ait ajan önerileridir. Eğitim etiketleri değiştirilmedi.

| Yazılış | Konum | Kaynakta belirtme | Önerilen değişiklik | Korunan kaynak | Açık |
|---|---:|---:|---:|---:|---:|
| olayları | 57 | 19 | 27 | 29 | 1 |
| Olayları | 6 | 1 | 4 | 2 | 0 |
| **Toplam** | **63** | **20** | **31** | **31** | **1** |

Kaynağın 20 belirtme etiketinin tamamı bağlamla uyumlu. Üçüncü tekil iyelik taşıyan 41 konumun 29’unda ve üçüncü çoğul iyelik taşıyan iki konumun ikisinde belirtme önerdik. Böylece **51 belirtme, 11 üçüncü tekil iyelik veya tamlama, bir de sayı etiketi belirsiz iyelik** okuması ortaya çıktı.

63 konum 17 belgede, 61 cümle adresinde ve 59 farklı cümle metninde geçiyor. 31 değişiklik önerisi 11 belge ve 29 farklı metne dayanıyor. Teknik belge 2.1 tek başına 41 hedef ve 19 değişiklik önerisi içeriyor.

## Üçüncü çoğul iyelik etiketi taşıyan iki kaydı neden yeniden ele aldık?

| Adres | Kaynaktan kesit | Bağlamdaki görev |
|---|---|---|
| 2.1.1816/3 | “incelemek istediğiniz **olayları** kapsayacak” | Kapsanan şey olaylar. “İstediğiniz” kullanıcıya bağlı. |
| 2.1.6657/10 | “denetim ilkeleri tarafından tanımlanan **olayları** kaydeder” | Kaydeden güvenlik günlüğü, kaydedilenler olaylar. İlkeler, “tanımlanan” sözcüğüne bağlı. |

İki cümlede de P15 ve P21’de `olay + NUMBER_PL + CASE_ACC` adayı bulunuyor. Her iki adres de iç eğitimde. Bu konumlara seçici hatası veya kabul kararı atamadık.

**“Tüm iletilerin olayları ... listelenir”** cümlesinde ise iletiler açık bir tamlayan, olaylar da listelenen özne. 2.1.5852/11 adresinde iyeliği koruduk. Çokluk hem iletilerde hem olaylarda görülüyor. Bu kullanımda üçüncü tekil ve üçüncü çoğul iyelik biçimlerini ayırmak için yazılış tek başına yeterli gelmedi. İki olasılığı da [Desen kayıtları](DESENLER.md) sakladık.

## Sözcük sınırı ile tamlama sınırı farklı olabilir

“Olay Görüntüleyicisi’nin **olayları görüntüleme biçimini** özelleştirebilirsiniz” iki ayrı cümlede geçiyor. “Görüntüleyicisi’nin” sözünün tamlananı “biçimini”. Olaylar, görüntüleme işinin nesnesi. Buna karşılık “tek bir uygulamanın veya bileşenin **olayları** kaydedilir” cümlesinde tamlayan doğrudan olaylara bağlanıyor.

Bu karşılaştırma, solda ilgi eki görünce hemen sonraki sözcüğe iyelik vermenin riskini gösteriyor. “Neredeyse seyrediyor olayları” örneğinde de nesneyi alan fiil solda. Önce öbeğin sınırını ve ilgili eylemi bulmak gerekiyor.

[Desen kayıtları](DESENLER.md) üç “olaylarını” konumunun hepsinde iyelikten sonra belirtme eki var. TRAIN’de “olaylarında” bulunmadı. Üç “olaylarda” konumu ise iyeliksiz çoğul ve bulunma eki taşıyor. İki biçimi ayrı tuttuk.

## Adaylar nasıl ayrışıyor?

P21 her küçük harfli konumda 16, her büyük harfli konumda 23 aday kaydetmiş. Dört temel yol bütün hedeflerde mevcut.

| Olay adıyla yol | Örnek parça dizisi | Tam eğitimde etiket |
|---|---|---:|
| Çoğul + belirtme | olay + lar + ı | 20 |
| Çoğul + üçüncü tekil iyelik | olay + lar + ı | 41 |
| Çoğul + üçüncü çoğul iyelik | olay + lar + ı | 2 |
| Ayrı çoğul eki olmadan üçüncü çoğul iyelik | olay + ları | 0 |

Son iki yol aynı kişi bilgisini farklı parça dizileriyle taşıyabiliyor. Sözlük dökümü (yerel kayıt) kimlikleri ve yüzeyleri gösteriyor. Aynı harflerden tek bir çözüm çıkarmadık. Büyük harfli altı örneğin beşi cümle başında. “Güvenilirlik Hatası Olayları” teriminde tamlama okumasını koruduk ve terim sınırını ikinci incelemeye işaretledik.

## Aynı DEV belgesinde iki farklı karar

| DEV konumu | Kaynak | P21 seçimi | Canlı karar | Bağlam yorumu |
|---|---|---|---|---|
| 3.144.42/3 · “aktüel olayları da dile getiriyorlar” | İyelik | İyelik | Kabul | Belirtme |
| 3.144.44/14 · “etkileşimleri ve olayları anlatan” | İyelik | Belirtme | Kabul dışı | Belirtme |

İkinci cümlede “etkileşimleri” için de kaynak iyelik, seçim belirtme ve canlı karar kabul dışı. İki sözcük aynı eylemin sıralı nesneleri gibi görünüyor. “Olayları” için en iyi iki yolun puan farkı **0,038290**. Bu tek gözlem, kapının karar nedenini açıklamaya veya yeni bir eşik seçmeye yetmiyor.

Dört iç değerlendirme seçiminde P21 kaynakla eşleşiyor. “Olayları ... seyreden” ve “olayları hemen yakalayabilme” bağlamlarında kaynağın iyelik etiketi yeniden incelenmeli. Bu iki konum zaten 31 önerinin içinde. P259 kayıtlarında bu dört konumun da yazılışı daha önce görülmüş. CALIB’de tam hedef yok. İki DEV konumu ve dış TRAIN tanıkları ana sayımlara eklenmedi.

## Arşiv ve devam

P300’de 219 adresin 192’si arşivde zaten vardı. 27 yeni bağlam adresiyle toplam **24.554 kayıt ve 169 kart** oldu. [D160–D169](DESENLER.md) konumların gerekçelerini, tekrarları ve karşı örnekleri içeriyor. Mevcut kayıtlar geliştirme amacıyla incelendi. P21, sözlük, ID’ler, eğitim ve modeller değişmedi. Deney çalıştırılmadı. Kapalı TEST açılmadı.

**P301 önerisi** [Desen kayıtları](DESENLER.md) biçimlerini incelemek. 25 konumun tamamında kaynak ilgi durumu seçmiş. P21 bu 25 konumun her birinde ikinci tekil iyelik adayını da sunuyor. Tamlananı belirleyip “olaylarının” ve “olaylarını” biçimleriyle karşılaştırmak bu ayrımı sınamaya yardımcı olabilir.
