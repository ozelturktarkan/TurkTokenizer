# P479 · İki görevde ortak fiziksel yol

**24 çift görevli adreste 21 tek yol ve 3 çoklu yol.** Çelişki sayısı 0. Kalan durumlar için çiftler tablosuna bakın.

Ortak küme 24/24 adreste iki görevin ajan tercihlerini, 3/24 adreste iki kaynak yolunu destekledi.

| Soru grubu | Adet | Tek yol önce → sonra | Çoklu önce → sonra | Tercih desteği kaybı | Kaynak desteği kaybı |
|---|---:|---:|---:|---:|---:|
| Çift görevler | 48 | 24 → 42 | 24 → 6 | 0 | 0 |
| Tek görevli çoklu kontroller | 29 | 0 → 0 | 29 → 29 | 0 | 0 |
| Tüm sorular | 389 | 304 → 322 | 53 → 35 | 0 | 0 |

365 adreste 20 sorunun destek kümesi daraldı. Çiftler dışında en az iki etkin görev bulunan 2 adreste 0 daralma var. Bütün izlerde 0 açık çelişki bulundu. 31 yapay sınama geçti.

İlişki kararları sabit. 383 uyum ve altı açık soru korunuyor. Tek aday kalması etiket doğruluğu kanıtı değildir. Kaynak ve ajan desteği yalnız eşleşen ve hedef yolu izlenen sorularda sayılır. Önceden incelenmiş TRAIN kayıtları kullanıldı. Eğitim, kalibrasyon, kapalı TEST ve üretime aktarım yok.

24 çift (yerel kayıt) · 389 soru (yerel kayıt) · 29 kontrol (yerel kayıt) · Altı açık (yerel kayıt) · Diğer çakışmalar (yerel kayıt) · Karşılaştırma (yerel kayıt) · Sınamalar (yerel kayıt) · [Sonuç](runs/20261220T180330045580Z/result.json) · Girdiler (yerel kayıt) · Kararlar (yerel kayıt) · [Makbuz](runs/20261220T180330045580Z/receipt.json)
