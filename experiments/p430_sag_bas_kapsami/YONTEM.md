# P430 · Ortak kuralın kapsamı

[P429 incelemesi](../p429_sag_bas/KOSU-INCELEMESI.md) yedi rakip okuma gösterdi. Bu kez [P424](../p424_train_kapsam/KOSU-INCELEMESI.md) taramasında EK hesabı açık veya destekli olan 3.532 adresin tümü değerlendirilir. P429’un 29 adresi bu kümeden ayrıdır ve regresyon için tutulur. Eğitim verisi yalnız ham sözcük ve belge kimlikleri için okunur. Etiketler kullanılmaz.

P11 TRAIN önbelleği ve P21 farkıyla kayıtlı adaylar yüklenir. P21 metin imzaları ve iki uçtaki uyumlu kökler P424 ile doğrulanır. P427’nin kesintisiz penceresi kullanılır. P428’in bağlam denetiminden geçen çekimli yollar P429’a verilir. P429’daki akış, aday görevleri ve yüklem kayıtları önceki 29 bağda birebir karşılaştırılır. P417 kontrolleri kanıta giremez.

P429 üçüncü kişi iyelikli yolları inceler. Böyle yol bulunmazsa unlinked adıyla kapsam dışında kaydedilir. Uygun yol varken güçlü rakip bulunmaması unresolved olur. Diğer gruplar niteleyici, adıl veya iki olasılığın birlikte görünmesidir. Önceki kararlar değişmez. Yeni yüzey ve aday kökleri yalnız P429’un 29 sağ başına göre sayılır. Benzersiz bağ birimi içerik imzası ve iki birim sırasıdır.

İlk denemede bütün uyumlu çiftlerin kullanılması 2.1.87 kaydında önceki kapsamı genişletti. İlk koşu günlüğü ve hazırlığı saklandı. P424 kökleri tüm uyumlu çiftlerle doğrulanır. Sonra P425’teki gibi P419 witnesses işlevinin iki uçta fiilimsi içermeyen ortak çiftleri kullanılır. Böyle bir tanık kümesi yoksa tam çiftler korunur. Aynı işlem hem ana gruba hem 29 kontrole uygulanır.

Bu yöntem yeni sözcük bulma, doğru kabullerin sayımı veya bağımsız doğruluk değerlendirmesi yapmaz. Model eğitimi ve kalibrasyon başlatılmaz. Kapalı TEST açılmaz.
