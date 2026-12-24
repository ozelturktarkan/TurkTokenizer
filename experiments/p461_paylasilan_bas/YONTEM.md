# P461 · “Veya” ile bağlanan iki ögenin ortak eylemi

## Kapsam ve beklentiler

[P460 incelemesinde](../p460_gunluk_anlam/KOSU-INCELEMESI.md) ayrılan beş bağlantı, üç cümledeki üç farklı kalıba dayanır. Bir bağlantı, bağlacın iki yanındaki ad başlarıyla bu iki ögenin bağlandığı eylemi içerir. Satırın kimliği bağlacın adresidir.

| Kalıp | Bağlaç adresleri | Beklenen görev | Beklenen eylem |
|---|---|---|---|
| günlükleri veya bir veri kaynağını | 2.1.2596/10 ve 2.1.5605/10 | Belirtili nesne | açın |
| günlüklerden veya veri kaynağından | 2.1.2596/18 ve 2.1.5605/18 | Kaynak | ekleyin |
| günlük dosyalarını veya günlük verilerini | 2.1.5662/18 | Belirtili nesne | görüntüleyebilirsiniz |

İkinci kalıpta “sayaçları” taşınan nesnedir. “Performans İzleyicisi görünümüne” hedef öbeğidir. “Günlüklerden” ve “veri kaynağından” iki kaynak olabilir. Ara öbek varken ortak fiile ulaşmayı ve gereksiz yere uzak bir fiile bağlanma riskini birlikte inceliyoruz.

Hedefler (yerel kayıt) hazırlıkta sabitlenir. Beklentiler daha önce incelenen TRAIN bağlamlarından ve adaylardan geliyor. Bağımsız ilişki etiketi yok. Kuralın eylem listeleri bu örnekler görülerek hazırlandı. Beş bağlantı üç kalıp olarak da sayılır. Bir kalıp ancak bütün geçişleri uyarsa uyumlu sayılır.

## Ortak algoritma

[Tarama](izler.py) P453’te saklanan 84 cümlenin 1.220 sözcüğünü kullanır. [İlişki işlevi](bag.py) ham birimlere, mevcut adaylara, öbek sınırlarına ve kontrol engellerine bakar. Hedef adresleri, kaynak etiketi, P317 tercihi ve eski anlam kararları bu işleve girmez. 20 “veya” ile 18 “ve” aynı koddan geçer. Beş hedef ile ayrı eylem kontrolü dışında kalan 32 bağlaç, puanlanmamış öneriler ve gerekçeler olarak ayrıca listelenir.

1. **Hâl uyumu** için bağlaç adayının solundaki komşu ad ile sağda en çok iki niteleyici, belirleyici veya yalın ad sonrasındaki ilk uygun baş aranır. Belirtme ve ayrılma ayrı değerlendirilir. Bir ad yolunda varsa çoğul ve iyelik dış hâlden önce gelmelidir. İki tarafın tek bir ortak dış hâli yoksa bağ kurulmaz. Bu aşama yalnız iki ögeyi ve hâli sınar.
2. **Bitişik eylem** koşulunda sağ baştan hemen sonra uygun çekimli bir fiil aranır. [Eylem listeleri](bag.py) belirtme için “aç”, “görüntüle”, “seç” gibi geçişli fiiller, ayrılma için “ekle”, “aktar”, “al” gibi kaynak bildirebilen fiiller içerir. Etken aday aranır. Uygun kök bulunması bu fiilin tek okuması olduğunu göstermez.
3. **Ortak kural** ayrılma hâlinde en çok üç birimlik, yönelme ile biten ara öbeğe de izin verir. Yeni nesne, ikinci ayrılma öbeği, bağlaç, zarf-fiil veya başka çekimli eylem üzerinden atlanmaz. Noktalama, grup değişimi, eksik aday veya kontrol adresi bağlantıyı durdurur.
4. **K18.2** yalnız sınır ve ortak eylem kanıtı birlikte bulunduğunda [P416](../p416_ortak_morfolojik_kurallar_archive/ortak.py) üzerinden koşullu olarak çağrılır. Bu dal ilişki bildirir. Olası ad ve fiil yolları denetim için kaydedilir. Fiziksel aday listesi daraltılmaz.
5. **İki komut arasındaki tekrar** yalnız ek kanıttır. Önce belirtme, sonra “ve” ile başlayan komutta ayrılma okuması aranır. İlk adın kökü ve iyeliksiz çoğulu ile karşı başın kökü ve üçüncü kişi iyeliği iki kullanımda aynı kalmalıdır. Eşleşme bulunması tek başına K18.2’yi etkinleştirmez.

## Tür ve yol karşılaştırması

[Ölçüm](olcum.py) tarama kapandıktan sonra bağlantı adreslerini önceki beklentilerle karşılaştırır. Hâl satırı sol ve sağ baş adresleriyle sağ kaynak yolunun son hâlini sınar. Bitişik ve ortak koşullarda eylem adresi de aranır. Yanlış bağlantılar ve ertelemeler ayrı sayılır. Tam kaynak üçlüsünde sol adın, sağ adın ve eylemin kaynak anahtarları aynı öneride bulunmalıdır. Bu sayım birden fazla adaya izin verir.

[İki “günlükleri” örneği](../p317_gunlukleri_archive/SONUC.md) için kaynak, çoğuldan sonra üçüncü tekil iyelik seçmiş. P317 ise çoğuldan sonra belirtme önermiş. İki yol da fiziksel adaylarda bulunuyor. Kaynak ve P317 uyumu ayrı tutulur. Belirtme önerisinin önceki çalışmada kaydedilmiş olması yeni bir etiket veya bağımsız doğrulama sağlamaz.

## Karşı örnek ve koruma

- 2.1.5619/7’de “dosyalarını açabilir ve geçmiş verilerini görüntülerken” iki ayrı eylem içerir. Yanlış ortak bağ oluşursa ayrıca raporlanır.
- 2.1.2597/8’deki “birden çok günlük görüntülenirken” için sayılan ad izi korunur. Sol türdeki sıfat ve ad ayrımı açık kalır. Bu konum beş bağlantıya katılmaz.
- P460’ın 11 ana ve sekiz karşılaştırma konumu bire bir korunur. 2.1.5662’de iki baş eski konumlarla örtüşür. Dört “kaynak” başı P458’in 22 ek önerisi içindedir. Bu kayıtlar yeni örnek sayısına eklenmez.
- İki dış baş, açık ilgi, 51 eski kontrol ile P416’nın üç yazım ve 52 aday eksikliği ayrı tutulur. Önceki üç ana öneri, altı sayı üçlüsü, altı eski rakip ve iki “belirtmedikçe” kaydı fiziksel yollarıyla saklanır.

Kullanıcı koşusunda [55 yapay sınama](kontrol.py) ve [kayıt denetimi](kosu_denetimi.py) bulunur. Bu çalışma ajan taslağıdır. P21 ve etiketler sabit kalır. Eğitim, kalibrasyon, kapalı TEST ve üretime uygulama yok.
