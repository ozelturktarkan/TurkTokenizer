# P165 En iyi epoch üzerinde 24 ağırlık düzenlemesi

Kullanıcı Rikiya Takehi'nin [Weight-Space Programming yazısına](https://rikiyat.github.io/blog/weight-space-programming/) benzer biçimde en iyi checkpoint'in ağırlıklarını doğrudan düzenlemeyi istedi. Yazı tek bir hazır düzeltme algoritması önermiyor. Burada yalnız somut bir dağılım farkı için tek müdahale adayı hazırlanmıştır; başarım henüz ölçülmemiştir.

Başlangıç: P162 koşusu `20261127T175648228748Z`, 4. epoch `best.pt`. Bu checkpoint 477 seçim doğrulamasında 428 kaynak eşleşmesi ve 0,3308528948 kayıp kaydetmiştir. P162'nin yayımladığı deney sonucu 2. epoch'a aittir; onu 4. epoch sonucu gibi kullanma.

## Müdahale

TRAIN'in 4081 örneğindeki bütün bağlam kökleri biliniyor. `roots.weight[1]` bilinmeyen kök vektörü hiç okunmamış; başlangıç vektörüne 2044 AdamW ağırlık azaltma adımını uygulamak, kayıtlı vektörü birebir üretiyor. Buna karşılık mevcut doğrulamanın 255/477 örneğinde bilinmeyen bağlam kökü var. Bu gözlem müdahaleyi seçmekte kullanıldı; doğrulama artık bağımsız değerlendirme olarak sunulamaz.

Yalnız `roots.weight[1]` içindeki 24 sayı, mevcut TRAIN bağlam köklerinin ağırlıklı ortalamasıyla değiştirildi. Her dolu bağlam sözcüğü toplam 1 ağırlık taşır, bu ağırlık bütün adaylarına eşit bölünür. Aynı bağlamın TRAIN'deki tekrarları korunur. Etiket, doğru aday, DEV veya CALIB bilgisi ortalamaya katılmaz. Ortalama 6705 bilinen kök satırından gelir. Diğer bütün tensörler, ID eşlemeleri ve model mimarisi birebir aynı kalır. Bilinmeyen hedef adaylarda P21'e dönüş kuralı da korunur.

Bu işlem yeniden nöral eğitim, gradyan hesabı veya hiperparametre araması değildir. `edit-receipt.json` eski/yeni 24 sayıyı, kaynak ve çıktı SHA-256 özetlerini içerir. Doğrusal olmayan kodlayıcıda ortalama vektörün tarafsız veya daha başarılı olması garanti değildir. Bilinen köklerle yapılan hataların tamamını düzelttiği iddia edilmez.

## Kullanıcı değerlendirmesi

Proje kökündeki `BASLAT-P165.cmd` veya bu klasördeki `BASLAT.cmd` çalıştırılır. Eski kök `BASLAT.cmd` P162'ye bağlı kalır; eski hazırlık makbuzunu bozmak için değiştirilmez.

1. Kaynaklar, iki checkpoint ve donmuş P21 doğrulanır.
2. Orijinal 4. epoch'un kayıtlı doğrulama ölçümü yeniden üretilir.
3. Aynı doğrulama iki kopyada ölçülür; bilinmeyen bağlam kökü olan/olmayan örnekler ayrı sayılır. Bilinmeyen kökü olmayan örneklerin puanları P162'nin sayısal toleransında korunmalıdır.
4. Her kopyaya aynı sabit CALIB belge ayrımıyla ayrı A2 eğitilir/kalibre edilir; eski A2 başka modele bağlanamaz.
5. Aynı tekrar kullanılan DEV üzerinde iki kol ve P21 karşılaştırılır. DEV'den eşik veya yeni ağırlık seçilmez.

A3 eğitimi, indirme ve API çağrısı yok. Yapay süre/epoch bütçesi yok. GPU ayırma koruması 4 GiB. İki kolun tam değerlendirmesinin iki dakika süreceği taahhüt edilmez. Kontrol sırasında yalnız AST, hash, tensör değişim ve kayıt denetimleri yapıldı; model çıkarımı/değerlendirme ajan tarafından başlatılmadı.

Durum: `status.json`; ayrıntı: `LATEST_RUN.txt` içindeki klasörün `run.log`; sonuç: `SONUC.md` ve `result.json`. İki kolun `model.pt`, `admission-model.json`, `comparison.json` ve `validation.json` dosyaları kendi koşu klasörlerinde bulunur. P21'e otomatik geçiş yok. Kapalı TEST/84 metin kullanılmaz.
