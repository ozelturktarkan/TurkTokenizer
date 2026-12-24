# P149 — Kullanıcının çalıştıracağı karşı örnek paketi

**Deney henüz çalıştırılmadı.** Bu klasördeki `BASLAT.cmd` dosyasına çift tıkla. Bitince “P149 bitti” demen yeterli. Kök klasördeki eski başlatıcı P147'ye aittir; değiştirilmedi.

24 ajan yazımı karşı örnek ve P148'den gelen dört hedef var: **kiliseleri, ZORUNLU, ancak, birlikte**. Her ailede şu kestirmeler gölgede sınanır: görmek öncesinde belirtme, büyük harfte sıfat, sayı önünde ancak=zarf, hemen önce ile bulunmayınca birlikte=zarf. Bunlar uygulanacak güvenilir kurallar değil, yanlış genellemeleri yakalamak için sınanan hipotezlerdir. P21'in mevcut seçimi ve adayları okunur; A3/A2 puanları, eski etiketler ve kararlı giriş değişmez. Böylece yeni bir A3'e eski A2 bağlanmaz. Yeni A3 deneyi ancak bu tanıdan sonra ayrıca hazırlanabilir.

Çok okuma/şema farkı olan örnekler açık tutulur. `birlikte` eski hedefi de ihtiyatlıdır. Adayı olmayan veya eksik aramalı örnekler seçici hatası sayılmaz. Bu taslaklar bağımsız insan doğruluğu veya eğitim etiketi değildir; sonuç genel doğruluk oranı olarak sunulmaz. Kapalı TEST ve 84 metin okunmaz. GPU, API, internet ve eğitim gerekmez. Süre henüz ölçülmedi; ajan oturumunda koşu başlatılmadı.

Sonuçlar yeni `runs/<zaman>/` dizininde: `SONUC.md`, `details.json`, `comparison.json`, `status.json`, `run.log`, `receipt.json`. Son başarılı sonuç `LATEST_COMPLETE.txt`, son başlatılan koşu `LATEST_RUN.txt` içinde. Aynı kaynaklarla tamamlanmış koşu varsa başlatıcı onu gösterir, yeniden hesaplamaz. Eski sonuçlar korunur. Hata olursa günlük ve sıfırdan farklı çıkış kodu bırakılır.

Hazırlıkta yalnız Python sözdizimi ve 28 kaydın veri yapısı/hedef konumları kontrol edilir (`run.py --check`); bu seçenek P21'i yüklemez veya deneyi çalıştırmaz. Sonuç geldikten sonra karşı örnekte bozulan kestirmeler elenir, kalan dar kapsam için A3/A2 deneyi tasarlanır. Bu paketin kendisi dört hatayı düzeltmiş sayılmaz.
