# P453 · Araç adının sonu ve fiilden türetim

**Soru** — “Performans İzleyicisini başlatın” örneğinde “Performans İzleyicisi” adı nerede bitiyor? Hangi adayda fiilden ad yapımı ve üçüncü tekil iyelik birlikte? Başka adaylar aynı dış eki koruyabiliyor mu?

## Sabit gruplar

[P452 önerisindeki](../p452_fiil_tabani/KOSU-INCELEMESI.md) 86 adres [P409](../p409_duzenleyicisi_desen_kontrolu_archive/SONUC.md), [P412](../p412_ekran_okuyucusu_desen_kontrolu_archive/SONUC.md), [P313](../p313_olay_goruntuleyicisi_archive/SONUC.md), [P314](../p314_olay_izleyicisi_archive/SONUC.md) ve [P315](../p315_performans_guvenilirlik_archive/SONUC.md) ile eşleştirilir. Aday varlığı [P435](../p435_train_aday_denetimi/KOSU-INCELEMESI.md) kayıtlarından gelir.

| Grup | Sayı | Değerlendirme |
|---|---:|---|
| Kaynak yolu bulunan | 37 | 27 İzleyicisi, 8 Görüntüleyicisi, 1 Düzenleyicisi ve 1 İzleyicisini |
| Aday listesi boş | 47 | Yalnız kapsam kontrolü |
| Kök eksik | 2 | “Okuyucusu’nun” için hazır kökle iyelik ve ilgi dizisini karşılaştır |

49 kontrolün hiçbiri ana başarı, erteleme veya yanlış seçim sayısına girmez. P416’nın üç yazım önerisi ve 52 eski aday eksikliği bu 86 adresten ayrıdır. Komşu “Güvenlilirlik” özgün yazımıyla korunur.

84 cümle kaydı ve 82 farklı cümle imzası tek TRAIN belgesindedir. İki cümlede aynı araç adının iki kullanımı var. Ana ölçümde her konumu ayrı tut. Ek dökümde cümle imzası ve sözcüğün başlangıç konumu aynıysa yalnız bir kez say. Ana grubun 36 farklı imzası var.

## Kör geçiş ve üç koşul

`girdiler.json` yalnız cümle kodunu ve P435 sözcüklerinin özgün sırasıyla birleştirilen metni taşır. P21 metin sınırları üzerinden bütün sözcükler aynı yöntemle taranır. Donmuş önbellekte üst kayıt ve güncelleme sırası P451 ile aynıdır. Bulunmayan yazımda kilitli P21 sağlayıcısı kullanılır. Grup, arşivdeki ad sınırı, kaynak anahtarı ve hedef konumu `hedefler.json` içinde tutulur. Bu karşılıklar iz dosyası kapandıktan sonra okunur.

1. **Biçim** — P416 K19.1 dalına iki işaret koşullu verilir. Fiil köküyle başlayan ve V_AGENT taşıyan adayların uyumu ölçülür. Bu ilk sorgu anlam kanıtı sunmaz.
2. **Ad sınırı** — Aynı yolda fiilden ad yapan V_AGENT ile üçüncü tekil iyelik POSS_3_SING aranır. Büyük harfle başlayan başın solunda, en az bir büyük harfli ad veya özel ad okuması gerekir. Hâl eki veya başka iyelik alan, bağlaçla ayrılan ya da korunmuş sınırı geçen öğede genişleme durur. Olası başlangıçların tamamı saklanır. En uzun bitişik öbek puanlanır. Sağ sınır fiziksel iyeliğin sonudur. “İzleyicisi + ni” içinde belirtme eki adın dışında, fiziksel yolun içindedir. Rakip iyelik sınırları farklıysa karar ertelenir.
3. **Teknik bağlam** — Öbeğin dışında her iki yanda en çok altı sözcük incelenir. Noktalama, seçili bağlaçlar ve P21 grup sınırları taramayı keser. [Önceden belirlenmiş kısa liste](bag.py) teknik ad veya fiil köklerini mevcut adaylarda arar. İki sözcük içinde kişi işareti varsa veya teknik dayanak bulunamazsa öneri ertelenir. Öbek içi sözcükler kendi adlarına bağlam kanıtı veremez. Eşleşen ipucunun konumu ve anahtarı izde yer alır.

Bağlam listesi bu geliştirme verisi düşünülerek yazılmış bir sezgiseldir. Bir kökün bağlamda aday olması, o okumanın seçildiğini veya aracın işlevinin doğrulandığını göstermez. Cümledeki tüm biçim eşleşmeleri kaydedilir. Hedef dışındaki öneriler değerlendirme dışında raporlanır.

## Aynı yüzey, farklı yapım

İyeliğin sonuna kadar aynı yüzeyi ve iyelikten başlayarak aynı fiziksel ek kayıtlarını veren alternatifleri ayrı say. Doğrudan fiil, ara türetimli fiil, addan veya özel addan fiil, sıfattan ad ve hazır ad köklerini ayır. ZERO_NOUN için fazladan yüzey eki varsayma. “Okuyucusu’nun” kontrolünde hazır kökün dış dizisi eşleşse de kaynak fiil kökü eksik kalır. Adaysız konumda yeni anahtar üretilmez.

Biçim aşamasında kaynak yolunun öneriler arasında bulunması yeterlidir. Sonraki iki aşamada arşivdeki ad sınırının da bire bir eşleşmesi gerekir. Tek öneri, çoklu öneri, farklı yol, farklı sınır ve erteleme ayrı kaydedilir. Adayların korunması ile doğru yolun tekilleşmesi ayrı sorulardır. Yalnız olumlu arşiv hedefleri ve yapay sözleşme kontrolleriyle genel doğruluk ya da yanlış kabul oranı çıkarılamaz.

P21, 345.127 kimlik, kaynak metinler ve etiketler değişmez. Eğitim, kalibrasyon ve kapalı TEST yoktur.
