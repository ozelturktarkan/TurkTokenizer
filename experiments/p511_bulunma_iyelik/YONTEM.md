# P511 · Yöntem

## Birim ve sabit dayanak

[P510](../p510_kok_siniri_cekim/KOSU-INCELEMESI.md) koşusu `20261221T204941880735Z` ve inceleme makbuzu sabit. 807 adres, 538 yüzey yazımı, 89 eski seçim. P508 aday önbelleği, P510’un TDK desteği alan ad görünümleri ve mevcut TRAIN bağlamları yeniden kullanılır. Sözlüğe yeni sorgu gönderilmez.

1. [Kişi karşılaştırması](kisi.py) iki okumada aynı ad, olay sırası, ara türler ve son türü arar. Yalnız bir iyelik olayı bulunmalı. Tek fark `POSS_2_SING` ile `POSS_3_SING` olmalı.
2. Eşleşen zincirde `CASE_LOC` varsa konum ana gruptadır. İki örnekte ardından gelen `REL_KI_ADJ` de karşılaştırılır. Başka bir yoldaki bulunma tek başına yeterli olmaz. Aynı adreste birden fazla çift tek konum sayılır.
3. [Tarama](izler.py) ham cümleyi ve P510’un otomatik bağlam ipuçlarını doğrular. Yeni kuralların girdileri sözcük dizisi, sıra, kişi çiftleri, komşu adayları ve eski otomatik ipucudur. Kaynak çözüm, model seçimi, inceleme notu ve adres listesi kişi kuralına verilmez. Adres yalnız cümleyi bulmaya ve sonuçları eşlemeye yarar.
4. İpuçları ve girdiler kaydedilip özetleri sabitlenir. [Ölçüm](olcum.py) bu aşamadan sonra kaynakları, önceki karşılaştırmaları ve 19 ajan notunu (yerel kayıt) birleştirir. Son aşamada [makbuz denetimi](kosu_denetimi.py) eşlemeleri ve özetleri kontrol eder.

## Ortak karar sırası

- Yakın kişi zamiri önceliklidir. “Senin” ikinci, “onun” üçüncü tekil ipucu sağlar. Diğer kişiler bu iki seçeneğe zorlanmaz. “Kendi” için P510’un kaydedilmiş dönüşlülük kanıtı kullanılır.
- P510’un yan yana iki özel ad önerisinde iki sözcük de eksiz cins adı ve özel ad olabiliyorsa kişi önerisi geri çekilir. Başlık sınırı olasılığı kaydedilir. Daha önce kaynağa uyan bir ipucunun kaybı da raporlanır.
- Büyük harfli ve kesmeli özel adda ilgi eki aranır. İlgi öncesinde üçüncü tekil iyelik bulunan kurum adları ayrıca izlenir. Önceki diğer ipuçları korunur. Yeni ipuçları için soldaki beş sözcük içinde noktalama veya bağlaca kadar bir tamlayan zamiri görülürse bağ belirsiz bırakılır.
- Cins adlarında ilgi veya üçüncü tekil iyelik ardından ilgi, aynı sözcükte birinci ya da ikinci tekil iyelik rakibi varsa ertelenir. Açık ilgi ve ad içindeki iyelik ayrı gerekçeler alır.
- Yalnız bulunmada, sayı ve listedeki ölçü biriminin ad okuması birlikte aranır. İç tamlamada iki ad, ilkinde yalın okuma, ikincide üçüncü tekil iyelik gerekir. İlk sözcüğün özel ad, ikincinin belirtme veya ikinci tekil iyelik rakibi varsa bu ipucu üretilmez. Bu iki gerekçe dolaylıdır.
- Başka bir kanıt gelmezse önceki çekimserlik sürer. Kural hedef sözcüklere göre dallanmaz. Yeni ipuçları hiçbir adayı silmez veya seçmez.

## Karşılaştırma ve koruma

Başlangıçta 19 konumun yedisinde P510 kaynakla ayrılıyor, 12’sinde öneri yok. 212 karşılaştırmanın yedisinde kaynakla uyum, 205’inde çekimserlik var. Ana grupta 18, karşılaştırmada 192 konumda bağlı kaynak görünümü var. Bağ bulunmayan konumlar paydadan çıkarılmaz.

Kişi ipucunun kaynağa bağlı görünümle aynı olması “uyum”, farklı olması “incele” olarak kaydedilir. İpucu var ama kaynakla bağlantı yoksa “dayanak yok”, ipucu üretilmediyse “öneri yok” yazılır. Yeni, süren, geri çekilen ve yön değiştiren ipuçları ayrı sayılır. `degisimler.tsv` gerekçe veya dayanak metnindeki değişimleri de içerir. “Senin hayranlığına” gibi mevcut ikinci kişi ipuçları ayrıca denetlenir.

89 önerinin özgün anahtarı ve aday listesi kontrol edilir. 69 doğru öneri, 2 + 23 + 44 örtüşmesiyle ayrıca izlenir. Kaynakla çelişen veya dayanağı olmayan yeni ipuçları bu grupta ayrıca sayılır. Anahtarın değişmemesi tasarım gereğidir. Bu sayı bir seçici başarısı ya da güvenli uygulama kanıtı sağlamaz. Aynı TRAIN verisinin tekrar incelenmesi ve ajan notları bağımsız doğruluk ölçümü sağlamaz. P503 eğitim kararı (yerel kayıt) geçerli.
