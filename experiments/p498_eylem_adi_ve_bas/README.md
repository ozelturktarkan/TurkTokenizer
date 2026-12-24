# P498 · Eylem adı, eksiz ad ve tamlama başı

P497’deki üç uyarı (yerel kayıt) aynı başa bağlanabilen farklı okumaların tek eylem adı koşulunda toplanmasından doğdu. Beş öbeği tek koşuda ele alıyoruz. “Bağlama noktası”, “açıklama alanına” ve “Karşılaştırma tabanı” inceleme grubunda. “Görselleştirme aracıdır” ve “uygulama ve donanım bileşenlerindeki” karşılaştırma grubunda.

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Yerel işlemci ve projenin mevcut Python ortamı kullanılır. İlerleme `status.json` ve `runs/<koşu>/run.log` içinde görülebilir. Başarılı bitişte durum COMPLETE olur ve `SONUC.md` yayımlanır. İzlerin kaydı tamamlandıktan sonra kesilirse aynı başlatıcı geçerli ara kaydı kullanabilir.

- `okumalar.tsv` dört koşulda kaynak çifti desteğini ve ortak kümenin dışında kalan yolları gösterir.
- `ciftler.tsv` her okumayı kendi sol üyesi ve başıyla verir. Eşgüdümde eşin çiftleri ayrı satırlardadır.
- `k08.tsv` 14 adresteki 15 K08.2 izini gösterir. Aynı konumdaki P464 ve P465 kayıtları ayrı izlerdir.
- `adresler.tsv`, `dallar.tsv`, `kesisimler.tsv`, `uyarilar.tsv`, `bag_kontrol.tsv` ve `koruma.tsv` eski panellerin karşılaştırmasını taşır. Her koşunun dosyaları kendi dizininde makbuzla saklanır.

[Yöntem](YONTEM.md) · [P497 incelemesi](../p497_ortak_dal_denetimi/KOSU-INCELEMESI.md) · Yol haritası (yerel kayıt)

Sabit P21 adayları ve kayıtlı izlerle geliştirme denetimidir. Eğitim, kalibrasyon, üretime uygulama ve kapalı TEST kullanımı yok.
