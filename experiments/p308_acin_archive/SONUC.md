# P308 · “Açın” ve “açın” için üç yönerge

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Bir etiket düzeltmesi öneriyorum.** 2.1.658/4 adresindeki “Açın” için özel ad etiketi yerine `aç+Verb+Pos+Imp+A2pl` uygun. Büyük A harfi korunuyor. Diğer iki kayıtta mevcut emir etiketi bağlama uyuyor.

| TRAIN adresi | Sözcük | P15 etiketi | İnceleme |
|---|---|---|---|
| 2.1.658/4 | Açın | Açın+Noun+Prop+A3sg+Pnon+Nom | Emir olarak düzeltme önerisi |
| 2.1.660/4 | açın | aç+Verb+Pos+Imp+A2pl | Korunuyor |
| 2.1.6010/4 | açın | aç+Verb+Pos+Imp+A2pl | Korunuyor |

## Araç adı nerede bitiyor?

> Grup İlkesi Nesne Düzenleyicisi’ni **Açın**.

“Grup İlkesi Nesne Düzenleyicisi” dört sözcüklü araç adı. Adın sonundaki **-ni** belirtme eki nesneyi gösteriyor. Kullanıcıdan bu aracı açması isteniyor. Aynı belgedeki [Desen kayıtları](DESENLER.md) örneğinde de büyük harfle yazılan son sözcük emir etiketli. 2.1.6011’de ise “Grup İlkesi Nesne Düzenleyicisi’nde” geçiyor. Bu çekim aynı ad sınırını destekliyor.

İki küçük harfli cümlenin metni ve P21 bağlam imzası aynı. Büyük harfli cümlenin tek metin farkı son sözcüğün ilk harfi. Üç adres, iki özgün yazılış ve küçük harfe dönüştürüldüğünde tek yönerge var.

## P307’de görünmeyen iki aday

P21 boşluk dökümünde (yerel kayıt) “Açın” için `ROOT_POS_GAP` özgün özel ad etiketine ait. Döküm beş aday bildiriyor. Kayıt kodu (yerel kayıt) bu durumda ilk üç yolu saklıyor.

P21’in dayandığı eğitim önbelleğinin (yerel kayıt) 2484. ve 19462. satırlarını P21’in değişiklik kaydıyla (yerel kayıt) karşılaştırdım. İki yazılışta da aynı beş kanonik yol var. Kısa dökümde görünmeyen iki emir adayı şu şekilde ayrılıyor.

| Kök | Kişi | Büyük harfli parçalar | Yorum |
|---|---|---|---|
| aç- | İkinci çoğul | Aç + ∅ + ın | Araç adını nesne alan “açın” yönergesi |
| açın- | İkinci tekil | Açın + ∅ + ∅ | Aynı yüzeyi veren farklı kök ve kişi |

∅ boş yüzeyi gösteriyor. Önerilen **aç/VERB + TAM_IMP + AGR_2_PLUR** yolu iki yazılışta da mevcut. Kök kimliği “Aç” için 41232, “aç” için 41233. Emir ve kişi kimlikleri iki yazılışta da 224146 ve 223844. [Desen kayıtları](DESENLER.md).

Bu üç adres iç eğitimde. Hedefler için kayıtlı değerlendirme seçimi yok. Dolayısıyla burada A3’e bir hata veya başarı yazmıyoruz.

## Karşılaştırma ve devam

Üç hedef çıkarıldığında aynı teknik belgede 82 “açın” konumu kalıyor. Bunların tamamında kaynak ikinci çoğul emir vermiş. 81 farklı cümle metni var. Bu sonuç başka belgelerdeki bütün “açın” yazılışlarına genellenemez.

Üç hedefin hemen solundaki [Desen kayıtları](DESENLER.md) kayıtlarında P21 sıfır aday bildirmiş. Dört sözcüklü araç adının [Desen kayıtları](DESENLER.md) bir yalın ve dokuz kesmeli biçim var. P309’da bu adın türetim, iyelik ve hâl eklerini birlikte incelemeyi öneriyorum.

P308 arşivinde 25.820 adres ve 249 kart var. İncelenen 261 adresin 164’ü yeni. Bu ajan taslağı eğitim etiketlerine uygulanmadı. P21 ve kilit korundu. Deney başlatılmadı ve kapalı TEST açılmadı.
