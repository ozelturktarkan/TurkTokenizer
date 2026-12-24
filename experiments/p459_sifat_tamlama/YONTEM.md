# P459 · Aynı öbekte K01.1 ve K03.3

## Önceden ayrılan örnekler

[P458 incelemesinde](../p458_belirtisiz_tamlama/KOSU-INCELEMESI.md) sol sözcüğün türü yüzünden 25 konum ertelendi. Bunların 19’unda yalın ad ve sıfat birlikte mümkün. Geri kalan altı konumda sıfat adayı bulunmuyor. Bu altı konumu ayrı tutuyoruz.

| Sol ve sağ taban ya da öbek | P458 ana ertelemesi | Ek konum |
|---|---:|---:|
| günlük + dosya | 10 | 0 |
| günlük + veri | 1 | 0 |
| geçmiş + veri | 1 | 0 |
| güvenlik + günlük | 0 | 3 |
| eski sürümlerinde, son sürümünde | 0 | 2 |
| bir yıllık geçmişini | 0 | 1 |
| tek başına | 0 | 1 |
| Toplam | 12 | 7 |

Hedefler (yerel kayıt) 14 cümlede 19 konumu kapsıyor. Sol kaynak anahtarının son türü 15 sıfat ve dört ad. Bu dağılım, sözcük etiketleriyle uyumu ölçmek içindir. İyelikli bir başın varlığı sol sözcüğün türünü tek başına belirlemez. Öbek ilişkisi bağımsız biçimde etiketlenmedi.

## Ortak algoritma

[Tarama](izler.py) P453’teki 84 cümleyi ve P458’in 1.220 sözcük izini kullanır. [Karar işlevi](bag.py) hedef adres listesini veya kaynak anahtarlarını okumaz. Uygun konumları P458’in öbek sınırından geçen, solunda hem sıfat hem yalın ad adayı bulunan çiftlerden çıkarır. Sözcükler yan yana ve aynı grupta olmalıdır. Eksik adaylar, noktalama ve ayrı kontrol adresleri üzerinden bağlantı kurulmaz.

P416’nın K01.1 dalı sol sözcükte sıfat yollarını, K03.3 dalı sağda üçüncü kişi iyelikli ad yollarını sınar. İki varsayım da aynı sağ baş kümesini kullanır. Ad varsayımında solda yalın ad yolu aranır. Karşılaştırma fiziksel yolları değiştirmez.

| Koşul | Öneri için aranan kanıt |
|---|---|
| Sıfat varsayımı | Soldaki bütün sıfat yollarını sağ başla eşleştirir. |
| Ad varsayımı | Soldaki yalın ad yollarını aynı sağ başla eşleştirir. |
| Yerel | Doğrudan sıfatın hemen önünde zarf adayı da olan “en”, “daha” veya “pek” bulunur. |
| Ortak | Yerel kanıta ek olarak aşağıdaki iki örüntüyü sınar. |
| Geniş | Ortak kuralın açık bıraktığı konumlarda daha zayıf iki varsayımı ayrıca ölçer. |

İlk iki satır karşılaştırma içindir. Son üçünde sayı adayı ile FOR türetimi birlikteyse ölçü öbeği, sol zarf adayı ile sağ yönelme hâli birlikteyse kalıp ihtimali nedeniyle karar ertelenir. Böylece “bir yıllık” ve “tek başına” ayrıca izlenir. Derece zarfı bulunup doğrudan sıfat yolu bulunamazsa da karar ertelenir.

- **Ad için** soldaki bütün sıfat okumalarının ad veya özel addan yalnız FOR ile türemesi ve aynı kök çiftinin başka bir cümlede farklı dış hâlle görülmesi aranır. Doğrudan sıfat adayı varsa bu tekrar yeterli sayılmaz.
- **Sıfat için** aynı sol kökün farklı iki başla kurduğu “X H₁ ve/veya/yahut X H₂” dizisi aranır. Bağlaç adayı, ortak dış hâl ve ortak çekim dizisi gerekir. Her iki solda doğrudan sıfat yolu, başka bir cümlede de aynı kökten doğrudan sıfatın ardından “ol + CONV_ARAK” çözümlemeli “olarak” bulunmalıdır.
- **Geniş karşılaştırmada** doğrudan sıfat yoluna ek olarak başka başla kullanım ve “olarak” tanığı birlikte aranır. Diğer olasılık aynı başın başka bir doğrudan sıfatla derece zarfı altında görülmesidir. Bu koşuldaki kazanç ve kayıplar ana karardan ayrı gösterilir.

Dış dayanaklarda hedef cümleyle aynı içerik dışlanır. İçerik karşılaştırması Türkçe küçük harfe dönüştürülmüş birim dizisine dayanır. Aynı içerik her kanıt türünde bir kez sayılır. Ortak ve geniş koşullar için her dış cümlenin kanıtı bütün alanlardan birlikte çıkarılır. Seçilen dal değişirse o konum ve dayanak adresi kayda geçer. Aynı cümledeki bağlaç düzeni yerel kanıt olarak kalır.

## Ölçüm ve koruma

[Ölçüm](olcum.py) doğal izler kapandıktan sonra seçilen 19 konumu hedeflerle karşılaştırır. Tür uyumu, sol anahtar, sağ anahtar, iki anahtarın birlikte bulunması ve iki tarafta yalnız birer yol bırakan tam uyum ayrı sayılır. Ertelemeler ve yanlış tür önerileri açıkça gösterilir. Gruplar hem 12 + 7 hem 15 + 4 biçiminde raporlanır.

İki “güvenlik günlüğünü” kaydında sağ kaynak yolu fiziksel adaylarda vardır, ancak P458’in doğrudan ad başı kümesinin dışında kalır. Bu fark A1 eksikliği sayılmaz. Üç teknik ad için P349’un önerdiği yol ayrı ölçülür ve kaynak uyumuna eklenmez.

- P458’in üç “performans verilerini” eşleşmesi, 22 ek önerisi ve hedef dışındaki tüm kararları korunur. Altı eski sayı üçlüsünde her yolun fiziksel varlığı denetlenir.
- “Günlük verileri kaynağına” ve “performans verilerinin görsel bir temsilini” için dış baş ve kapsam izlenir. “Tarihin verilerini”, önceki 51 kontrol, üç yazım ve 52 eski aday eksikliği hedeflere katılmaz. İki “belirtmedikçe” sınır kaydı açık tutulur.
- Kullanıcının koşusunda [45 yapay sınama](kontrol.py) ve [makbuz denetimi](kosu_denetimi.py) bulunur. Önceki deneyler tekrarlanmaz.

Tek TRAIN belgesindeki bu çalışma ajan taslağıdır. Kural tasarımında bu örnekler görüldü. Bağımsız başarı iddiası yoktur. P21, kaynak etiketleri, üretim ve bütün adaylar korunur. Eğitim, kalibrasyon ve kapalı TEST kullanılmaz.
