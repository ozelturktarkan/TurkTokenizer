# TürkTokenizer · P440

**Özel adlarda iyelik uyumu** · [Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Yöntem](YONTEM.md) · [Hazırlık](preparation.json)

`BASLAT.cmd` dosyasını proje içindeki bu klasörden çalıştır. Yerel Python ortamı ve kayıtlı P21 adayları kullanılır. Yeni tasarımlarda önbellekte olmayan yazımlar kararlı P21 ile yerelde çözümlenir. İnternet bağlantısı veya eğitim gerekmez.

Koşu başlayınca günlük yolu ekranda görünür. Durum `status.json` ve `runs/<koşu>/run.log` içinde izlenir. Başarıyla tamamlandığında `LATEST_COMPLETE.txt`, `SONUC.md` ve ilgili koşunun `receipt.json` dosyası yazılır. Rapor, beş doğal bağın ayrıntılarına ve yeni tasarım tablosuna bağlantı verir. Aynı hazırlığın tamamlanmış koşusu varsa mevcut sonuçlar doğrulanır.

İlk kontrol “benim Zina’m” için beklenen çiftin geri gelip gelmediği. Ardından diğer dört doğal bağ, 65 yeni tasarım ve eski kontroller incelenir. Birden fazla yol kaldığında sonuç tek seçime indirgenmez.
