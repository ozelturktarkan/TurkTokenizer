P135 — SF / P0 / G0 / P0G0

BASLAT.cmd dosyasina cift tiklayin. Mevcut N modeliyle tek kosu baslar; egitim yapilmaz.
256 farkli sikli kayit, 784 ana girdi + 32 baslangic/bitis kontrolu = 816 model cagrisi.
A/B ortak 16 girdi bir kez calisir. Eski 288 regresyon bu pilotta tekrar calismaz.
Pencere basari veya hata sonunda acik kalir. Ilerleme konsolda ve STATUS.json icindedir.

DURUM.cmd: Durumu gosterir, model yuklemez.
KONTROL.cmd: CPU veri/kod kontrollerini tekrarlar, model yuklemez.
DURDUR.cmd: Sonraki cagridan once durdurur; kismi sonucu korur.
BASLAT.cmd --start-check: Disk/RAM/GPU uygunlugunu model yuklemeden kontrol eder.
Python scripts/run.py argumansiz cagrilirsa yalniz durum gosterir.

Ayni paketi ikinci kez baslatma, yarim sonucu silme veya otomatik devam yoktur.
Hata olursa pencere metnini veya logs/console.log dosyasini incelemeye iletin.
Tamamlaninca results/SONUC.txt ve results/summary.json olusur; kullanici inceleme icin haber verir.

SF: donmus referans. P0: gorunen sayisal kaynak konumlari kapali.
G0: yalniz G0_kok aday notu kapali; native G0 analizi degismez.
P0G0: iki gosterim kapali. Acik sahip yoklugu hepsinde korunur.
Ilave 80 sik permutasyonu yalniz SF; gorunum karsilastirmasi ortak 176 kayitta yapilir.
Yeni gosterimlerde toplam aktif uzunluk degisebilir; 512 sag dolgu ve okuma sozlesmesi sabittir.

Bu paket hazirlikta model cikarimi/egitim yapmaz. BASLAT.cmd kullanicinin acik baslatma eylemidir.
P21, sozluk null degerleri, eski veri/kayitlar ve mevcut N agirliklari degistirilmez.
