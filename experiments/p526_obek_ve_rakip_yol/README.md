# P526 · Öbek ve rakip yol denetimi

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Aynı yerel CPU koşusunda P525 ek önerileri, P526 dar ve P526 ek önerileri karşılaştırılır.

| Dal | Önceki kayıp | Farklı yanlış | Koruma | Aday eksikliği |
|---|---:|---:|---:|---:|
| K04.2 · Tamlayan ve iyelik | 23 | 4 | 1.101 | 0 |
| K16.2 · Gelecek sıfat-fiili | 12 | 3 | 495 | 1 |
| K02.2 · Belirleyici ve ad | 6 | 3 | 4.217 | 1 |
| K15.3 · -CA nitelemesi | 0 | 5 | 773 | 3 |
| **Toplam** | **41** | **15** | **6.586** | **5** |

27.512 cümledeki 295.907 uygun TRAIN konumu yeniden taranır. P525’in 644 değişiminin tamamı aynı kurallardan geçer. 56 inceleme konumuna ek olarak 583 kazanım ve beş aday eksikliği bu gruptadır. Diğer 6.003 eşleşmenin P525 yolunda kaldığı doğrulanır. Bunlar hazırlık sayılarıdır.

- [Durum dosyası](status.json) önce READY, çalışırken RUNNING gösterir. Günlük `runs/<koşu>/run.log` içine yazılır. Son deneme `LATEST_RUN.txt` ile bulunur.
- Doğrulama tamamlandığında durum COMPLETE olur. Klasördeki `SONUC.md` raporunu aç. `LATEST_COMPLETE.txt` tamamlanmış koşuyu gösterir.
- FAILED durumunda günlükteki son hata saklanır. Başarıyla kapanmış tarama varsa aynı paketle tekrar açmak `tarama.json` denetiminden sonra ölçümden devam eder. Tamamlanmış koşuda kayıtlar tekrar doğrulanır.

[Yöntem](YONTEM.md) · [P525 incelemesi](../p525_dort_dal_koruma/KOSU-INCELEMESI.md) · [Hazırlık kaydı](preparation.json)

Yalnız yerel geliştirme denetimi yapılır. P21, kaynak etiketleri ve üretim kararları korunur. Eğitim, kalibrasyon, çevrimiçi sorgu ve kapalı TEST kullanımı yoktur.
