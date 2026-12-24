# P449 · K11.1 ve K11.2 için ortak yargı kanıtı

## Karşılaştırma düzeni

P448’in tamamlanmış koşusu ve inceleme makbuzu sabitlendi. 40 TRAIN çifti, dört CALIB çifti ve altı “gelir” kontrolü aynı ham metin ve 608 yazımlık P21 havuzuyla okunur. 14 yeni tasarım yalnız bu havuzdaki sözcükleri kullanır. Bunların tamamı geliştirme kontrolüdür. S31 ve S32 aynı cümledir. CALIB ayrı kalır. Kapalı TEST kullanılmaz.

[Tarama](izler.py) ham metinle çalışır. Kararlı metin sınırları korunur. [Ortak karar](bag.py) kaynak etiketlerini, beklenen yargıları, kayıt kimliklerini ve küme bilgisini karar ölçütü olarak kullanmaz. P448’in aynı kök ve türetimi arayan iki yönlü eşleştirmesi, öbek görevi önceliği ve P416’nın iki dalı korunur. Kayıt kimliği yalnız iz adresinde yer alır. Süzme önerileri uygulanmaz. Karşılaştırma [ayrı bir geçişte](olcum.py), iz dosyası kapatıldıktan sonra yapılır.

## Birbirine eklenen dört koşul

1. P448’in son kararı. İlk uygun çekimli fiil aranır. Emir ve istek ancak sonda veya virgül önünde kabul edilir. 44 örneğin eski görevleri, aday çiftleri, kalan anahtarları ve zaman bağlantılarındaki yargı adresleri kayıtla karşılaştırılır.
2. Öbek ve çekim. Belirleyicinin ardından gelen emir biçimli ad, niteleyiciden sonraki çoğul ad ve ad öbeğini niteleyebilen sıfat-fiil için sonraki yargı aranır. Gelecek zaman ve sıfat-fiil arasında belirsiz ilk sözcükten sonra virgül ve geçmiş eki taşıyan gelecek zaman varsa ikinci sözcük kanıt, ilki alternatif olarak kaydedilir. Her yeni yargı kanıtı, aynı tam çözümlemede zaman veya kip ve uyum gerektirir.
3. Açıklayıcı sıralama. Yerel çekimli aday bulunmadığında tek bir noktalı virgül geçilebilir. Önünde belirleyici ve belirtme hâlli nesne, ardından en az iki iyelikli ve belirtmeli yan cümle, aralarında virgül veya bağlaç ve sonda çekimli fiil aranır. Arada belirgin bir çekimli fiil, grup veya satır değişikliği ya da ikinci bir noktalı virgül varsa bu geçiş yapılmaz.
4. Ad yüklemi. Yerel çekimli aday bulunmadığında virgül, yalın ad adayı ve son konumda yalnız bulunma hâlli ad yolları aranır. Virgül dahil üç ile sekiz birimlik bölümde araya sayı, niteleyici veya tam aramada çözülemeyen büyük harfli ad parçası girebilir. Tek başına bulunma hâli yeterli değildir. Eksiltili cümlelerde bu kanıt yanıltıcı olabilir.

## Önceden belirlenen inceleme hedefleri

| Kod | P448 | P449 önerisi | Gerekçe |
|---|---|---|---|
| S16 | Ertelendi | istiyorlardı | Açıklamayı izleyen ana yüklem. “Anlatsın” iç yargı olarak ayrıca izlenir. |
| S21 | Ertelendi | Hamamı'nda | Bulunma hâlli ad yüklemi |
| S01 | beklenmedik | duydu | “beklenmedik bir şekilde” |
| S03 | uyandıracak | okşayacaktı | Sıralı yargılarda ortak geçmiş olasılığı |
| S10 | taş | alır | “bir taş, bir demir parçası” |
| S15 | zamanlar | koşuyor | “başka zamanlar” |
| S20 | hoşlanacağım | anlamıştım | “hoşlanacağım daha birçok şey” |

Bu yedi adres ajan önerisidir. S03’te ilk fiil de yüklem olabilir. İki ertelemede önce önerilen zaman çiftinin birlikte bulunması ölçülür. Yedi hedefin daha sıkı ölçütü için buna beklenen sözcük adresi ve P435 kaynak anahtarının o yargıyı destekleyen yollar arasında olması eklenir. Ana TRAIN’de daha önce bağlanan 27 örnek için kaynak uyumu, önceki 22 uyumlu yargı için adres ve kaynak yolunun korunması ayrıca sayılır. Kaynak okuması tek başına doğru sözdizimsel bağı kanıtlamaz.

## Koruma ölçütleri

- Önceki 31 TRAIN ve üç CALIB bağlantısı için görev, dallar, uyumlu tam çiftler ve iki tarafta kalan anahtarlar birlikte karşılaştırılır. Yargı adresi değişimleri ayrıca gösterilir. S09 ve S30’un ikişer türetim çifti de bu denetime girer.
- Altı tarz ve iki sıfat görevi, altı gelir adı, öneri kayıpları ve varsayımsal süzmede elenen kaynak yolları ayrı ölçülür. S22 ve S38’deki “almaz” sıfat-fiil rakibi izlenir. Üç yazım önerisi ve 52 eski aday eksikliği ana toplama eklenmez.
- Tasarımlardaki boş hedef kanıt azlığında erteleme beklentisidir. Örneğin D06’daki tek yan cümle Türkçede mümkün olabilir. Bu kontrol iki yan cümle gerektiren sınırın etkisini ölçer. Eksik çift tek başına kontrol başarısı sayılmaz.
- Sonuçlar arşiv önerileriyle uyumu gösterir. İki taraftan birini kaybetmek, yanlış bir zaman bağı, gereksiz bir erteleme veya önceki bir bağın bozulması raporda görünür. Yüksek başarı koşunun tamamlanması için şart değildir.
