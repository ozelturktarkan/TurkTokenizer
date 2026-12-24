# P525 · Ölçüm yöntemi

## Veriler ve kapsam

P524’ün onarılmış, tamamlanmış 20261222T161601201860Z koşusu temel alınır. Hazırlık, P524 inceleme makbuzunu, önceki kaynakları, P21 kilidini, P521 tablolarını ve grupların adreslerini doğrular. Kullanıcı koşusu P501 gözlemlerini ve P508 adaylarını mevcut TRAIN metinleriyle sırayla eşler. P521–P524 yolları aynı adaylar üzerinde yeniden hesaplanır. P524 ile her cümlede uygun konum dizini ve her dolu izin bütün alanları karşılaştırılır. Farkta koşu durur.

27.512 cümledeki 364.498 konumdan 295.907’si uygundur. Ana gruptaki 11.613 konum ve diğer 284.294 konum birlikte sayılır. Önerisiz konumlar uygunluk dizininden sayılır. 100 çelişkinin 11’i ana gruptadır.

Yeni kurallar dört dalın P521 dar kararı başlangıç yolunu değiştirmemiş, tek önerili ve çelişkisiz konumlarında çalışır. Bu yapısal seçimin içinde 1.580 eski yanlış, 5.016 eski doğru ve puanlanamayan 37 konum bulunur. Kuralın girdileri arasında kaynak yolu, seçici tercihi, doğruluk durumu ve değerlendirme listeleri bulunmaz. Kaynaklar izler kapandıktan sonra karşılaştırılır.

P521 dar kararının değiştiği 1.036 konumda P524 önerisi saklanır. Bunların 1.028’i kaynakla eşleşir. Sekiz olası kaynak uyuşmazlığı özgün etiketle puanlanır ve taslak ayrı sütunlarda kalır. 6.044 koruma adresi 5.016 ve 1.028’in birleşimidir. Ana grubun kalan 3.981 konumu 3.933 çoklu, 11 çelişki ve yukarıdaki 37 ölçülemeyen tek öneridir.

## Karşılaştırılacak dört koşul

- **ortak** P524’ün son kararıdır.
- **genis** P521 geniş kuralını yalnızca 6.633 etkin konumda yeniden uygular. Diğer konumlarda P524 kararı geçerlidir. Özgün P521 tablosu ile etkin yolların tamamı karşılaştırılır. Önceki 366 düzeltme, 224 erteleme ve 316 kayıp (147 yanlış, 169 erteleme) kontrol değerleridir.
- **dar25** yalnız güçlü sayılan kanıtla öneri değiştirir.
- **ek25** dar koşula daha zayıf dayanakları ekler. Bu nedenle yeni değişiklik ve kayıp tabloları iki yeni koşulun birleşimini kapsar. Her satırda iki karar ayrı görülebilir.

İki yeni koşulda tek ve izinli bir rakip çıkmazsa mevcut karar korunur. Yeni aday üretilmez. Kök, sözcük türü, ek dizisi ve son tür aynı fiziksel yol üzerinden okunur. Komşulukta P502 öbek sınırları ve birleşme bilgisi kullanılır. Ek pencerede bir sola ve üç sağa kadar gidilir. Noktalama ve tanımlı bağlaçlar bu pencereyi keser. P521 bağlantı bilgisi ayrıca izlenir.

## Dört dal

1. K02.2 belirleyici sonrasında çekimli adın zamir, eksiz ad, sıfat veya eylem adıyla yarışmasını inceler. P508 tam adaylarında bir yazım ve tek çekim türü için tek ad kökü varsa bu çekim türü köke bir kez yazılır. Yalnız çoğul, ilgi, belirtme, yönelme, bulunma, ayrılma ve araç hâli dikkate alınır. En az üç farklı çekim ve eski köke göre en az iki tür farkı güçlü destek sayılır. Bu sayı aday çeşitliliğidir. Gerçek kullanım sıklığı veya sözlük doğrulaması anlamına gelmez.
2. K16.2 aynı fiil kökünde gelecek sıfat-fiili, kişi uyumlu çekimli gelecek ve iyelikli adlaşmayı karşılaştırır. Soru, aktarım ve ilgeç kullanımlarını, ad öbeği rakibini ve yakındaki fiili ayrı izler.
3. K04.2 tamlayan yanında üçüncü kişi iyeliği, belirtmeli zamir, belirleyici, sıfat ve belirtme hâlini karşılaştırır. Sağdaki ad, iyelik ve eylem ile soldaki ilgeç olasılığını denetler.
4. K15.3 benzerlik eki ve niteleme okumalarını eşitlik, eksiz sözlük yolu, özel ad, zarf ve -ınca zarf-fiili ile karşılaştırır. Bu dalda bazı biçim kanıtları baş bağlantısı belirsizken de sınanır.

## Sonuç ve sınırlar

Düzeltme, yanlış tek önerinin tam kaynak yoluyla eşleşmesidir. Eski doğru yolun yanlışa veya sessizliğe dönüşmesi kayıptır. Net değişim düzeltmelerden kayıpların çıkarılmasıyla bulunur. Yanlıştan başka bir yanlışa geçiş, erteleme ve puanlanamayan değişim ayrıca sayılır. Aday eksikleri seçici hatasına yazılmaz. Her dal için değişimin nedeni, eski ve yeni yollar, bağlam ve kanıtlar saklanır.

1.834 kişi, 41 zarf, 257 seçici eşleşmesi, önceki 14 konum, 17 risk, sekiz taslak ve 100 çelişki ayrıca denetlenir. Bu gruplar örtüşebilir. Önceki sapmalar temel satırda görünür. Koruma kaybı olursa sonuçta açıkça gösterilir. Yalnız veri, kapsam ve hesap tutarlılığı hataları koşuyu durdurur.

Kurallar mevcut TRAIN incelemelerinden tasarlanmıştır. Bu ölçüm yeni metinlere genelleme veya bağımsız model başarısı göstermez. Otomatik kabul, etiket düzeltmesi, model değişimi, eğitim, kalibrasyon, DEV veya kapalı TEST kullanımı yoktur.
