# P446 · -CA biçiminde eylem ve ad bağlantıları

K15.2 eylemin nasıl gerçekleştiğini anlatan zarfı, K15.3 bir adı niteleyen sıfatı arar. İki dalın birbiriyle yarıştığı durumlarda hangi bağın kurulduğunu ve hangi adayların eleneceğini ölçüyoruz. Bütün sonuçlar geliştirme amaçlı ajan taslağıdır.

## Veri

[P345](../p345_sessizce_archive/SONUC.md) 13, [P346](../p346_sizca_archive/SONUC.md) 15, [P347](../p347_ca_roles_archive/SONUC.md) dört ve [P348](../p348_dusmanca_alcakca_archive/SONUC.md) dört farklı adres sağlar. [P354](../p354_attachment_archive/SONUC.md) aynı üç adresin bağlantısını yeniden değerlendirmiştir. İkinci inceleme başa ilişkin beklentiyi günceller. Toplam 36 konum 33 cümle kaydına ve 32 farklı metne aittir. Aynı “eksiksizce yerine getirmeye” cümlesi iki ayrı adreste bulunur.

| Arşiv önerisi | Adet | Ana ölçüm |
|---|---:|---|
| Cümle içi tarz zarfı | 29 | K15.2, eylemin adresi ve tam zarf anahtarı |
| Önceki eyleme bağlı tarz zarfı | 2 | K15.2 ve başka cümledeki eylemin tam adresi |
| Adı niteleyen sıfat | 3 | K15.3, adın adresi ve tam sıfat anahtarı |
| Nesneye yüklenen sıfat | 1 | “Düşmanca saydığı” için sıfat yolunun korunması ve olası yanlış zarf bağı |
| Eşitlik hâli | 1 | “Babaca şefkat” için eşitlik yolunun korunması ve olası sıfat bağı |

İlk üç satır 34 doğrudan ilişki verir. Son iki satır da bütün koşullarda ölçülür. “Düşmanca saydığı” örneğinde saymak eyleminin nesnesine bir nitelik yüklenir. “Babaca şefkat”te baş bir ad olsa bile arşivdeki öneri eşitlik hâlidir. Bu iki örnekte bağ kurma ile aday korumayı ayrı değerlendiriyoruz. K15.4 başarısı çıkarılmayacak.

## Kör geçiş ve dört koşul

Girdiler (yerel kayıt) ana cümlelerin tüm sözcüklerini, kayıtlı sınırları ve aynı belgedeki en çok üç ardışık önceki TRAIN cümlesini içerir. Bir cümle eksikse o noktada durulur. Bağlamla birlikte 121 cümle vardır. Ham sözcük adresi korunur. Bölünmüş işaret P21’in fiziksel sırasını değiştirdiğinde arşiv adresi kaydırılmaz. P417’nin üç yazım ve 52 eski aday eksikliği adresi ayrı tutulur.

[İlk geçiş](izler.py) P21’in P11 tabanı ve P21 fark önbelleğinden gelen mevcut adayları kullanır. Hedef konumları, etiketler ve beklenen başlar [arama koduna](bag.py) verilmez. Bütün cümlede -CA sonu ve ilgili morfolojik olay adayları birlikte aranır. Arama sözcük adına, deneme koduna ya da konum listesine göre karar vermez. Kayıtlı ana izler kapandıktan sonra beklentiler (yerel kayıt) [ölçümde](olcum.py) yüklenir.

1. **Ad araması** P445’in ad başı, belirleyici ve tarz sınırlarını kullanır. K15.3 tek başına denenir. Dört ortak konumun baş ve kalan adayları [P445 kaydıyla](../p445_niteleyici_ad/KOSU-INCELEMESI.md) karşılaştırılır.
2. **Eylem araması** K15.2’yi tek başına dener. Sağa doğru en çok dört sözcükte çekimli eylem, zarf-fiil, sıfat-fiil ya da hâl ekli eylem adı aranır. Bağlaç, bilinmeyen ara sözcük ve bölünmüş birim geçilmez. Virgülden sonra kapalı alıntı, ikileme veya sıralı tarz anlatımı için ayrı denetimler vardır. Alıntıdan sonra ilk çekimli eyleme bakılır. Sonda ya da noktalama önünde sola doğru en çok üç sözcükte çekimli eylem aranır.
3. **Birlikte** iki aramanın kanıtlarını aynı konumda karşılaştırır. Hemen sonraki zarf-fiil, yalın adla birlikte çekimli eylem ve yoksunluk ekiyle kurulan tarz olasılığı incelenir. “Düşmanca tavır alan” gibi yapılarda ikincil tarz yoluna yer bırakılır. Doğrudan -DIK önündeki sıfat ve tarz rekabetinde yoksunluk eki kanıtı yoksa karar ertelenir. Ad bağı önerildiğinde sıfır adlaştırma içermeyen eşitlik adayı korunur. Bunlar sınanacak yerel varsayımlardır.
4. **Birlikte ve önceki cümleler** yerel bağ bulunmayan, kesilmiş veya kapanmış söze bakar. Öncesinde eylem bulunmayan bir tarz adayı için önceki üç kayıtta en az iki ayrı tarz anlatımının bağlandığı tek bir çekimli eylem aranır. Birden fazla baş varsa bağlantı kurulmaz. Önceki cümlenin yalnız yerel izleri kullanılır. Böylece bir önceki çıkarım kendisini sonraki cümlelere taşımaz.

Her koşulda P416’nın [ortak süzgeci](../p416_ortak_morfolojik_kurallar_archive/ortak.py) hedefin eksiksiz aday listesini alır. K15.2 ve K15.3 aynı anda zorunlu tutulmaz. Baş bulunmaz veya uyumlu yol çıkmazsa tüm yollar korunur. Öncelikli bağ, tek aday ve beklenen yolun korunması farklı ölçümlerdir.

## Karar sınırları

Arşivde önerilen ve ilk kaynakta seçilmiş anahtarların korunması ayrı sayılır. Bir baş adresinin bulunması o başın her morfolojik okumasını doğrulamaz. Baş kaybı, beklenmeyen bağlantı ve ek yol ayrı incelenir. Bu seçilmiş örnekler üzerinde genel doğruluk veya bağımsız değerlendirme iddiası yoktur.

G07, T08 ve T33 (yerel kayıt) için altı eski çiftin iki ucundaki adayların korunması ayrı denetlenir. Bu çiftler 36 konuma eklenmez ve çözülmüş sayılmaz. Ana hedefler dışında görülen -CA biçimleri de ana sayılara girmez. P21’in 345.127 kimliği, adayları, kaynaklar ve etiketler sabit kalır.
