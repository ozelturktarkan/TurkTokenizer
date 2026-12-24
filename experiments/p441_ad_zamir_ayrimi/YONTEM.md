# P441 · Tamlayan ad mı, zamir mi?

[P440 incelemesi](../p440_ozel_ad_iyelik/KOSU-INCELEMESI.md) · 23 eski kayıt (yerel kayıt) · [Algoritma](ayrim.py) · [Ölçüm](olcum.py)

## İlk inceleme

Sol sözcüğün ad ve zamir okumaları farklı kişilere bağlanabiliyor. “Senin ışığını” örneğinde bir yol, “sen” zamirini ikinci tekil iyelikli “ışık” ile eşliyor. Aynı yazımın “se” adlı bir kökten gelen yolları da üçüncü kişi iyeliği ile eşleşebiliyor. Birinci durumda kişiyi destekleyen kanıt, aynı tamlayan ve aynı başa ait tek bir çiftte bulunuyor.

“Benim suç duyurusu” gibi uyumsuz bir tasarımda “ben” zamirinin birinci tekil iyeliğine karşılık gelen bir baş yok. “Ben”in ad okuması üçüncü tekil iyeliğe uyduğundan P440’ta bağlantı açık kalıyor. Sadece eşleşen çiftlere bakılırsa zamir olasılığı gözden kaçıyor. Bu nedenle sol sözcüğün eksiksiz aday kümesi ayrıca okunur.

P440’ta daha önce belirlenmiş 23 adreste 56 ad ve üçüncü kişi çifti vardı. Aşağıdaki gruplar P441 öncesi durumdur.

| Grup | Bağ | Denetim |
|---|---:|---|
| Kaynak çifti zaten var | 5 | “benim elimi”, “senin ismini”, “senin ışığını”, “senin başına” ve “senin yaşında” için doğru çifti koru. |
| Kaynak çifti yok, yalnız ad rakipleri var | 12 | Tek çiftli beş örnek dahil. Bekletilen bağı doğru çözüm sayma. |
| Kaynak çifti yok, başka çiftler de var | 5 | Bir rakibi geri plana alınca kalan çiftin kaynakla uyuşup uyuşmadığını ayrıca göster. |
| Sağ uç etiketsiz | 1 | “senin neyine” örneğini doğruluk paydasından çıkar. |

“Benim / Senin / Bizim” ile “suç duyurusu”, “Zina’sı” ve “Nadya’sı” birleşimleri dokuz uyumsuz öbek oluşturuyor. G02, G07, G17 ile T03, T08, T18, T28, T33, T43 kodlarında toplam 12 riskli çift var. Bu örnekler önceki 110 beklentinin içindedir. İlk grupta 44 metne ait 45, ikinci grupta 65 öbeğe ait 65 beklenti vardır.

## Koşullar

Karar fonksiyonu kaynak etiketi, odak adresleri, beklenen cevap, cümle kimliği veya ham sözcük listesi almaz. Mevcut adaylar ve o yazıma ait fiziksel ek kayıtlarını kullanır. P440’ta zaten kapatılmış veya ertelenmiş bağ açılmaz. Önceden destekli çiftler korunur. Yalnız varsayım durumundaki bağlantılar incelenir.

1. Tamlayan adayları içinde doğrudan ilgi çekimli birinci veya ikinci kişi zamiri ara. Birden fazla kişi olasılığı varsa veya arama eksikse değişiklik yapma. Kişi eşlemesi P418’in kayıtlı tablosundan gelir.
2. Aynı bağlantıda ilgi hâlli ad ile son ad katmanında üçüncü kişi iyeliği taşıyan baş çiftlerini bul. Fiilimsi veya türetim öncesindeki bir iyeliği son katmana taşıma. Bir sözcüğün içindeki ad ve zamir okumalarından karma bir anahtar üretme.
3. Başın aynı konumdaki adayları içinde tamlayan zamiriyle kişi ve sayı bakımından uyumlu, daha önce izin verilmiş bir çift ara. Başka sözcükteki kişiyi kullanma. Birden çok uyumlu yol varsa koru.
4. Ortak kökteki ayrı bir işaret, [kilitli ek kaydındaki](../../registry/s05-v0.3.1.json) özel ilgi biçimidir. Önbellekte “benim” ve “bizim” için ad yolunda `hlE0043`, zamir yolunda `P9:hlE:pron:im` görülüyor. `hlE0043` ad türüne de izin verdiği için bu tek başına hata kanıtı değildir. Algoritma kimlikleri sabitlemeden kayıt türü, morfem, kök kısıtı, izinli türler ve aynı kökte doğrudan ilgi çekimi arar. Bütün kayıtlı fiziksel tanıklar bu koşulu sağlamalıdır. “Senin” için `sen` ve `se` farklı köklerdir.

## Dört karşılaştırma sütunu

| Sütun | Etkin kalan çiftler |
|---|---|
| P440 | Önceki kayıt aynen korunur. |
| Kişi uyumu | Aynı adreste uyumlu zamir çifti varsa yalnız rakip ad çiftleri bekletilir. |
| Uyum ve ek kanıtı | Önceki koşula ek olarak aynı kökteki özel ilgi tanığına sahip ad çifti de bekletilir. |
| Geniş erteleme | Kişi zamiri olasılığı varken bütün uygun ad rakiplerini bekletmenin maliyetini ölçer. |

Her sütun aynı P440 çiftlerinden başlar. Çiftler iki ayrı baştan birleştirilmez. Kişi uyumu dışındaki tüm belirsizlikler korunur. Bekletilen çiftler iz dosyasında ilk kümeyle birlikte kayıtlıdır. Hiç etkin çift kalmazsa sonuç çekimserliktir. Bu yöntem 17 bağdaki önceden eksik kaynak çiftini geri getiremez. “Benim Türkiye Büyükelçisi olarak duyduğum…” gibi bir örnekte doğru uzak başı bulmak ayrı bir kapsam sorusudur.

## Sayım ve sınırlar

Önce [iz dosyaları](izler.py) oluşturulur. P11 TRAIN önbelleği, P424’teki gibi P21 fark kayıtlarıyla birleştirilir. Tasarım öbeklerinde kendi kayıtlı aday kümeleri önceliklidir. Fiziksel ek kanıtı yalnız aday kümeleri eşitse kullanılır. Örnekler yeniden çözümlenmez.

İzler kapandıktan sonra P435 kaynakları, P439 ve P440 beklentileri ile karşılaştırma yapılır. 18.376 bağlantının 3.532’si açıktır. Önceden korunan 2.779 kaynak çifti, P439 ve P440’ın 11 kazanımı, P419’un 22 baş tercihi, dokuz uyumsuz örnek dışındaki beklentiler ve 23 adres dışında değişen çiftler izlenir. Üç yazım ve 52 aday eksikliği kontrolü ayrı tutulur.

Doğru kaynak çiftlerinde kayıp, farklı bir tek adayın kalması ve tümünün ertelenmesi ayrı ölçülür. Bir ad doğruyken yalnızca zamir adayının varlığı nedeniyle bekletilmesi olasıdır. [Yapay kontroller](kontrol.py) bu maliyeti de görünür tutar. Bu iç geliştirme çalışması bağımsız değerlendirme sağlamaz. P21’in üretim davranışı ve adayları korunur. Eğitim, kalibrasyon ve kapalı TEST yoktur.
