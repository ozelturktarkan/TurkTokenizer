# P527 · Gelecek zaman, sıfat-fiil ve adlaşma

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Aynı yerel CPU koşusunda P526 dar temel önerisi ile P527 dar ve ek koşulları karşılaştırılır.

| Kaynak yolu | İncelenecek konum |
|---|---:|
| Aynı fiil kökünde çekimli gelecek | 312 |
| Aynı fiil kökünde adlaşmış gelecek | 183 |
| Farklı sözlük kökü | 35 |
| **Toplam** | **530** |

Yeni kurallar 1.014 konumu aynı biçimde değerlendirir. Bu grubun içinde 530 hedef, 475 koruma, yedi eski kayıp ve puanlanamayan iki kök eksikliği vardır. Özel olarak izlenen 14 çoğul başın yedisi 475’in, diğer yedisi eski kayıpların içindedir. 6.602 eşleşmenin kalan 6.127’si P526 yolunda sabit tutulur. Bunlar başlangıç sayılarıdır.

27.512 cümledeki 295.907 uygun TRAIN konumu yeniden taranır. Net değişim, kayıplar ve rakip adaylara erişim ayrı gösterilir.

- [Durum](status.json) hazır olduğunda READY, çalışırken RUNNING gösterir. Günlük `runs/<koşu>/run.log` içinde, son koşu adı `LATEST_RUN.txt` dosyasındadır.
- Başarılı doğrulamadan sonra durum COMPLETE olur. `SONUC.md` raporu ve `LATEST_COMPLETE.txt` yayımlanır.
- FAILED durumunda günlükte son hata saklanır. Aynı paketle tekrar açıldığında kapanmış bir tarama varsa özetler doğrulanıp ölçümden devam edilir. Tamamlanmış koşuda yalnız kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · [P526 incelemesi](../p526_obek_ve_rakip_yol/KOSU-INCELEMESI.md) · [Hazırlık kaydı](preparation.json)

Mevcut TRAIN üzerinde geliştirme ve gerileme denetimi yapılır. P21 kilidi, kaynak etiketleri ve üretim korunur. Çevrimiçi sorgu, eğitim, kalibrasyon veya kapalı TEST kullanımı yoktur.
