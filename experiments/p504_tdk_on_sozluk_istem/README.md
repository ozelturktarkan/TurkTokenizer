# P504 · TDK destekli ön sözlük ve fiil istemleri

P503 eğitim kararından (yerel kayıt) ve TDK gelişmiş arama incelemesinden (yerel kayıt) sonra iki soruyu birlikte inceliyoruz.

1. Kökü veya türü eksik 635 konumdan hangileri için kayıtlı sözlük kanıtı var?
2. Bitişik bir fiilin istemi, soldaki adın adayları arasında ayrım yapmaya ne zaman yardım ediyor?

## Başlatma

Kullanıcı [BASLAT.cmd](BASLAT.cmd) dosyasını açar. Windows’ta projenin yerel Python ortamı kullanılır. Paket çevrim dışı çalışır. Dosya veya sözcük listesi bir siteye gönderilmez. Yeni eğitim ve kalibrasyon yoktur.

- `status.json` durumu, `runs/<koşu>/run.log` günlüğü gösterir. Aynı anda ikinci kopya çalışmaz.
- Önce 42 küçük tasarım sınaması, ardından donmuş TRAIN adaylarıyla komşuluk taraması yapılır. İzler `tarama.json` ile kapatılır. Aynı hazırlıkla yeniden açıldığında geçerli izden devam edilir.
- Kullanıcı çalıştırdıktan sonra `SONUC.md`, `LATEST_COMPLETE.txt` ve koşu dizinindeki `receipt.json` denetlenir. Geçerli bir sonuç varsa yeniden hesaplanmaz.

## Çıktıları okuma

Önce `on_sozluk.tsv` içinde madde başı ve tür çiftlerine bak. Tek belgedeki tekrarları ayırt etmek için belge sayısı da verilir. `konumlar_635.tsv` ve `yol_132.tsv` adres, yazım, kaynak ve eski öneriyi korur. `istemler.tsv` açık anlam işaretlerini, `baglar.tsv` konumları, `etki.tsv` iki koşulun birlikte ölçümünü gösterir. Ayrıntılı yol indisleri `izler.jsonl.gz` içinde sıfır tabanlıdır.

[Yöntem](YONTEM.md) · Seçilmiş TDK kayıtları (yerel kayıt) · S04 kaynağı (yerel kayıt) · [Koşu denetimi](kosu_denetimi.py)

Çıktılar geliştirme için ajan taslağıdır. P21’in üretim sözlüğüne madde eklenmez, mevcut çözüm yolları silinmez. Kapalı TEST açılmaz.
