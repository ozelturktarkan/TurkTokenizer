# P494 · Geniş zaman ve -ken son etiketi

[P493 incelemesinde](../p493_ortak_karar/KOSU-INCELEMESI.md) 211 çoklu öneri adresinin 146’sında tek ayrım geniş zamandan sonraki -ken etiketiydi. Bu paket aynı denetimi tüm paket izlerine uygular.

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Yerel CPU kullanılır. [Durum](status.json) ve günlükte ilerlemeyi görebilirsin. Günlük `runs/<koşu>/run.log` altında, özet tamamlanınca `SONUC.md` içinde yer alır. Aynı hazırlıkla yeniden açıldığında tamamlanmış izler makbuzdan doğrulanır ve kaldığı yerden sürer.

- 42 yapay sınama, 6.887 iz, 5.966 ayrı adres ve dört karşılaştırma.
- 146 yalnız son etiket çifti, iki gövdeli “kapatırken” ve beş ad veya sıfat örneği. Diğer 59 çoklu adres korunur.
- 389 kayıtlı soruda kaynak, önceki tercih ve P484 desteği ayrı sayılır. 122 kaynak kontrolü ve 24 çift ayrıca raporlanır.
- Diğer TRAIN belgelerinin kaynak etiketleri öneriler sabitlendikten sonra sayılır.

P21 ve üretim değişmez. Kapalı TEST, eğitim ve kalibrasyon yok. Bu çalışma bir ajan denemesidir. [Yöntem ve yorumlama](YONTEM.md) ile [hazırlık makbuzu](preparation.json) ayrı tutulur.
