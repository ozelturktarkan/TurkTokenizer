# P447 · İlk başı ne zaman geçmeli?

[P446 incelemesindeki](../p446_tarz_niteleme/KOSU-INCELEMESI.md) beş uyuşmazlıkta ilk sağ sözcük hem ad veya zamir hem de emir veya istek olarak çözümlenebiliyordu. P447, aynı 36 konumda daha ilerideki eyleme geçmek için hangi ek bağların işe yaradığını karşılaştırır. Seçilmiş TRAIN örnekleri ve önceden incelenmiş öneriler kullanılır. Sonuçlar geliştirme amaçlıdır.

## Değişmeyen gruplar

| Grup | Konum | Ölçüt |
|---|---:|---|
| Önceden uyuşan bağlar | 29 | Aynı baş adresi, ilişki türü ve hedefte önerilen tam çözümleme yine uyumlu mu? |
| Uyuşmazlıklar | 5 | N05, N07, N21, N27, N28 için önerilen baş ve yol birlikte bulundu mu? |
| N31 ve N32 | 2 | Nesne niteliği için sıfat yolu korunarak bağ ertelendi mi? “Babaca şefkat”te ad bağı ve eşitlik yolu birlikte kaldı mı? |
| Ek biçimler | 3 | “Böylece”, “boyunca” ve “gittikçe” için kaynak yolu duruyor mu ve gereksiz bağdan kaçınıldı mı? |
| Ayrı kip kontrolleri | 6 | Emir ya da istek bulunan sözcüğe K15.2 üzerinden bağ kuruldu mu? |

İlk iki satırın toplamı 34 doğrudan ilişkidir. İki özel kontrolle ana küme 36 konum, 33 cümle, 32 farklı metindir. N27 ve N28 farklı adreslerdeki aynı metni taşıdığı için imza ve sözcük sırası üzerinden ikinci bir sayım da tutulur. İki kopya da uyarsa tekil karşılaştırmada bir eşleşme sayılır. X ve C grupları ana paydalara eklenmez. 45 konum × dört koşul, 180 tablo satırı verir.

## Dört koşul

1. **İlk karar** P446’nın son koşulundaki başı ve bütün kalan yolları aynen taşır. “Hesapsızca” örneklerindeki önceki cümle bağı buna dahildir. Yeni altı TRAIN cümlesinde yalnız P446’nın yerel kuralı ilk kararı verir.
2. **Sonraki eylem** cümle içindeki ilk sağ eylemin ardından dört konuma kadar bakar. Uygun tarz adayı ve sonraki eylem bulunursa doğrudan o eyleme geçmeyi dener. Bu karşılaştırma, sonraki eylemi her zaman tercih etmenin maliyetini gösterir.
3. **Öbek ve kip** ilk eylem hemen sağdaysa, aynı yazımda ad veya zamir varsa ve çekimli eylem adayları yalnız emir ya da istek taşıyorsa ek kanıt arar. Başka bir çekimli zaman yolu bulunması geçişi durdurur. İlk öneri başka bir başa gitmişse onu değiştirmez. Yerel arama sınırları aşağıda açıklanmıştır.
4. **Öbek, kip ve eşitlik** üçüncü koşulu kullanır. Önerilen ad başındaki bütün ad ve zamir yolları eşitlik hâli içeriyorsa ad bağlantısını erteler, hedefin tüm adaylarını korur. Bu koşul yalnız başa bakar. N32’de “babaca” hedefinin eşitlik okuması ile “şefkat” başının ad okuması ayrı tutulur.

## Yerel kanıt

[Algoritma](bag.py) sözcük adlarına göre karar vermez. Aynı anahtarda bulunan ekler birlikte kullanılır. Üç öbek biçimi karşılaştırılır.

- Yalın bir adın hemen ardından sıfat-fiil gelmesi.
- Yönelme hâlinin hemen ardından çekimli bir yüklem, sıfat-fiil ya da yönelme ekli eylem adı gelmesi. Eylem adı için tek anahtarda `VN_MA` ve `CASE_DAT`, sonraki konumda emir veya istek dışında bir çekimli yüklem aranır. Böylece “getirmeye”nin istek okuması ile eylem adı okuması ayrı izlenir.
- İlgi eki, sıfır ile iki arasında niteleyici veya belirleyici ve aynı anahtarda üçüncü tekil iyelik ile belirtme eki taşıyan nesnenin ardından çekimli bir yüklem gelmesi.

Arama noktalama, bölünmüş birim, eksik aday, bağlaç veya yeni bir -CA işaretini aşmaz. Daha sonraki adayları kaydeder, geçiş için ilk uygun eylemin kanıtına bakar. Cümle sonunda ya da nokta, ünlem veya soru işareti önünde kalan emir veya istek ile ad yarışıyorsa ilk eylem yolunu dener. Yeni bağın K15.2 ile uyumlu yolu yoksa ilk karar kalır. Rakip sıfat yolu da korunabilir. Tekil aday bulunması üretim kararı vermez.

## Kayıt ve karşılaştırma

[İlk geçiş](izler.py) tamamlanmış P446 izlerinden (yerel kayıt) sözcük dizilerini, anahtarları, ilk eylemi ve ilk kararı alır. Ana cümlelerde kayıtlı 39 iz birlikte değerlendirilir. Hedef grubu, kaynak anahtarları ve beklenen bağlantılar karar işlevine verilmez. Bu çalışma P446’nın işaretlediği biçimlerle sınırlıdır.

[Ölçüm](olcum.py) izler kapandıktan sonra beklentileri yükler. Beş uyuşmazlıkta baş için kullanılan kanıtta P435’in baş anahtarının bulunması da ayrıca kaydedilir. Bu ölçüm, hedef sözcüğün doğru yere bağlanmasından ayrıdır. Önceden uyuşan 29 bağdan hangilerinin bozulduğu ve hangi konumlarda aday kümesinin aynen korunduğu raporlanır.

Kip kontrolleri dört emir ve iki istek içerir. C1 “Hoşça kal”, C2–C3 iki “hafifçe tutun”, C4 “iyice karıştırın”, C5 “açıkça söyleyeyim”, C6 “kısaca belirtelim” örnekleridir. C1’de “Hoşça” için kaynak özel ad yolu P21’de yoktur. “Kal”ın emir adayı vardır. Altı kontrolde baş adresi ve eylem bağı ölçülür. Başın tüm kök ve kişi seçenekleri arasında tek doğru seçim iddiası yoktur.

P446’dan devralınan altı eski çift (yerel kayıt) ayrı değerlendirilir. G07, T08 ve T33’te iki ucun da korunması çözüm sayılmaz. Üç yazım ve 52 eski aday eksikliği adresi ana gruplardan ayrı kalır. P21 kilidi ve 345.127 kimlik sabittir. Eğitim, üretim değişikliği ve kapalı TEST yoktur.
