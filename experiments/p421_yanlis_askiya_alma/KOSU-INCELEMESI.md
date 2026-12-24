# P421 · Koşu incelemesi

17 Aralık 2026 koşusu · 18 Aralık 2026 incelemesi · Koşu (yerel kayıt) · [Beş ilişki](kosu_incelemesi.json) · Aday izleri (yerel kayıt) · [Denetim makbuzu](kosu_inceleme_makbuzu.json)

**P420, kendisine ulaşan üç doğru bağdan birini yanlışlıkla askıya aldı.** “Evin kapısı”nda yalın ad alternatifi ve bitişiklik birlikte yeterli sayılmış. İki doğru bağ varsayım olarak kaldı. Dördüncü doğru bağ daha önceki kapsam denetiminde durdu.

| Örnek | P419 sonundaki ilişki | P420 birlikte | Bağ varsayılınca P416’da beklenen çift |
|---|---|---|---|
| A · Evin kapısı açıldı. | Açık | **Yanlış askıya alma** | Var |
| B · Evin o kapısı açıldı. | Açık | Korundu | Var |
| C · Benim suç duyurum. | Açık | Korundu | **K04.2 eledi** |
| D · Benim → bulunmamı | Kapsam engeli | Denetime girmedi | Sınanmadı |
| D · Benim → duyurusunda | Açık, yanıltıcı | Yerinde askıya alma | Yanıltıcı aday çifti var |

P416’nın koşullu aday karşılaştırması ile P420’nin ilişki durumu ayrı kayıtlardır. Olumlu örneklerden yalnız B’de ilişki açık kalırken beklenen iki anahtar da koşullu karşılaştırmadan geçti. Bu bulgu otomatik seçim veya genel doğruluk ölçümü sağlamaz.

## A ile B arasındaki fark

İki metinde de “Evin” için aynı dört, “kapısı” için aynı tek aday var. Kayıtlı ilişki de iki metinde aynı. “Ev” ilgi hâlinde, “kapı” üçüncü tekil kişi iyeliğinde. Ayrıca sözlükte “evin” biçiminde yalın ad adayı var.

- A’da adlar bitişik. T denetimi `bare_compound` gerekçesiyle bağı durdurdu. K tek başına korudu.
- B’de araya “o” girdiği için bitişiklik koşulu sağlanmadı. Üç denetim de bağı korudu.
- [P420’de](../p420_tamlayan_turu_kisi/KOSU-INCELEMESI.md) “dizin hizmeti” için aynı gerekçe, “diz + ilgi” yorumunu yerinde askıya almıştı. Bu iki durumda yalın ad ve bitişiklik aynı sonucu veriyor. Beklenen yorumlar farklı.

## C · Kişi koşulunun etkisi

P21, “duyurum” için iki anahtar üretti. Biri “duyuru” adının birinci tekil iyelikli biçimi, diğeri yalın “duyurum”. “Benim” zamiri ile birinci tekil iyelik uyuşuyor. P420 bu bağlantıya dokunmadı.

[P416 kurallarında](../p416_ortak_morfolojik_kurallar_archive/kurallar.json) K03.2 altı iyelik biçimine izin veriyor. Dış hâl bulunmadığı için K04.2 de devreye giriyor. Bu dal yalnız üçüncü tekil ve çoğul iyeliğe izin verdiğinden beklenen birinci kişi yolu eleniyor. Kayıtlı sonuç `unsupported_reading`. Buradaki sorun aday yokluğu veya P420 kaybı olarak sayılmamalı.

## D · Yanıltıcı yakın bağ ve doğru uzak bağ

“Benim suç duyurusunda bulunmamı…” ifadesinde yakın baş “duyurusunda” üçüncü kişi iyeliği taşıyor. Ad okumasıyla kurulan yakın ilişki, birinci kişi zamiri ve “bulunmamı”daki birinci tekil iyelik birlikte görülünce askıya alındı.

Doğru uzak baş için P418’de iki uyumlu çift var. İkisi de birinci tekil iyeliği gösteriyor. Biri “bulun-” kökü, diğeri “bul-” ve edilgen çatı üzerinden geliyor. Fiilimsi, aradaki iyelikli öğe, birden fazla baş ve açıklanamayan ara öbek uyarıları P419’da sürdü. P420 bu iki yolu yakın bağı değerlendirirken görebildi. Uzak bağı açmadı. Aynı kişiyi gösteren iki çözüm iki bağımsız kanıt sayılmamalı.

## P422 önerisi

İlk öncelik, bu koşuda ölçülen yanlış askıya alma. “Evin kapısı” ve “Evin o kapısı” olumlu kontrolleriyle “dizin hizmeti” karşı örneğini birlikte tutalım. Yalın ad alternatifi varsa bunu önce bir uyarı olarak kaydedelim. Bağı askıya almak için ayrıca belirtisiz tamlama yorumunu destekleyen, sözcük adına bağlı olmayan bir bağlam kanıtı arayalım. Aday sayısına, büyük harfe veya tek bir sözcüğe göre istisna tanımlamayalım. Bağlam iki okumayı ayıramıyorsa bunu ayrıca raporlayalım.

P420’de korunan 22 hedef ile 10 hedef dışı ilişkiyi de izleyelim. K04.2’nin kişi kapsamını ve fiilimsiye uzanan bağlantıyı ayrı değişikliklerle sınamak hangi iyileştirmenin nereden geldiğini görmeyi sağlar. P422 başlatılmadı.

## Kayıt güvencesi

[Hazırlık](preparation.json) ve [koşu makbuzuna](runs/20261217T205731343689Z/receipt.json) bağlı 90 kaynak, 13 paket dosyası, dört koşu çıktısı ve 14 sayım sınaması doğrulandı. Dokuz farklı yazımın sekizi önbellekten geldi. “Duyurum” için kararlı P21 çalıştı. Dört metinde de aday aramaları tamamlandı. [Kayıt denetimi](kosu_denetimi.py) deney modüllerini çağırmıyor. Kararlı sürüm, geçmiş kayıtlar, modeller ve eğitim etiketleri korundu. Kapalı TEST kullanılmadı.
