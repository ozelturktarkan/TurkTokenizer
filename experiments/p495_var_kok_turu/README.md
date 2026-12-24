# P495 · Varlık yükleminde kök türü

[P494 sonrasında](../p494_ken_son_etiket/KOSU-INCELEMESI.md) çoklu kalan 65 adresin 53’ünde varlık okuması destekleniyor. Bu adreslerde ad ve sıfat yollarını ayrı ayrı tercih etmenin maliyetini ölçüyoruz.

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Paket yerel CPU ve hazır P21 kayıtlarını kullanır. 31 yapay sınama, 6.887 iz ve kaynak karşılaştırması kullanıcı koşusunda yapılır. [Durum](status.json) ile `runs/<koşu>/run.log` ilerlemeyi gösterir. Tamamlandığında `SONUC.md` yayımlanır. Aynı hazırlık yeniden açılırsa kapatılan izler veya bitmiş sonuç doğrulanarak kullanılır.

[Ölçüm yöntemi](YONTEM.md) · Yol haritası (yerel kayıt) · [Hazırlık makbuzu](preparation.json)

Üç yazım ve 52 eski aday eksiği ayrı kalır. Bu paket model eğitmez, kalibrasyon yapmaz ve kapalı TEST’i açmaz. P21, etiketler ve üretim sabittir.
