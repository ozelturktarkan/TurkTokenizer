# P430 · Geniş TRAIN karşılaştırması

18 Aralık 2026 · Koşu (yerel kayıt) · Tablo (yerel kayıt) · Aday kayıtları (yerel kayıt)

**3.532 bağlantının 3.428’inde üçüncü kişi iyelik adayı var. Bunların 34’ünde bağlamdan destek alan bir rakip bulundu.** 26 niteleyici ve sekiz adıl olasılığı çıktı. Toplam 32 tekrarsız bağ ve 25 belge var. P429’dan taşınan 29 kontrolün tamamında önceki baş ve yüklem izleri eşleşti. Bu kontrollerle ana küme arasında ortak metin imzası yok. Yine de iki küme de geliştirmede kullanılmış TRAIN kayıtlarıdır.

| Gözlem | Bağ | Tekrarsız bağ |
|---|---:|---:|
| Biçimsel rakip | 112 | 109 |
| Hemen sonra ad | 21 | 19 |
| En fazla bir ara niteleyiciyle ad | 26 | 24 |
| Belirtme durumunda adıl ve çekimli fiil | 8 | 8 |
| Son iki ölçütün birleşimi | 34 | 32 |

Bağlam denetimi biçimsel kümeden 78 adresi ayırdı. 3.394 uygun başta desteklenen rakip bulunmadı. Diğer 104 bağlantıda bu üçüncü kişi kuralının önkoşulu yoktu. P424’teki altı destekli bağın hepsi “sizin” ile ikinci çoğul uyumu taşıyor. Bunlara uyarı çıkmaması üçüncü kişi hatalarına karşı koruma kanıtı sağlamıyor.

34 uyarı arasında ilk 29 başta görülmeyen sekiz yüzey var. Bunlar “aksi, ehli, hayali, kırmızı, onu, tarihi, yerinde, çoğu”. Ayrıca dokuz farklı iyelik adayı kökü önceki kesitte yoktu. Bu farklar modelin eğitimde görmediği sözcükleri çözdüğünü göstermez.

## Uyarının yanlış yönlendirebileceği durumlar

- “Ses kartlarının çoğu çift yönlüdür” ve “Bu görevlerin çoğu tek bir kullanıcı…” gibi beş örnekte çoğul tamlayanla uyumlu bir adıl başı da var. Sonraki “çift” veya “tek” sözcüğünün ad adayı bulunması bağın zayıf olduğunu göstermiyor.
- Üç “yerinde” kaydında iyelikten sonra bulunma hâli var. “Dünyanın her yerinde” içindeki tamlama sonraki sözcüğe rağmen korunmalı.
- “Top oyunlarının tarihi çok eski” ile “tarihi bir sınava” birbirinden ayrılmalı. “Dündar’ın en büyük hayali” ve “işinin ehli firmalarla” örneklerinde yerel iyelik ve öbeğin sonraki görevi bir arada bulunabilir.
- “Annesinin onu desteklemesi” gibi örneklerde adıl nesne olabilir. Gerçek baş daha sağdaki fiilimsi olabilir. P430 yeni bir baş seçmedi.

**P431 için öneri** aynı kapsamda iyelikten sonra gelen dış hâli ve çoğul tamlayanla uyumlu iyelikli adıl yolunu karşı kanıt olarak ölçmek. İlk 29 örneği ve geniş kümedeki rakipleri koruma bakımından birlikte incelemek. Ardından açıkta kalan yerel uyum ve sonraki baş sorunlarını ayrı ölçmek.

## Denetim

İlk deneme, P424’ün bütün uyumlu çiftlerini kullanınca 2.1.87 kaydında P429’dan daha fazla yol buldu. P419’un P425’te kullanılan tanık süzgecini her iki kümeye de uyguladım. İkinci denemede işlevin beklediği konum adresi yerine sayı aktardım. İki başarısız denemenin günlüklerini korudum. Tam adresler kullanılarak yapılan son koşuda 21 sınama geçti. 310 kaynak, 12 paket dosyası ve altı çıktı doğrulandı. [Kayıt denetimi](kosu_denetimi.py) ve [inceleme kaydı](kosu_incelemesi.json) ayrı tutuldu. Eğitim yapılmadı, P21 ve kapalı TEST korundu.
