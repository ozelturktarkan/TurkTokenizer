# K13.6 · “-maksızın / -meksizin” hangi eyleme bağlanıyor?

## Veri

[P342](../p342_maksizin_archive/SONUC.md) arşivindeki 10 belgenin 24 cümlesi 14 farklı yazım içeriyor. Sözcüklerin 18’i -maksızın, altısı -meksizin ile bitiyor. 22 örnek TRAIN içindeki INNER 0, “olmaksızın” ve “gözetmeksizin” örnekleri INNER 1 grubunda. İki grup da daha önce incelendi. Bunlardan bağımsız doğruluk sonucu çıkarılamaz.

P342’nin her örnekte önceden kaydettiği bağ adresi ve öbek korunuyor. 16 adres çekimli fiile, sekiz adres fiilimsiye ait. P435’in aynı adresteki kaynak anahtarı, başın beklenen çözümlemesini karşılaştırmak için kullanılır. Bu sözdizimsel adresler ajan taslağıdır. Cümle içinde başka olası okumalar bulunabilir.

## İki geçiş

[İlk geçiş](izler.py) sadece cümleleri, kararlı metin sınırlarını ve P21 adaylarını okur. P448’in önbellek okuyucusu kullanılır. Eksik yazım varsa yalnız o yazım için donmuş P21’e başvurulur. Konum kodları günlük ve iz adresidir. [Bağ algoritması](bag.py) kimliğe, kök listesine, hedef adrese ve kaynak etiketine bakmaz. Bir sözcüğün -maksızın veya -meksizin ile bitmesi, aramasının tamamlanması ve aynı yolda CONV_MAKSIZIN taşıyan bir zarf-fiil adayının bulunması gerekir.

Yargı araması sağa ilerler. Virgül geçilebilir. Cümle, grup, satır, iki nokta ve noktalı virgül sınırları aşılmaz. Ortak P449 kurallarıyla çekim ve öbek işaretleri okunur. Aşağıdaki dört koşul aynı birimlerde karşılaştırılır.

1. **İlk eylem adayı** çekimli fiil, zarf-fiil, eylem adı veya sıfat-fiil çözümlemesi olan ilk sözcüğü önerir.
2. **Çekimli yargı** P449’un yerel çekim koşulunu uygular. Zaman veya kip ile kişi işareti aynı yolda bulunur. Emir ve istek için son konum veya virgül önü aranır.
3. **Yan cümle ve mastar** çekimli başa kadar iyelikli tamlayan, adlaşmış nesne, öbek sınırındaki mastar ve mastar sonrası iyelikli sıfat-fiil kanıtını da kullanır.
4. **Öbeklerle ortak karar** sıralı eylemdeki sıfat-fiili, ad öbeğini niteleyen başı ve çoğul adlaşmış sıfat-fiili de değerlendirir. Desteklenen ilk fiilimsi seçilebilir. Destek yoksa çekimli yargı korunur. Baş bulunmazsa eleme önerilmez.

Biçim ve eylem bağı bir arada bulunduğunda P416’ya `maksizin_bicimi` ve `eylem_bagi` iletilir. K13.6 ile uyumlu bütün mevcut yollar raporlanır. Birden çok yol kaldığında tekil seçim iddiası yapılmaz. Ayrı üç yazım önerisi ile 52 eski aday eksikliği ana konumlara karıştırılmaz.

[İkinci geçiş](olcum.py) kapatılmış izleri arşivle karşılaştırır. Baş adresi eşitliği, başı destekleyen anahtar, zarf-fiilin teknik yolu, tercih edilen kökün uyumlu kümede kalması, tek yol kalması ve kayıplar ayrı sayılır. Birlikte uyum, doğru adresi ve baş yolunu, K13.6 ile uyumlu teknik zarf-fiil yoluyla birlikte gerektirir. Öneriler uygulanmaz.

## Yorum sınırları ve kontroller

- P342’deki 24 eski anahtarda CONV_MADAN bulunuyor. Arşivde saklanan teknik karşılık yalnızca son ek olayını CONV_MAKSIZIN olarak değiştirir. Bu karşılık sadece karşılaştırmada kullanılır. Aday üretilmez.
- [P353](../p353_maksizin_roots_archive/SONUC.md) “kapat-” ve “gözet-” tabanlarını tercih ediyor. “Kapa + t” ile “göze + t” yolları da korunmalı. İki tam yol kaldığında kök seçimi açık kalır.
- [P414](../p414_cati_sayi_kapsam_archive/SONUC.md) “kıpırdanmaksızın” için dönüşlü yorum öneriyor. P21’deki teknik zarf-fiil yolunda VOICE_PASS var. “Yattı” bağlantısı ile çatı eksiği ayrı ölçülür. Tercih edilen tam yol paydası diğer 23 konumdur.
- M10, [P449’daki S15](../p449_ikileme_yargi/KOSU-INCELEMESI.md) ile aynı cümledir. “Girer girmez” için saklanan “koşuyor” adresi, anahtarı ve tüm girdi birimleri denetlenir. M10, 24 içinde bir kez sayılır. Ortak metin hariç 23 örnek ayrıca raporlanır.
- M12 ile M21 “bakmaksızın / bakılmaksızın” ayrımını sınar. Aynı eylem başı edilgenlik ekinin kaybını telafi etmez.
- Tasarlanmış 14 karşılaştırmanın sekizinde baş beklenir. Dördünde karar ertelenmeli, son iki “-madan / -meden” biçiminde K13.6 çalışmamalı. Uygun adayın bulunmaması olumsuz kontrolü başarılı saydırmaz. Bu örnekler ana paydanın dışındadır.
