# P470 · Koşul, zorunluluk, yardımcı fiil ve kaçınılmazlık

P465’in beşinci dörtlüsünde üç yeni dal ve P469’da kontrol olarak doğrudan kanıt alan K13.5 var. Bu pakette 44 ana konum ve altı ayrı karşı örnek bulunuyor. Ham sözcük dizileri karşılaştırıldığında 50 farklı kayıt var. P435’in TRAIN arşivindeki ana örneklerin 40’ı ranker_fit, ikisi fit, biri threshold ve biri assessment grubunda. Hepsi geliştirme verisidir. Bölümler birleştirilerek bağımsız başarım iddiası kurulmaz.

| Dal | Ana konum | Tam ilişki için aranan kanıt |
|---|---:|---|
| K09.3 | 6 | TAM_COND, ayrı sonuç yargısı ve koşul veya ödünleme türü |
| K10.1 | 10 | Mastar, zorunluluk, kişi ve varsa yardımcı fiilin adresi |
| K10.2 | 25 | 21 “ederken” ve dört “dikkate al-” bağlamında yardımcı fiil ve adın adresi |
| K13.5 | 3 | İki bilinen “düşünmeden” kalıbı ile yeni “bakmadan duramayan” örneği |

K09.3 için P298’in iki “duysa” ve bir “Duysanız” önerisi üç ek örnekle karşılaştırılır. “Bile” ve “de” sonrası ödünleme ayrıca izlenir. “Gelirse” içindeki geniş zaman ve koşullu ek-fiil aynı yapısal yolu vermediğinden ayrı kontroldedir. Bu kontrol anlamsal koşulu reddetmez.

K10.1 yalnız ilişki bildirir. Kişi, yardımcı fiil ya da yüklemden çıkarılır. Yakında açık birinci veya ikinci kişi zamiri bulunursa çelişki denetlenir. Açık özne olmayan örneklerde kişi uyumu varsayımı, gerçek eyleyiciyi kesinleştirmez. Eksiz cümle sonu için üçüncü tekil varsayımı kaydedilir.

K10.2’de ad ve et- için ölçü ve fiyat bağlamları elenir. Ayrıca bir tümleç veya zarf-fiile eşlik eden ayrı yargı aranır. Al- için sınırlı yönelme tabanları ve belirtili nesne aranır. Bu ipuçları bütün birleşik fiilleri kapsamaz. P325’ten gelen 21 konumda daha önce zaman bağı incelenmişti. Burada fiilin soldaki adla bağı ölçülür. “Dikkate alma” için kaynak eylem adıdır. Olumsuz emir ayrımı açık kaldığı için tek fiziksel tercih atanmadı.

K13.5’te olumsuz yeterlik, durabilme ile olanaksızlık ve olumsuz yeterlik sıfat-fiili karşılaştırılır. İki eski örneğin tekrar ölçümü yeni bağımsız kanıt sayılmaz. Karşı örnekler “duydun”, “yalnız kaldı”, “Gündemde kalayım”, “gelirse”, “gelmeden … yapamam” ve “komut uygulamadan … kapatır” biçimleridir.

## Ölçüm sınırı

Tarayıcı girdiler.json, mevcut P21 adayları ve P416 kurallarını kullanır. Gerekirse P453 yordamı donmuş P21 ile eksik yazımlara bakar. Önceden kaydedilen beklenen adres, etiket ve tercihler taramadan sonra açılır. P416’nın üç yazım ve 52 aday eksikliği adresi kapsam dışındadır. Adaylar korunur.

Görev, ilk adres, tam ilişki ve ilk dayanağın kaynak yolu ayrı ölçülür. K10.1’in on konumu fiziksel paydadan ayrılır. Tercih uyumu yalnız önceden tercih atanmış ve bu adayın bulunduğu konumlarda hesaplanır. Hedef dışı öneriler ve karşı örneklerdeki öneriler ayrı gösterilir.

## Geçmiş karşılaştırmaları

- P469’un 399 biriminde eylem dayanakları denetlenir. Başlangıç 20/22 tam adres ve 18/22 kaynak eylem yolu desteğidir. Mastar veya fiilimsiden sonraki ilgeç, sıfat ve ol- birleşimi, iyelikli eylem adı ve gerek- yüklemi denetlenir. Virgüllü uzun sırada tek açık yardımcı yargı aranır. İki kalıp kontrolü ayrıca korunur.
- P468’in 2.768 biriminde P469 sonundaki 79/152 eşleşme referans alınır. İyelikli sıfat-fiil ile zaman adı ve bulunma hâlli koşullu ek-fiil araştırılır. “Anlaşamadığım” ve “oralardaysanız” için eski adresin yanı sıra kaynak dayanak yolu ayrıca denetlenir. “Kayıptır” ve ek değişiklikler izlenir.

Aynı adres farklı görevlerde tekrar görülebilir. Üç grubun paydaları toplanmaz. Eksik adaylar seçici hatası sayılmaz. Etiket değişikliği, model eğitimi, kalibrasyon, üretim değişikliği ve kapalı TEST yoktur.
