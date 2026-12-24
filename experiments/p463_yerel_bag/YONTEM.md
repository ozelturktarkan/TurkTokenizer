# P463 · Zarfın yerel başı ve olumsuz ettirgenler

## Sabit beklentiler

[P462 incelemesinden](../p462_ettirgen_ilgec/KOSU-INCELEMESI.md) gelen beş zarf konumu üç ayrı kalıptadır. İki “kapatamaz” cümlesi aynıdır. İki “kapanır” cümlesinde devam bölümleri farklıdır. Bir kalıbın uyumu için bütün geçişler uymalıdır. Beklentiler (yerel kayıt) ajan taslağıdır. Bağımsız ilişki etiketi bulunmuyor.

| Zarf adresi | Kalıp | Beklenen yerel baş | Bağlacın yanı |
|---|---|---|---|
| 2.1.5531/11 ve 2.1.5537/11 | kapatamaz veya yeniden başlatamaz | başlatamaz | sağ |
| 2.1.5532/11 ve 2.1.5538/11 | kapanır veya yeniden başlarsa | başlarsa | sağ |
| 2.1.5511/10 | yeniden başlamış veya kapanmışsa | başlamış | sol |

## Algoritma ve ölçüm

[Tarama](izler.py) P453’ün 84 cümlesinde noktalama ve grup sınırlarını korur. 1.220 sözcüğün adayları kayıtlıdır. [Yerel bağ işlevi](bag.py) yalın zarf adayı olan her birime uygulanır. Hedef yazımları, adres listesi ve kaynak tercihleri bu işleve girmez. “Yeni + adlaşma + ayrılma” yolu tek başına zarf kanıtı vermez. 54 önceki kontrol ve P416’nın üç yazım ve 52 eski aday eksikliği adresi ayrıdır.

1. **İlk çekimli fiil** basit karşılaştırmadır. Sağa en çok altı birim bakılır. Bir bağlacı geçebilir. Noktalama, zarf-fiil, eksik aday, grup veya kontrol sınırında durur. Yalnız baş adresi ölçülür.
2. **Yerel çekimli fiil** için zarfın iki yanında en çok altışar birim içinde görülen ilk sınırlar bulunur. Birinde tek bağlaç, diğerinde cümle sonu veya başı, noktalama ya da zarf-fiil gerekir. Engel, eksik girdi veya iki bağlaç varsa karar ertelenir. Karşı yanda bağlaca bitişik çekimli fiil aranır. Zarfın yanında tam bir çekimli baş konumu olmalıdır. Baş zarfı izler ve öbeği bitirir. Araya en çok bir yalın zarf girebilir. Aynı konumda birden çok aday bulunabilir. İki başta kip ve kişi uyuşan yollar karşılaştırılır. Kipten sonraki koşul ek fiili `COP_COND` ayrı tutulur. K09.3’ün `TAM_COND` dalı çağrılmaz.
3. **Yerel bağ ve sıfat-fiil desteği** aynı adres kararını korur. Sol tarafta üçüncü tekil öğrenilen geçmiş ve karşıda öğrenilen geçmişle koşul ek fiili varsa aynı kök, başlangıç türü ve ek dizisinin sıfat-fiil karşılığı da kaydedilir. Kaynak “başlamış” için `PART_MIS` ve sıfat sonu içerir. Ek yol ancak mevcut P21 adayları içinden gelir. Bu dar ek kanıtın katkısı kaynak çifti sütununda görülür.

P416’daki K18.1 yalnız `yan_cumle_siniri` ve `yerel_bas_tek` birlikte çıkarıldığında çağrılır. Bu dal ilişki bildirir. Bağlaç, taraf, yerel ve karşı baş adresleri birlikte sınanır. Kaynak çifti zarf ile yerel başın anahtarlarını, karşı baş desteği üçüncü anahtarı ayrıca ölçer. Tek baş konumu ile tek morfolojik yol ayrı sayılır. Diğer 11 “yeniden” ve hedefler dışındaki bütün yerel öneriler ayrıca kaydedilir. Uzak zarf bağlantıları bu dar koşulların dışında kalabilir.

## Olumsuzluk ve koruma

[Düzeltilmiş K18.2 kodu](paylasilan.py) P462 işlevinin sürüm adına ve `NEG` yerine `POLARITY_NEG` kullanılmasına izin veren bir dosya karşılaştırmasıyla sabitlenir. Eski ve yeni işlevler aynı fiziksel adaylarda karşılaştırılır. Altı kaynak yolu iki “kapatamaz veya yeniden başlatamaz” çifti ile “oluşturamaz veya değiştiremez” çiftinden gelir. Son çiftte “yeniden” yoktur. Bunlar iki eylemin tek ortak nesne bağlantısı sanılmasına karşı kontrol sağlar. [Yapay sınamalarda](kontrol.py) ayrıca iki belirtili nesneyi yöneten olumsuz bir ettirgen fiil bulunur.

[Ölçüm](olcum.py) tarama kapandıktan sonra P462’nin yedi önerisini baş, görev, adaylar ve ek kanıtlarla karşılaştırır. Önceki beş kaynak üçlüsü, iki P317 desteği, ayrı eylem ve sayılan ad kontrolü korunur. 38 bağlacın tümündeki değişimler izlenir. P460’ın 11 ana ve sekiz karşılaştırma konumu ile önceki izler taşınır. [Denetim](kosu_denetimi.py) kayıtları ve makbuzları karşılaştırır. Hazırlık aşamasında tarama veya yapay sınama yapılmaz.

Koşu P21’i, etiketleri, üretimi ve eski deneyleri değiştirmez. A1–A2–A3 eğitimi, kalibrasyon ve kapalı TEST kullanılmaz.
