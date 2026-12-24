# P426 · İlgi eki ile ilgeç yolunun karşılaştırılması

[Biçim denetimi](ilgec.py) · [Karşılaştırma](incele.py) · Kurma kontroller (yerel kayıt) · [Sınamalar](kontrol.py)

## Ön inceleme

| TRAIN adresi | Bağlam | İncelenen yapı |
|---|---|---|
| 1.2.775/4 → 7 | açıklamak için biraz konu dışına | -mak, araya giren iki sözcük |
| 1.3.142/13 → 14 | yeltenmemesi için onu | Olumsuzluk, -me ve üçüncü tekil iyelik |
| 1.4.428/4 → 5 | söylediğim için beni | -DIK ve birinci tekil iyelik |
| 1.8.386/7 → 8 | yansıtmadıkları için başlarına | -DIK, çoğul veya iyelik seçenekleri, sağda yönelme |

[P420’nin ilgeç uyarısı](../p420_tamlayan_turu_kisi/uyum.py) önceki sözcükte mastar, ilgeç adayının hemen ardından iyelikli baş ve bu başta aynı kökten bir belirtme yolu arıyordu. Yeni denemede sağ başın hâli veya aradaki sözcük sayısı tek başına engel oluşturmaz. Bitişik ve aralıklı sonuçlar ayrı sayılır. Sağ başa giden mevcut ilgi yolu ile sol sözcüğün yalın ilgeç alternatifi birlikte bulunmalıdır.

## Kaynaklar ve sınırlar

Adresler P425 denetim kaydından sabitlenir. Ham sözcükler ve bağ çiftleri aynı koşunun baglar.jsonl dosyasından gelir. Adaylar P11 TRAIN önbelleğinde aynı yazımla bulunur. P21 fark satırı varsa P11’in yerini alır. Seçilen her çiftin ilgi ve baş anahtarları bu önbellekle doğrulanır. Aday üretimi yapılmaz.

Karar işlevinde yüzey listesi, eski etiketler veya adres istisnası kullanılmaz. Yalnız hedefin hemen solundaki tam hizalı P21 birimi okunur. Farklı grup, kontrol adresi, eksik arama, noktalama veya korunmuş aralık üzerinden atlama yapılmaz. P417’nin üç yazım ve 52 aday eksikliği kontrolü ayrı tutulur.

## Beş sütun

| Sütun | İlgi varsayımı için ek askı koşulu |
|---|---|
| EK | P425’te eşgüdüm engeli kaldırıldığında P423 sonrasındaki kayıtlı başlangıç |
| MAK | Önceki sözcükte en az bir yalın -mak / -mek yolu |
| ANY | En az bir adayın dış katmanında geçerli fiilimsi yapısı |
| COMMON | En az bir tam yol ve aynı biçim olayının diğer bütün adaylarda da bulunması |
| ALL | Bütün kanonik adayların aynı türden geçerli dış yapıyla bitmesi |

Mastar yolu adla ve INF_MAK olayıyla bitmeli. VN_MA, PART_DIK ve PART_FUT için aynı adayda isteğe bağlı adlaşma ve çoğul sonrasında açık iyelik aranır. Son tür ad ya da sıfat olmalı. Dış hâl, ek fiil veya daha ileri türetim varsa o yol tam tanık sayılmaz. COMMON bu yolları ancak aynı olay içeride kalmışsa ve başka bir tam tanık varsa hesaba katar. Bu ölçüm daha gevşek bir karşılaştırmadır. Tek başına ilgeç yorumu kanıtlamaz.

Her sütun EK’den ayrı başlar. Önceden askıdaki 15 bağlantı yeniden açılmaz. Yeni askılar 128 açık varsayım üzerinden sayılır. Birden çok uygun aday birden fazla bağlantı üretmez. Aynı P21 bağlam imzası ve aynı iki birim sırası tekil sayımda bir kez yer alır.

## Koruma sınamaları

“Bizim düşüncemiz” ve “teröristlerin liderlerini” P425’teki iki diğer doğal inceleme adayıdır. Yeni uyarının bu iki bağı etkilemediği kontrol edilir. “İçin rahat olsun” ve “Su için” örneklerinde sırasıyla ikinci tekil iyelik ve ikinci çoğul emir yolu korunmalı. “Senin için” zamir bağlamı, “Çalışmak için” mastar, “Yemek için” ad ve mastar yarışması kontrolüdür. Bunlar ayrı kurma kesitlerdir. Yolların bulunması doğru okumanın otomatik seçildiği anlamına gelmez.

Bu çalışma ajan taslağıdır. Geliştirme verisindeki kapsam ve karar farklarını ölçer. Önceki engeli kaldırmaz, P21 adaylarını silmez ve üretim kararını değiştirmez.
