# P516 · İyelik bağı için kanıt ve karşılaştırma

## Tek koşu ve kaynak ayrımı

P514’teki özgün ikinci ve üçüncü tekil aday çiftleri, P508’in tamamlanmış yazım kayıtları ve P15 TRAIN’in ham sözcükleri kullanılır. P515’in 19.252 izinin tamamı aynı işlevden geçer. Önceden dışarıda tutulan 807 adres yine hariçtir. Cümle sırası ve aday çiftleri denetlenir.

İşlev sözcükler, hedef sırası, aday çiftleri ve komşu adaylarını alır. Önceki kişi, ham yorum çıkarıldıktan sonra birleştirilir. Adres grupları, kaynak etiketleri, seçici kararları ve P515’in ajan yorumları izler kapandıktan sonra ölçüme girer. Örnekler kural tasarımında görülmüştür. Bu çalışma iç geliştirme verisindeki davranışı gösterir.

## Ortak sahip, yakın baş ve sınır

- En yakın “senin” için dört ara sözcüğe kadar bakılır. Zamir ve ilgi yolu aranır. Araya giren noktalama, başka bir kişi zamiri, çekimli eylem, ilgeç veya daha yakın iyelikli baş uzak bağı engelleyebilir.
- “Senin gözlerinin içine” türünde aradaki baş hem ikinci tekil iyelik hem ilgi alabilir. İç iyelik zamirle, dış ilgi sonraki adla ilişkilendirilir. Aradaki bütün okumalar ilgi hâlinde adsa ve hedef yalnız uygun ad çiftlerinden oluşuyorsa üçüncü tekil işareti öneriye açılır.
- “Senin kalbinle ciğerini” türünde ikinci tekil iyelik ve araç eki taşıyan ilk ad ile belirtme hâlindeki ikinci ad ortak sahip olasılığı doğurur. Araç veya birliktelik anlamı da mümkün olduğundan bu işaret inceleme düzeyinde kalır.
- Belirleyici ve çoğul ad, niteleyici ve ad, ayrıca iki adın birleşme olasılığı ayrı kaydedilir. Tek ara sözcükte yalın sıfat ya da çoğulu destekleyen belirleyici koşullarına bakılır. Ara sözcüğün emir veya ad okuması varsa ikinci kişi olasılığı raporda kalabilir. Uygun ad çiftlerinin dışında rakip hedef yolları varsa yeni karar verilmez.
- Yakında kişi zamiri bulunmadığında ilgi taşıyan özel ad, eylem adı, iyelikli ad, diğer adlar ve büyük harfli özel ad öbeği için ayrıca kanıt aranır. Bu yerel denetim eski üçüncü tekil önerisinin dayanağını incelemek içindir. Kaynağa bakarak karar veya düzeltme üretmez.

## Koruma ile kanıtı ayırma

P515’in dolu önerileri korunur. Sekiz eski uyuşmazlık yalnızca yeni bir yapı açıklaması bulundu diye kapanmaz. Yeni öneri sadece boş karar ve ek koşulları sağlayan bir uzak bağ için verilebilir. Ham yorumun eski kişiyle çatışması her durumda saklanır. Olası etiket sorunlarında da kaynak ve fiziksel yol sabit kalır.

Ham işaretin desteklediği özgün aday anahtarı kaynakla aynıysa **uyum**, kaynağın karşı kişisiyle aynıysa **ters yön** sayılır. Hedefte birden fazla aday çifti bulunabilir. Kaynağın çifti işareti desteklemiyorsa **başka çift**, kaynak bütün uygun çiftlerin dışındaysa **çift dışı** sayılır. Kişi uyumu tam çözümleme başarısı anlamına gelmez.

16.869 kaynak çiftinde 10 engellenen öneri önceden üçüncü tekil, sekiz uyuşmazlık ikinci tekil etiketliydi. Bu seçilmiş grubun oranı genel başarı olarak yorumlanamaz. 10 ikinci ve 1.775 üçüncü tekil uyumunun her biri kaynak, adres ve önceki kişiyle doğrulanır. Ayrıca 125 eski erteleme, 140 dış öneri, yedi “Dur/dur” bağlamı ve önceden seçimle kaynağın eşleştiği 1.805 konum izlenir. Alt gruplar örtüşebilir.

Bu bir ajan taslağıdır. P21 sözlüğü, aday motoru, kimlikler, etiketler ve eski sonuçlar değişmez. Model puanlama, A1–A2–A3 eğitimi, kalibrasyon, ağ, DEV ve kapalı TEST kullanılmaz.
