# P91 — Runtime aday hazırlığının yeniden kullanımı

Kullanıcı bekleyen özel kapsam onayına “onayla dostum tüm onayı baştan verdim ya zaten” yanıtını verdi; scope-approval.json ve proje P91-SCOPE-APPROVAL.md kaydı vardır. Otomatik devam yeniden etkinleştirildi.

P89 motorunun yalnız runtime.rs dosyası değişti. Değişmez Candidate alanları Arc içinde yeniden kullanılır. Public candidates çağrısı yeni codec hazırlığını tetiklemez; hazırlık eski process yolunun aynı noktasında tembel çalışır. Bağlam/özellik çıkarma, sıralama, f32 toplama, kapı ve karar her seferinde yeniden hesaplanır. A1 arama/kural/projection, ranking, features, gate, numeric ve ağırlıklar aynı. JSON cache ayrıştırması bu aşamada aynıdır. Runtime Send+Sync derleme kontrolü geçti.

## Bellek sözleşmesi

Ek Vec kapasitesi, dört String'in kapasitesi ve Arc veri/kontrol bloğu aynı 4 MiB/1024 giriş payload bütçesine dahil. Öğe bu bütçeye sığmazsa yalnız JSON kaydı tutulur; hazırlanmış aday geçici kullanılır. Cache muhasebesi allocator ve VecDeque boş kapasite üst giderlerini kapsayan toplam süreç RAM'i değildir. Gerçek RSS/private commit ayrıca ölçülür. Önceki çalışma penceresindeki farka dayanarak bütçe gizlice artırılmadı.

## Davranış doğrulaması

2.084 metinde fiziksel ID, P85 wire, P84 geri açma ve UTF-8 eşitliği; 484 tam aday/puan/karar denetimi; 48 smoke ve 56 ek cache denetimi geçti. Ek 444 farklı bağlam/bütçe audit, 6 clear sonrası audit, 1.100 kapasite/ID kontrolü geçti. Cache0, 1/128/4096/65536/4194304 bayt, tek büyük öğe fallback, 1024 giriş tahliyesi kontrol edildi. Model eğitilmedi; sabit sınıflandırıcı olasılıkları 1e-5 toleransı içinde aynı. Bağımsız kalite iddiası yok; kapalı TEST açılmadı.

## Aynı oturum karşılaştırması

Her kol üç süreç; ilk + 20 sıcak tekrar. İlk üç sıcak toplam dokuz, son altı toplam 18 örnek. İki pencere de raporlanır. P90 tanısı kısa pencerenin sistem yerleşimine duyarlı olduğunu göstermişti; bu protokol ölçümden önce sabitlendi.

| Kol | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
| baseline | 126.775 | 128.814 | 1.849 |
| fast | 102.468 | 103.571 | 1.794 |
| bpe | 8.605 | 8.408 | 0.162 |

Sürekli sıcak P89/P91 hız oranı 1.244×; P91/BPE süre oranı 12.318×. OS dosya önbelleği temizlenmedi. Ortak Python/NumPy başlangıcı hariçtir; native tembel yüklemesi ilk kodlamanın içindedir. Native ve host RSS/private ayrı JSON alanlarındadır; toplam RSS paylaşılan sayfaları iki kez sayabilir ve sistem toplam RAM farkı değildir.

84 metin üç süreç/kol: P89 ilk 12.156 / tekrar 12.126 sn; P91 ilk 12.629 / tekrar 12.390 sn. Tekrar hız oranı 0.979×. Tekrar cache kaçırmaları P89 5276, P91 5745; ek hazırlık alanlarının tahliye etkisi saklanmaz. Her panel geçişi 15.940 ana konum ve 77.913 wire baytı. Daha az konumun daha az byte veya daha iyi bağımsız kalite olduğu iddia edilmez. Genel BPE üstünlüğü sağlanmadı.

Kaynak src/engine, çalıştırıcı bin/fast.exe; scripts/build.py tam rustc argümanlarını kaydeder. scripts/run.py seri denetim ve ölçüm akışıdır; pre-validation-freeze.json kaynakları ölçüm öncesinde sabitler. P89/P90 makbuzları ve kararlı seçili kilit doğrulandı. Sonraki hipotez yalnız runtime encode yolunda tekrar JSON ayrıştırmasını azaltmak; full/audit çıktıları, bağlam kararları ve bellek muhasebesi korunmalıdır. Bu yeni hipotez henüz sonuç değildir.
