# P542 · A3 bağlam işaretleri ve eğitim girdileri

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Yerel işlemci ve P145 Python ortamı kullanılır. Bu paket ağırlık öğrenmez, A2 kalibrasyonu yapmaz ve yeni bir aday eklemez.

[Durum](status.json) · [Yöntem](YONTEM.md) · [Kapanış kararı](../p541_gelecek_ve_kapanis/KOSU-INCELEMESI.md) · Rol ve hedef tanımı (yerel kayıt)

1. Başlatıcı P21 kilidini, P541 incelemesini ve kaynak özetlerini denetler. Yapay sınamaları çalıştırır.
2. İlk koşunun tamamladığı 295.907 konumluk A3 taramasının özetlerini doğrular. İzleri yeni koşu klasörüne kopyalar. Önceki paket ve koşu arşivi (yerel kayıt) korunur. Tarama tekrarlanmaz.
3. Aday ve hedef kayıtlarını, P21 matrisinin 944.360 satırını ve rol ayrımını inceler. Özellik satırlarını karşılaştırmak zaman alabilir. Bu aşamada her 3.000 cümlede günlük güncellenir.
4. Aynı klasörde `SONUC.md` yayımlanır. Zaman damgalı koşu klasöründe `run.log`, `status.json`, `receipt.json` ve ayrıntılı tablolar kalır. Başarısız olursa günlüğün son bölümü tanı için yeterli.

Önce `aktarim_98.tsv`, `roller.tsv`, `matris.json` ve `sozlesme.json` kayıtlarını birlikte oku. Boş hücre, o kanalda ölçüm yapılmadığını gösterir. Tamamlanan denetim eğitim izni vermez.
