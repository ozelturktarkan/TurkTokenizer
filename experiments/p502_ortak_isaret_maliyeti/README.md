# P502 · Ortak işaretlerin etkisi ve maliyeti

[P501’de](../p501_isaret_erisimi/KOSU-INCELEMESI.md) 12 gözlem tanımından sekizi olumlu örnek üretti. Dar biçim uzlaşısı, 423 tamlayanın yalnız beşinde ad çoğuluna işaret etti. Bu deney, tek bir uygun adayın ek bağlamla birlikte kullanılmasının etkisini araştırır. Kapanış planının (yerel kayıt) ikinci grubudur.

## Çalıştırma

[BASLAT.cmd](BASLAT.cmd) yerel Python ortamını kullanır. Kullanıcı başlatır. Donmuş adaylarla 27.512 TRAIN cümlesi bir kez taranır. 38 tasarım sınaması, dört koşul, 18 dal ve 78 kontrol aynı koşuda ele alınır. Eğitim yoktur.

- Hazırlık ve durum dosyaları `preparation.json`, `hedefler.json` ve `status.json`. Çalışma sırasında günlük `runs/<koşu>/run.log` içine yazılır.
- İzlerin tamamlandığı nokta `tarama.json` ile doğrulanır. Aynı hazırlıkla yeniden açıldığında tamamlanan tarama atlanır. Geçerli sonuç varsa doğrulanır.
- Tamamlandığında `SONUC.md`, `LATEST_COMPLETE.txt` ve koşu altındaki `receipt.json` incelenir. Hata durumunda günlükteki son bölüm ve durum kaydı kullanılır.

[Yöntem](YONTEM.md) · [Girdi ve öneriler](izler.py) · [Kurallar](bag.py) · [Karşılaştırma](olcum.py) · [Son denetim](kosu_denetimi.py)

Etiket, P21, A1, A2, A3 ve üretim sabit. Kapalı TEST kullanılmaz. İzler ve öneriler geliştirme içindir. Bu çalışma ajan taslağıdır.
