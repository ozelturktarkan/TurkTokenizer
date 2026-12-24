# P366 · Sekiz “bir bölümü” örneğinde iyelik ve belirtme

17 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Desenler](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Sekiz örneğin tamamında üçüncü tekil iyelik ve yalın durum önerdim.** Her örnekte soldaki ilgi eki bütünü, “bir bölümü” ise o bütünün bir parçasını gösteriyor. P15 sekiz kez belirtme durumunu seçmiş. Bu cümlelerde “bir bölümü” öbeğini belirtili nesne olarak yöneten bir eylem bulamadım.

| Konum | Öbek | Görev ve gerekçe |
|---|---|---|
| [Desen kayıtları](DESENLER.md) | bilgisayar belleğinin bir bölümü | Tanım öbeği. Bir aygıta ayrılan veya kullanılan bellek parçası tarif ediliyor. |
| [Desen kayıtları](DESENLER.md) | Denetim ilkenizin bir bölümü olarak | Seçilen iş nesnelere erişimi denetlemek. “Olarak” öbeği işin hangi kapsamda yapıldığını açıklıyor. |
| [Desen kayıtları](DESENLER.md) | içeriğin bir bölümü | Özne. Bazı diller için geçerli olmayabilecek şey içeriğin bir parçası. |
| [Desen kayıtları](DESENLER.md) | öğenin Ekran İpucu’nun bir bölümü olarak | Gösterilenler başlık ile değer. Öbek bunların nasıl sunulduğunu bildiriyor. |
| [Desen kayıtları](DESENLER.md) | Bunun bir bölümü | Özne. “Ne hırsızlık olaylarından kaynaklanıyor?” sorusunu yanıtlıyor. |
| [Desen kayıtları](DESENLER.md) | gördüklerimizin bir bölümü | Ad yüklemi. “Saydıklarımız nedir?” sorusunu yanıtlıyor. |
| [Desen kayıtları](DESENLER.md) | Bankacıların bir bölümü | Özne. Görüşü taşıyan grubu gösteriyor. |
| [Desen kayıtları](DESENLER.md) | Böyle düşünen bankacıların bir bölümü | “Belirtirken” yan cümlesinin öznesi. Ardından ikinci grup “bir kısmı ise” ile tanıtılıyor. |

## Aynı cümlede iki grup

> Böyle düşünen bankacıların **bir bölümü** gelecek yıl kesilecek IMF görüşmelerinin ekonomide sıkıntı yaratacağını belirtirken , **bir kısmı** ise sorun yaratmayacağı , seçim sonrasında yeniden işlerin rayına gireceğini düşünüyor .

İlk grup bir düşünceyi belirtiyor, ikinci grup başka bir düşünceyi taşıyor. İkinci grupta “bankacıların” tekrar edilmiyor. P15, “bölümü” için belirtme, “kısmı” için iyelik seçmiş. İki grup da aynı bütüne bağlı olduğu için “bölümü”nde de iyelik okuması daha güçlü.

[Desen kayıtları](DESENLER.md) hepsinde kaynak üçüncü tekil iyelik ve yalın durum gösteriyor. Beşinde “bir”in hemen önündeki sözcük ilgi durumunda. Bu karşılaştırma tek başına bir etiket kuralı oluşturmuyor.

## Belirtme eki gelince

“İçeriğin bir bölümü bazı diller için geçerli olmayabilir” örneğinde **bölüm + ü** özne öbeğinin sonunda. Buna karşılık “Listenin bir bölümünü sıralamak” örneğinde **bölüm + ü + nü** belirtili nesne öbeğinin sonunda. İyelik korunurken dış belirtme ayrı bir ek olarak geliyor. [Desen kayıtları](DESENLER.md) tamamında kaynak bu iki adımı gösteriyor.

| P21 adayı | Fiziksel ID’ler | Değerlendirme |
|---|---|---|
| bölüm + CASE_ACC | 104664 + 223454 | Sekiz kaydın kaynak etiketi |
| bölüm + POSS_3_SING | 104664 + 224060 | Sekiz bağlam için öneri |
| bölü + POSS_1_SING + CASE_ACC | 104556 + 224038 + 223454 | Bu öbeklerde birinci tekil iyelik ve “bölü” kökü için dayanak yok |

**İlk iki yolda kök ve yüzey aynı, son ID farklı.** Öneri uygulanırsa bu sekiz yerde `223454` yerine `224060` kullanılır. Adayların (yerel kayıt) hepsi P21’de zaten mevcut. Herhangi bir ID, yol veya etiket değiştirilmedi.

## Kaynak eğilimi ve değerlendirme sınırı

P15 TRAIN’de [Desen kayıtları](DESENLER.md) var. 53 konumda da kaynak “bölüm + belirtme” seçmiş. İç eğitimde bu anahtar 49 kez işaretli. “Bölüm + üçüncü tekil iyelik” ile biten tam anahtarın işaret sayısı sıfır. Genel iyelik deseni ise başka adlarla 9.324 doğal iç eğitim işaretinde görülüyor. Desen ve tam yol sayımlarını (yerel kayıt) ayrı tuttum.

Sekiz hedefin yedisi iç eğitimde. Yalnız “Saydıklarımız, gördüklerimizin bir bölümü” için kayıtlı iç değerlendirme seçimi (yerel kayıt) var. P21, daha önce gördüğü bu yazımda kaynak belirtme yolunu seçmiş. Bu seçim iyelik taslağıyla ayrışıyor. Yeni seçici hatası saymadım.

**Sekiz öneri de ajan taslağıdır.** Taslak (yerel kayıt) ve eğitim işaretleri (yerel kayıt) ayrı saklandı. Kaynak, P21 ve eğitim verileri korundu. Deney çalıştırılmadı, kapalı TEST açılmadı. Bağımsız başarım ölçülmedi.

## Devam

[Desen kayıtları](DESENLER.md) 71.778 adres ve 829 karta ulaştı. Sabit listede (yerel kayıt) 13 konum ve 9 yazım kaldı. P366 listenin dışında.

**P367 için** [Desen kayıtları](DESENLER.md) öneriyorum. Bunlarda “bir”in hemen solunda ilgi eki yok. “Bir bölümü daralttığınızda” gibi nesne kullanımlarıyla “kazancının hatırı sayılır bir bölümü” gibi daha uzaktaki tamlayanları karşılaştırabiliriz. P366’da bu sekiz kayda yeni etiket önerilmedi.
