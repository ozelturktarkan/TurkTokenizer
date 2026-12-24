# P441 · Ad ve zamir ayrımı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Yöntem](YONTEM.md) · [Hazırlık makbuzu](preparation.json)

`BASLAT.cmd` dosyasını çalıştır. Yerel Python ve kayıtlı aday önbellekleri kullanılır. İlk geçiş aday karşılaştırmalarını yazar. İkinci geçişte kaynak çiftleri ve tasarım beklentileriyle karşılaştırılır. Koşu sonunda makbuz ve sayaçlar denetlenir.

Günlük yolu ekranda görünür. `LATEST_RUN.txt` son koşunun klasör adını gösterir. Günlük `runs/<koşu>/run.log` içindedir. Başarıyla tamamlanınca `LATEST_COMPLETE.txt` ve `SONUC.md` yazılır. Aynı hazırlığın bitmiş koşusu varsa sonuçlar yeniden doğrulanır.

Raporda beş doğru kaynak çiftinin korunmasını, etkin kalan ad rakiplerini ve tamamı ertelenen bağlantıları birlikte incele. Bir öbeğin bütün yollarını bekletmek onu çözmek anlamına gelmez. Önceki aday motoru ve etiketler değişmez. Model, eğitim, kalibrasyon veya kapalı TEST kullanılmaz.
