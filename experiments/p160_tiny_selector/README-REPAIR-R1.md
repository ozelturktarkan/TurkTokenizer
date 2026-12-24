# P160-R1 — Windows durum dosyası hatası ve kayıtlı modelden devam

Kullanıcı koşusu `runs/20261127T055027944585Z`, 512 eğitim adımını tamamladı. Model kaydedildi ve ilk checkpoint geri yükleme/puan denetiminden geçti. Sonraki tanı aşamasında `status.json.tmp -> status.json` değiştirme işlemi WinError 5 ile durdu. Bu kayıt eğitim başarımı veya OOM hatası göstermiyor; durum dosyası yayımlama hatasıdır. Hangi okuyucunun dosyayı kilitlediği kesin saptanmadı.

Kayıtlı model 237.849 parametre, 964.777 bayt dosya. Eğitim adımı günlükleri toplamı 28,348 saniye. CPU'da `weights_only=True` ile yüklenip tüm tensörlerin sonlu olduğu ve çıkarım kaynak hash'lerinin değişmediği denetlendi; hazırlıkta model ileri hesabı, eğitim veya CUDA başlatılmadı. Maliyet ölçümündeki 47,81 MiB ayrılmış / 88 MiB rezerve değerleri yalnız ilk maliyet aşamasına aittir, tamamlanmış tüm koşunun tepe belleği değildir.

## Düzeltme

- JSON yazımı aynı dizinde benzersiz geçici dosya kullanır. Windows 5/32/33 kilit hataları sınırlı geri beklemeyle tekrar denenir; canlı dosya kesilip yazılmaz.
- Durum bildirimleri saniyede en fazla bir kez yayımlanır; aşama değişimi ve bitiş hemen bildirilir. Durum dosyası kilidi sürse bile uyarı verilip hesap devam eder. Kritik model/sonuç yazma hataları bastırılmaz.
- Kök `BASLAT.cmd` aynı P160 başlatıcısına gider. Başlatıcı artık yalnız `resume.py` değerlendirme işçisini çağırır. Sinir ağı eğitimi ve 8 adımlık maliyet ölçümü tekrar edilmez. `--force` da sadece değerlendirmeyi tekrarlayabilir.
- Yeni koşu klasörü oluşturulur; önceki başarısız koşu ve modeli değiştirilmez. Kayıtlı örnekler, ayrım denetimi, maliyet, adım günlüğü ve model hash kontrolüyle kopyalanır. Aynı CALIB/DEV satırları aynı dışlama listesiyle geri kurulur. Modelin A3 kimliği aynı kalır.
- Kısmen çalışmış tanı tekrar baştan hesaplanır; ardından modele özel A2 ve DEV değerlendirmesi yapılır. Önceki gradyan büyüklükleri dosyaya yazılmadığından uydurulmaz; yeni sonuçta `gradient_seen=null` ve önceki kontrol akışına ait açıklama bulunur.
- Devam koşusunun süre/GPU tepe ölçümleri yalnız yeni değerlendirme sürecine aittir. Önceki eğitim süresi ayrıca taşınır; yeni eğitim adımı sıfırdır. Toplam devam işçisi sınırı yine 20 dakika.

Eski kaynaklar, hazırlık makbuzu ve üst düzey başarısızlık dosyaları `revisions/r0-before-status-write-fix/` altında korunur. `resume-plan.json`, önceki koşunun 14 dosyasını ve özgün kaynak konumlarını sabitler. Kaynak/örnek/model uyuşmazlığında sessizce yeniden eğitim yapılmaz; işlem hata verir. P21 kilidi ve çıkarım kaynakları değiştirilmedi.

Çalıştır: **proje kökündeki BASLAT.cmd**. Bittiğinde **P160 bitti** de. Hazırlık kontrolü `BASLAT.cmd --check`; kilit hata enjeksiyonu, atomik yazma ve kaynak/model dosyası hash kontrolleri yapar, deney çalıştırmaz.
