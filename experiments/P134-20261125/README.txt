P134 — KULLANICI BASLATMALI PILOT

1. BASLAT.cmd dosyasina cift tikla. Yonetici olarak acman gerekmez.
2. Baslangic kontrollerinden sonra mevcut N modeli yuklenir; SF/K/U sirayla calisir.
3. Konsolda TAMAMLANDI gorunene kadar pencereyi acik tut. Cikis kodu 0 olmalidir.
4. Bittiginde bana haber ver. results/SONUC.txt, results/summary.json ve tum cevaplar incelemeye hazir olur.

128 tani + eski 288 regresyon = 416 soru; SF/K/U ve kontrol tekrarlariyla 1.344 model cagrisi. Egitim yapilmaz.
P21, model agirliklari ve eski deneyler degismez. Sahip belirtilmemis bilgisi korunur.

DURUM.cmd: durumu gosterir; model baslatmaz.
KONTROL.cmd: CPU veri/kod kontrolleri; model baslatmaz.
DURDUR.cmd: sonraki model cagrisindan once durdurma istegi. Kismi sonuclar korunur.
BASLAT.cmd --start-check: donanim/kaynak baslangic kontrolu; model yuklemez.
BASLAT.cmd --status: yalniz durum. --train desteklenmez.

Hata halinde pencere acik kalir; gorunen hatayi bana ilet. logs/console.log ve controls/last-error.json saklanir.
Ikinci tiklama calisan isi kopyalamaz. Sonuc/kismi sonuc veya STOP varsa uzerine yazmaz; otomatik yeniden baslatmaz.
Pencereyi zorla kapatmak yerine DURDUR.cmd kullan; konsolda Ctrl+C de durdurma istegidir.
Arka planda gizli egitim/izleyici/acik terminal disinda bir devam islemi yoktur.

Yeni tani verisi bilinen hatadan turetilmis ajan taslagidir; bagimsiz basari kumesi veya insan gold degildir.
SF donmus referans; K kisa sahiplik-sorusu kurali; U ayni token uzunlugunda genel hatirlatma kontrolu.
U anlamsiz plasebo degildir. Girdi degisimi ile sozcuk karsitlari ayri raporlanir.
