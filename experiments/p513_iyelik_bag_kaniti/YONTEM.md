# P513 · Yöntem

## Başlangıç ve veri ayrımı

[P512](../p512_tamlayan_zarf_bagi/KOSU-INCELEMESI.md) koşusu `20261221T215019654806Z` sabit. 807 TRAIN adresinde 538 farklı yüzey yazımı bulunuyor. Bunların 231 konumunda kişi dışında eş olan ikinci ve üçüncü tekil iyelik çiftleri var. 12, 4 ve 2 konumluk ana gruplar ayrık. Diğer 213 konumda P512’nin 51 uyumu, 10 uyuşmazlığı ve 152 çekimserliği var.

[Tarama](izler.py) P512’nin dondurulmuş sözcük dizilerini, tam adayları ve [P511 kişi çiftlerini](../p511_bulunma_iyelik/YONTEM.md) okur. Hedefin solunda en çok beş, sağında iki sözcük bulunur. [Ek ipucu](bag.py) yalnız bu pencere, sıra ve adaylardan çıkar. Adres, grup, kaynak etiketi, eski seçici kararı, önceki uyum ve ajan notları bu işleve verilmez. P512’nin dolu veya boş kişi alanı daha sonra birleştirmede kullanılır.

Kişi izleri ve girdi özeti sabitlendikten sonra [ölçüm](olcum.py) kaynakları, geçmiş seçimleri ve 18 ajan notunu (yerel kayıt) eşler. [Son denetim](kosu_denetimi.py) makbuzu, kişi durumlarını, adresleri ve ek karşılaştırmalarını kayıtlar üzerinden kontrol eder.

## Bağlam ipuçları

Hedefte iki kişi için aynı ad, aynı olay sırası ve son tür gerekir. Özgün adaylarda da iki kişiye ait aynı dış hâl aranır. Soldaki adın ilgi okuması bulunmalı. Eksiz zarf adayı, ilgeç veya yalın ad rakibi, önceki kişi zamirinin belirsiz kapsamı ve rakip iyelikli fiilimsiler yeni öneriyi sınırlayabilir. Her ipucu bir olasılık olarak raporlanır.

- Belirtme hâlinde işaret zamirinin ilgi okuması ve yüklem birlikte aranır. “de / da” bağlacı araya girebilir. Yüklemin öznesinin kişisi doğrudan iyeliğe aktarılmaz.
- İlgiyi izleyen bağlaç ve üçüncü tekil iyelikli araç hâli iç içe tamlama için ipucu sağlar.
- Virgül sonrasında aynı dış hâl ve iyelik görülebilir. Tekrarlanan bağlaçla sıralama ayrıca izlenir. Tek başına virgül yeterli sayılmaz.
- Yönelme ardından ilgeç ve yüklem, belirtme ardından yönelmeli ad ve zarf-fiil, ayrılma ardından sıfat-fiil ve çoğul ad birliktelikleri ayrı kaydedilir.
- Eksik aday yerine yeni çözüm üretilmez. Kural parantezi veya pencere dışını aşmaz. “Basın” yazımı değiştirilmez.

## Dört ölçüm ve sınırlar

1. Yakınlık ölçümü P512’de aynı adresler için kaydedilen öneriyi kullanır.
2. P512 ölçümü önceki bağ kuralının kayıtlı önerisini kullanır.
3. Ek ipucu P512 önerisinden ayrı ölçülür. Tek başına yalnız üçüncü tekil önerir veya çekimser kalır. P512’de farklı kişi varsa çatışma raporlanır.
4. Birleşik P513 mevcut P512 önerilerini korur. Yeni bir kişi yalnız P512’nin ertelediği, yakınlığın üçüncü tekil önerdiği, zarf engeli ve sağda fiilimsi rakibi bulunmayan konuma eklenir. Bu yüzden mevcut uyumların korunması tasarım gereğidir. Önceki uyuşmazlıklar da görünür kalır.

12 erteleme, yakınlığın kaynakla uyumu bilinen üçüncü tekil örneklerden seçildi. Buradan bağımsız doğruluk veya ikinci ve üçüncü kişiyi ayırma başarısı çıkarılamaz. Karşılaştırmadaki ek ipucu sayısı, çatışmalar, yeni uyum ve uyuşmazlıklar ayrıca izlenir. Dört bağlam kontrolünde eski sağ baş ile yeni kişi önerisi ayrı sütunlardadır.

İki türetme örneğinde kaynağın P21 listesinde bulunması, P510’da o anahtardan ad görünümüne doğrudan bağlantı, son iki olayın ara türleriyle birlikte eşitliği ve son tür ayrı kontrol edilir. Yalnız ek uyuşması doğrudan uyum sayısına eklenmez. Özgün anahtarlar ve aday listeleri değiştirilmez.

89 kayıtlı seçim ve 69 doğru anahtarın korunması model başarımı ölçmez. Eksik kaynak adayı seçici hatasına yazılmaz. [P21](../early/P021/README-STABLE.md) ve 345.127 kimlik sabit. P503 eğitim kararı (yerel kayıt) sürüyor. Model puanlama, kalibrasyon, eğitim, etiket değişikliği ve kapalı TEST yok.
