# P307 · “Tek Oturum Açma’nın”, “Adsız Oturum Açma’yı” ve “Aç’ı”

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Dört kaynak etiketini de korumayı öneriyorum.** İki “Açma” kaydında P21 doğru hâli sunuyor, ancak kaynaktaki fiil kökü ve adlaşma yolu eksik. İki “Aç’ı” kaydında ise kaynak anahtarı adaylar arasında.

| TRAIN adresi | Öbek | Hâl | P21 aday sayısı | Tam kaynak anahtarı |
|---|---|---|---:|---|
| 2.1.5749/2 | Tek Oturum Açma’nın | İlgi | 2 | Yok · ROOT_GAP |
| 2.1.6683/5 | Adsız Oturum Açma’yı | Belirtme | 1 | Yok · ROOT_GAP |
| 2.1.3045/0 | Aç’ı tıklatın | Belirtme | 2 | Var |
| 2.1.3049/0 | Aç’ı tıklatın | Belirtme | 2 | Var |

Tek teknik belgede dört adres ve üç farklı cümle metni var. Dördü de iç eğitimde. Hedefler için kayıtlı bir değerlendirme seçimi bulunmuyor. A3’e seçim hatası yazmadım.

## İki “Açma” örneği

> Tek Oturum Açma’nın bu ağın kablosuz ağ profili için etkinleştirilmesini belirtir.

[Desen kayıtları](DESENLER.md). “Bu ağın” ile “profili” birbirine bağlı. “Tek Oturum Açma’nın” ise “etkinleştirilmesini” ile ilişkili. Bu yüzden “Açma’nın” üzerinde tek bir ilgi eki **-nın** uygun. Diğer P21 adayı aynı sesi ikinci tekil iyelik **-n** ve ilgi **-ın** diye ayırıyor. Bağlamda “senin açman” anlamını destekleyen bir unsur yok.

> Herkes grubu artık Adsız Oturum Açma’yı içermez.

[Desen kayıtları](DESENLER.md) üç sözcüklü “Adsız Oturum Açma” adı. Olumsuzluğu yüklem taşıyor. Kaynaktaki “aç + ma” eylem adı, ardından gelen **-yı** belirtme eki.

İki adın kaynaktaki son sözcüğü `aç/VERB + VN_MA` ile kuruluyor. P21’in üç kayıtlı yakın yolu da sözlükteki (yerel kayıt) `açma/PROPN` kökünden başlıyor. Böylece doğru dış ek bulunurken kaynakla aynı türetim kayboluyor. Kesmesiz iki “açmayı” ve bir “açmanın” örneğinde ise fiilden adlaşan yol mevcut. Bunlar farklı bağlamlardan geldiği için kesmenin tek başına etkisini ölçmüyor.

## Aynı düğme, farklı dosyalar

[Desen kayıtları](DESENLER.md) ilk kayıtta sanal kartvizit (vcf), ikincisinde takvim (ics) dosyası için yükleme onayını izliyor. İki adresin hedef cümlesi ve P21 bağlam imzası birebir aynı. İncelemede bu tekrarı tek cümle metni olarak saydım.

“Tıklatın” emir, “Aç” düğme adı. **-ı belirtme eki** tıklanan öğeyi gösteriyor. Üçüncü tekil iyelik okuması için bağlam desteği yok. Aynı belgede “Aç seçeneğini tıklatın” denildiğinde çekim “seçeneğini” sözcüğüne geçiyor.

P306’daki 169 tıklat- komşusundan 24’ünde P21’in sunduğu iki seçenek özel ad üzerinde belirtme ve üçüncü tekil iyelik. İki “Aç’ı” çıkarılınca kalan 22 örneğin hepsinde kaynak belirtme vermiş. Bu belge içi karşılaştırma model başarımını ölçmüyor.

## Arşiv ve devam

[Desen kayıtları](DESENLER.md) üç durumu ayrı tutuyor. “Tanıma’yı” gibi örneklerde aday yok. “Açma’yı” için başka kökten aday var. “Aç’ı” için tam kaynak adayı var. Gelecekteki eğitim hazırlığında hâl uyumunu ve tam anahtar uyumunu ayrı göstermek bu farkı koruyacak.

P307 arşivi 25.656 adres ve 239 karta ulaştı. İncelenen 294 adresin 244’ü yeni. Sonuçlar ajan taslağıdır. Eğitim etiketleri, P21 ve kilit değişmedi. Deney başlatılmadı. Kapalı TEST açılmadı.

P308 için [Desen kayıtları](DESENLER.md) öneriyorum. “Grup İlkesi Nesne Düzenleyicisi’ni Açın” satırında son sözcük özel ad, küçük harfli iki tekrarda emir etiketli. Ayrıca [Desen kayıtları](DESENLER.md) örneğinde kaynak ve P21 aynı adlaşmayı veriyor. Olumsuz emir olasılığı ayrı incelemeyi hak ediyor.
