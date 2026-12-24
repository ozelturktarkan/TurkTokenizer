P133 — Alan gösterimi ve rakip olay kontrolü
Mevcut P131 N modeli için T/F/S/SF 2x2 koşulu ve N referansı.
288 görülmüş geliştirme sorusu: 160 stres + 128 başarı/sınır kontrolü.
16 DEV sentinel ayrıca; 1.440 ana + 160 sentinel = 1.600 gelecek ileri hesap.
D yalnız ayrı CPU kontrolüdür. Referanslar ajan sentetik taslağıdır; insan gold değildir.

Bu hazırlık görevi çıkarım veya eğitim yetkisi vermez.
BASLAT.cmd çift tıklama / --status: yalnız durum, pencere açık kalır.
BASLAT.cmd --check: CPU veri/kod denetimleri; model yüklemez.
BASLAT.cmd --start-check: mühür ve sistem kapasitesi; model yüklemez.
BASLAT.cmd --infer: yalnız sonraki açık çıkarım talimatıyla kullanılacak tek koşu.
Eğitim komutu yok; --train reddedilir. DURDUR.cmd STOP kaydı bırakır.
Kısmi sonuçlara otomatik devam, üzerine yazma veya tekrar yok.

T: tam ham bağlam ve kanıt tablosu, eski rol/olay izi.
F: T + hesaplanan ham alan, kaynak aralığı, VAR/YOK/BELİRSİZ ve G0 kök çokluğu.
S: yalnız güvenle seçilen olayın ham cümlesi ve kanıt satırı; özgün C kimliği korunur.
SF: S + F ile aynı alan satırı. Belirsizlikte S=T, SF=F.
Sahip yokluğu özneyi silmez; belirsizlik yokluk veya doğru seçenek harfi değildir.
N/T metin ve tokenları P132 ile aynıdır. Her çağrı [1,512], sağ dolgu.
Yeni native süreci yok; donmuş P132 kanıtları yeniden kullanılır.

data/public: kaynak metin, soru, seçenek, kaynak adayları/kanıt.
data/inputs: hesaplanan iz, beş girdi ve tokenlar; gold cevap yok.
data/reference: ayrı sentetik referans, eski tanılar ve arşiv N/T sayısal kayıtları.
scripts/views.py yalnız sunumu değiştirir; matcher/evidence_legacy P132 ile birebir.
results gerçek çıkarım yapılıncaya kadar boştur. tests sahte CPU kontrolleridir.
controls/ready.json statik kod/veri/test mühürüdür; --check ve --start-check bunu yenilemez.
Plan: ../P133-PLAN-20261125/DENEY-PLANI.html
