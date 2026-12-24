# P572 · P571 bağımsız yayın adayı ve temiz kurulum

Bu klasördeki **BASLAT.cmd** dosyasını çalıştırın. Bu komut yerel aday ZIP'i, ayrı Python wheel dosyasını, SHA-256 kaydını ve denetim raporunu üretir. Herhangi bir depoya veya paket dizinine gönderim yapmaz.

## İşleyiş

- Yerel CPython 3.11 x64 ve mevcut P145 sanal ortamı başlatıcı içindir. P571 sonuç makbuzu, P21 sözleşmesi ve listeye alınan dosyalar doğrulanır. Yeni bir model eğitilmez. P21 kilidi üretilmez.
- `plan.json` içinde çalıştırma kodu ve verileri ayrıdır. 166 zorunlu P21 dosyası, 56 ek Python dosyası ve 26 model veya sözleşme dosyası alınır. P571 motorunu ve seçicileri tanımlayan yol ve içerikler değiştirilmez. Kilitteki inceleme kayıtları ve eğitimden türetilmiş destek tabloları korunur. Üç ek yardımcı kaynak ilk kez bu planda sabitlenmiştir.
- Python dağıtımı `turktokenizer-p571`, içe aktarım adı `turktokenizer_p571`, geçici sürüm numarası `0.2.0rc1`. Kullanıcının kararlı giriş noktası `turktokenizer.load_selected` korunur. Çekirdek `_core/` altında özel bir kopyadan yüklenir. Eski modül adları nedeniyle ayrı işlem ve sanal ortam kullanılır.
- `kaynak_wheels/` altında pip önbelleğinden alınan NumPy 1.26.4 ve SciPy 1.14.1 arşivleri vardır. Python etiketi cp311, platform win_amd64. İç kayıtları kurulu sürümlerin RECORD dosyalarıyla karşılaştırılmıştır. Boş .deps-s06 wheel dosyaları kullanılmaz. `bildirimler/` önceki yerel yayının dokuz bildirim dosyasını korur.
- Dış ZIP açılır ve kendi kur.py kurucusuyla proje dışında geçici, temiz bir sanal ortam oluşturulur. Komut dosyası Windows'ta aynı kurucuyu çağırır. Ağdan indirme yapılmaz. pip check, CLI sürümü ve on cümlelik API denetimi uygulanır.
- DEV ve P225 girdileri ile P571 karşılaştırma kayıtları yalnız dış denetleyicide kalır. Alt süreç yalnız ham cümleleri alır. Python izole modda çalışır. Proje dosyası açma ve ağ bağlantısı girişimleri izlenir. Bu mekanizma işletim sistemi düzeyinde bir güvenlik sınırı değildir.
- 1.985 DEV ve 512 P225 cümlesi 51 partide karşılaştırılır. 2.497 cümlenin tümünde kayıpsızlık, token kimlikleri, sınırlar, karar yolları, kanonik adaylar, puanlar, üç kol ve ara kararlar sınanır. Karşılaştırma P571'in makbuzlu çıktılarından yapılır. Kaynak etiketleri yeniden puanlanmaz. P571'in 28.450 konumdaki ölçümleri yalnız birebir eşleşme varsa aktarılır. Kapalı TEST açılmaz.

## Sonuç ve tekrar

`status.json`, `SONUC.md`, `runs/<koşu>/run.log` ve `kurulum.log` izlenebilir. ZIP yalnız yerel bir adaydır. `COMPLETE` tüm karşılaştırmaların geçtiği, `MISMATCH` çıktı farkları bulunduğu, `FAILED` teknik hata olduğu anlamına gelir. Kesinti halinde aynı başlatıcı yeni bir temiz kurulum yapar ve aynı arşivle kaydedilmiş sağlam partileri kullanır. Sonuç makbuzu varsa tekrar kurmaz.

Paylaşılabilecek çıktı için yalnızca koşunun ZIP ve SHA-256 dosyalarını inceleyin. Deney klasörünü veya günlükleri yayımlamayın. Arşivdeki `KUR.cmd` son kullanıcı kurulumudur. Bu çalışmanın başlatıcısı `BASLAT.cmd` dosyasıdır.
