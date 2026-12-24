# P508 · TRAIN üzerinde yumuşama ve yeni kökler

[P507 incelemesinden](../p507_lik_yumusamasi/KOSU-INCELEMESI.md) sonra sorduğumuz iki soru var. Ek sınırı yeni köklere taşınıyor mu? Eski doğru önerilerin yanına rakip bir çözüm geliyor mu?

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Yerel CPU ve proje ortamı kullanılır. İnternet gerekmez. İlk aşamada yapay sınamalar, ardından tek toplu TRAIN taraması ve kayıt denetimi çalışır. Tamamlandığında “P508 bitti” demen yeterli.

- `status.json` güncel aşamayı, `runs/<koşu>/run.log` günlüğü gösterir. Tamamlanan fiziksel tarama `tarama.json` ile sabitlenir. Aynı paket yeniden açıldığında geçerli tarama ve bitmiş sonuç tekrar üretilmez.
- `SONUC.md` özeti ve koşu altındaki kayıt bağlantılarını içerir. `konumlar.tsv` fiziksel iz, hedef yazımı veya ayrı kontrolü bulunan konumları, `kokler.tsv` uygun sınır veya hedef yazımı bulunan ana konumları toplar. `rakipler.tsv` eski doğru önerilere gelen yeni rakipleri gösterir.
- [Yöntem](YONTEM.md) kapsam, payda ve kök geçmişi tanımlarını açıklar. P503 eğitim kararı (yerel kayıt) geçerlidir. Eğitim, kalibrasyon, yeni sorgu ve kapalı TEST kullanımı yok. P21 sözlüğü, adayları, 345.127 kimliği ve etiketler korunur.

Bu paket iç geliştirme için ajan taslağıdır. Hazırlık aşamasında deney çalıştırılmaz.
