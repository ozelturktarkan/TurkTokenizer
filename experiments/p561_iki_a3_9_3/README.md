# P561 · İki kontrollü A3 eğitimi

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [9/3 ölçütleri](../p560_iki_a3_ve_a2_plani/DURDURMA.md) · [52 sütun](../p560_iki_a3_ve_a2_plani/OZELLIKLER.md)

## Çalıştırma

İlk koşu (yerel kayıt), A kolunun ilk amaç hesabında eksik `l2` alanı nedeniyle durdu. Ağırlık kaydedilmedi. İlk paket (yerel kayıt) arşivlendi. Aynı başlatıcı düzeltmeden sonraki ilk çalıştırmada yeni bir koşu açar.

P560 formülündeki yardımcı kayıp katsayısı `context_ce=0.02` ve düzenlileştirme katsayısı `l2=1e-6` iki kol için de plan.json içinde açıkça tanımlıdır. Matris hazırlığından önce dört satırlık yapay örnekte aynı amaç fonksiyonunun kaybı ve gradyanı denetlenir.

Kullanıcı BASLAT.cmd dosyasına bir kez çift tıklar. Yerel Python 3.11 ortamında sırasıyla A ve B çalışır. P561 onayı bu hazırlığın iki A3 koluyla sınırlıdır. A2 uyarlama, eşik, büyük eğitim, kapalı TEST, BPE veya dağıtım adımı yok.

P560’taki 8–17 dakika yalnız eğitim ve hazırlık tahminidir. Doğrulama, dosya denetimleri ve iç karşılaştırma ek süre alabilir. Günlük runs altındaki koşu dizinine yazılır. Ana dizindeki status.json ilerlemeyi, bitince SONUC.md raporu gösterir. Bir hata olursa run.log ve durum kaydı korunur.

Aynı başlatıcı yeniden açıldığında onay ve hazırlık özeti değişmediyse aynı koşuya döner. Başarılı bir kolun kimliği ve en iyi kaydı doğrulanır. Kesilmiş bir kolun geçmişi onceki altında saklanır ve o kol sıfırdan başlar. L-BFGS-B iç durumunu yalnız ağırlıklardan geri kurmuyoruz. Tamamlanmış iki kolun makbuzu varsa yalnız kayıtlar denetlenir.

## Veri ve model

- A kolu 1.048.576 P21 sütunu, B kolu aynı matris ve 52 bağlam sütunu kullanır. İkisi de sıfırdan başlar. Yeni sütunlar yalnız adayların kendi özelliklerine ve ham metne dayanır.
- P558 korumaları belge atamasından önce uygulanır. Ortak öğrenmede 203 belge, 174.247 doğal örnek ve 787.621 aday satırı vardır. Yardımcı 576 örnek ve 1.494 satır ayrı tutulur.
- 17 durdurma belgesindeki 10.247 örnek yalnız doğrulamada kullanılır. Her beş tamamlanmış yinelemede belge başına ortalama doğal kayıp izlenir. En az 0,0001 iyileşmede en iyi ağırlıklar kaydedilir, iki sayaç sıfırlanır.
- Dokuz ölçüm iyileşme yoksa normal duruş, art arda üç ölçümde dört kötüleşme koşulu sağlanırsa joker duruşu uygulanır. Doğal yakınsama veya 250 yineleme ve 500 amaç çağrısı sınırlarından biri daha önce gelebilir. Son geçerli adım bir kez değerlendirilir. Her kolda en iyi kayıt geri yüklenir.
- Uygunluk sınamaları ve özellik kapsamı eğitimden önce çalışır. B’nin hiçbir ailesi doğal öğrenmede etkinleşmezse iki eğitimi de başlatmadan durur. Aday listesi, sıra, etiketler ve kimlikler değişmez.

## Çıktıları okuma

Her kolun best.npy ve best.json dosyaları en iyi ölçümü, last.npy ve last.json son ölçümü, adimlar.json bütün doğrulama geçmişini taşır. weights.npy geri yüklenen en iyi ağırlıktır. manifest.json P21 A1 kimliğini ve bu kolun A3 kimliğini kaydeder.

Ana karşılaştırma P558’in koruma dışındaki 3.347 iç örneğindedir. 7.053 örneğin tümü ile koruma grubu ayrıdır. Yeni yüzey ve kök grupları yeniden öğrenme listesine göre hesaplanır. P559’daki üç örnekte tam aday seçimi ile önceki üç adaylı sınırlı karşılaştırma ayrı verilir. DEV ve web yeniden ölçülmediği için eski 489 panel eşleşmesi hakkında yeni sonuç çıkarılmaz. P185 ve P21 değişmez.

Koşu bitince “P561 bitti” mesajı yeterli. İlk incelemede iki kolun duruş nedeni, en iyi yinelemesi, kazanım ve kayıpları, yeni kök ve üç çoğul örneği birlikte karşılaştırılacak. A2 için bu sonuçlar beklenir.
