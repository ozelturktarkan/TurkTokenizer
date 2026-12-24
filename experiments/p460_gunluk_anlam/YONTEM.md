# P460 · Zaman bildiren biçimin öbekteki görevi

## Hangi ayrımı sınayacağız?

[P459’da](../p459_sifat_tamlama/KOSU-INCELEMESI.md) “günlük olarak” cümlesi çıkarıldığında on geniş tür önerisi değişti. P460 aynı sözcüğün ayrı görevlerini izler. “Günlük olarak görme” bir sıklık kullanımı olabilir. “Günlük dosyası” kayıt türü bildirebilir. “Bir günlük” süre gösterebilir. P459’da “günlük” için verilen sıfat veya ad kararından bu anlamları doğrudan çıkarmıyoruz.

| Grup | Kapsam | Konum |
|---|---|---:|
| Ana | günlük + dosya | 10 |
| Ana | günlük + veri | 1 |
| Karşılaştırma | güvenlik + günlük | 3 |
| Karşılaştırma | eski / son + sürüm | 2 |
| Karşılaştırma | bir yıllık geçmişini, tek başına, geçmiş verilerini | 3 |

Hedefler (yerel kayıt) 14 cümlede 19 başı içeriyor. Ana gruptaki 11 baş yedi cümlede. Sıklık ifadesi ve dış ad örnekleri bu sayılara eklenmez. Her konumun adresi sağ başı, incelenen biçim ise sol sözcüğü gösterir. “Güvenlik günlüğünde” gibi örneklerde incelenen sol sözcük “Güvenlik”tir. Sağda teknik ad olan “günlük” ayrı bir görevdedir.

## Ortak algoritma

[Tarama](izler.py), P453’ün 84 cümlesindeki 1.220 sözcüğün adaylarını ve P459’un koşullu K01.1 ile K03.3 öbeklerini okur. [Anlam kararı](anlam.py) hedef adreslerini, kaynak anahtarlarını, grup etiketlerini veya P459’un seçtiği dalı almaz. Önceki iki dış baş, açık ilgi, diğer 51 kontrol ve P416’nın 55 ayrı adresi tanık olarak kullanılmaz. Temas eden öğelerde grup değişimi, eksik aday veya noktalama bağı keser.

1. **Dönem biçimi** için saat, gün, hafta, ay, yıl, sene veya dakika adından FOR olayıyla sıfat üreten yol aranır. Bu koşulu karşılamayan sol sözcükler kapsam dışında gösterilir. Salt yazım benzerliği yetmez.
2. **Sıklık** için dönem biçimi, “ol + CONV_ARAK” çözümlemeli “olarak” ve hemen ardından gözleme veya yinelenen bir etkinliğe uygun fiil kökü aranır. Önünde sayı varsa veya eylem “kaydet” gibi rol belirtebiliyorsa sıklık işareti üretilmez. Bu işaret yalnız bulunduğu konumu açıklar. Sıklık yokluğundan teknik anlam çıkarılmaz.
3. **Ölçü** için “en az / en çok + sayı” veya belirleyici seçeneği olmayan sayı ile dönem biçimi birlikte aranır. Teknik baş da varsa iki okuma açık kalır. Yalnız “bir” hem sayı hem belirleyici olabiliyorsa karar ertelenir. “Tek bir” ve “birden çok” öbekleri için başka bir cümlede aynı iki sözcüğün aynı dış hâlle karşıt miktarı ifade ettiği bir kullanım aranır. Böylece “Tek bir günlük dosyasında” ile “Birden çok günlük dosyasında” birlikte sınanır.
4. **Teknik kayıt** için dosya, veri, kayıt, belge, rapor, arşiv, tablo veya dizin başlarından biri ve aynı biçimin başka bir cümlede ad olarak kullanılabildiğine dair kanıt gerekir. Bunlara ek olarak hemen sonraki teknik eylem, eşgüdümlü iki başın paylaştığı eylem veya aynı öbeğin başka dış hâlle görülmesi aranır. Eşgüdümde başlar farklı, sol biçim aynı olmalı. İki başta aynı belirtme ve çekim dizisi bulunmalı.
5. **Dış ad kanıtının** iki kaynağı var. “Günlükleri veya bir veri kaynağını” ve “günlüklerden veya veri kaynağından” gibi yapılarda çoğul ad ile karşı başın belirtme ya da ayrılma hâli eşleşmeli. “Birden çok günlük görüntülenirken” benzeri sayılan ad için yalın ad adayı ve edilgen teknik eylem aranır. Ad yolu adaylar arasında bulunabilir, sol öğenin türüne yönelik zorunlu seçim yapılmaz.

Bu gelişim denemesinde dönem, baş ve eylem listeleri küçük ve açık tutuldu. Yöntem tüm sıklık veya ölçü anlatımlarını kapsamaz. Özellikle teknik yazışmada günlük rapor gibi biçimler farklı anlamlara gelebilir. Sözcük türü, aday yolu ve anlam birbirinin yerine sayılmaz. Anlam kararı hiçbir yolu elemez.

## Dayanak denetimi

Aynı içeriğe sahip cümleler Türkçe küçük harfe dönüştürülmüş birim dizileriyle ayırt edilir. Hedef cümle kendine dış kanıt veremez. Öbek içi eşgüdüm yerel kalır. Dışarıda bırakılan cümleye ait bütün kanıt alanları birlikte çıkarılır.

- Yalnız yerel koşulda dış dayanak yoktur. Ortak koşul bütün uygun kanıtları kullanır.
- Sıklık cümleleri çıkarıldığında teknik anlamın değişip değişmediği denetlenir. Sıklık aktarımı tasarım gereği kapalı olduğu için bu bir koruma kontrolüdür.
- İki benzer koşut ad cümlesi 2.1.2596 ve 2.1.5605 tek tek ve birlikte dışarıda bırakılır. Sayılan ad cümlesi ve iki tür ad tanığı topluca da çıkarılır. Eşgüdüm sağlayan dış cümleler ayrıca çıkarılır.
- Her tanık cümle için kalan anlam ve gerekçe saklanır. Duyarlılık sayısı anlamı değişen benzersiz hedefleri gösterir. Adres başına kaç tanık bulunduğu ayrı tutulur. 2.1.2597 kendi içindeki iki hedefe dış ad tanığı sağlayamaz.

[Ölçüm](olcum.py) izler kapandıktan sonra 11 ana ve sekiz karşılaştırma konumunu ayırır. P459’un altı ortak kararı, dokuz ek önerisi ve dört açık konumu aynı 19 konumun ikinci bir gruplamasıdır. Sıklık “günlük olarak” konumunda, ölçü “en çok bir yıllık geçmişini” karşılaştırmasında ayrıca izlenir. Kurala bağımsız anlam etiketleri sağlanmadı. Sayılar öneri ve erteleme düzeyindedir.

[Kayıt denetimi](kosu_denetimi.py) önceki yolları, iki dış başı, altı sayı üçlüsünü, üç ana ve 22 ek öneriyi karşılaştırır. Sıfatı olmayan altı eski rakip ve iki “belirtmedikçe” kaydı ayrı tutulur. [52 yapay sınama](kontrol.py) yalnız kullanıcı koşusunda çalışır. P21, eğitim etiketleri ve üretim korunur. Bağımsız değerlendirme, eğitim, kalibrasyon ve kapalı TEST yok.
