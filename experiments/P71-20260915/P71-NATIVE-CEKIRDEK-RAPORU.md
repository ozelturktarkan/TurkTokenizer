# P71 — Python dışı A3 toplama çekirdeği

Sayısal kontrol: **PASS**. 781 özellik dizisinin toplam/yerel/bağlam skorları için **2343 float32 sonuç** NumPy 1.26.4 ile bit düzeyinde aynı.

Bu prototip yalnız A3 ağırlık toplamasını yapar. Aday üretimi, özellik çıkarımı, A2 kararı ve kodlama henüz bu yürütücüye taşınmadı. Tam tokenizer için 10 MiB hedefi henüz sağlanmadı.

## Ölçüm

Native süreç özgün P21 ağırlıklarının tamamını (4 MiB) içerir. Yükleme RSS'i 8.188 MiB; son RSS 8.246 MiB; süreç tepe RSS'i 8.246 MiB. Tepe özelinde çekirdek <10 MiB: True. Çalışma kümesi zorla boşaltılmadı.

Python doğrulayıcı, aday üretimi ve özellik hazırlama bu çekirdek ölçümüne dahil değildir; bunlar tam motorun parçalarıdır. Bu sayı P70/P69 tam tokenizer RSS'iyle eşdeğer kapsamda değildir.

## Eşitlik kanıtı

Özgün modeldeki float32 ağırlıkları aynen kullanıldı. Sınır uzunlukları, yerel/bağlamsal indeksler, 500 deterministik rastgele altküme ve mevcut 12 özel durumdaki bütün puanlanan adayların gerçek özellik dizileri karşılaştırıldı. Her vektörde toplam, yerel ve bağlam toplamları ayrı kontrol edildi.

Toplama düzeni [NumPy 1.26.4 kaynağı](https://github.com/numpy/numpy/blob/v1.26.4/numpy/core/src/umath/loops_utils.h.src) incelenerek ayrı Rust kodunda uygulandı. Model veya özellik değerleri değiştirilmedi. Bu bileşen P21/P68/P70 girişlerine kurulmadı.

Protokol, derleyici komutu/sürümü, ham ağırlık özeti, bütün giriş dizileri ve sonuç kaydı bu klasördedir. Çalıştırıcı dosya özetlerini doğrular; prototipin tek başına dağıtım paketi olduğu iddia edilmez.

## Devam

Tam motoru 10 MiB altına taşımak için kalan bileşenleri aynı aday/puan/ID sözleşmesiyle ekle. Bir sonraki iş A3 özellik çıkarımını native olarak doğrulamak olabilir; bu deneyin sayısal çekirdeğini sebepsiz yeniden yazma veya testlerini tekrar çalıştırma. Yeni çalışmalar V: üzerinde, yeni deney kaydıyla sürer.
