# P510 · Kök sınırı, çekim ve iyelik

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Tek koşu yerel CPU ile çalışır. TDK’ye yeniden bağlanmaz. [P509’daki](../p509_tdk_ad_denetimi/KOSU-INCELEMESI.md) 807 konum, aynı 1.363 fiziksel iz ve aynı eski seçimler kullanılır.

1. Kaynak çözümle aynı yoldan türetilen 630 ad görünümünde, yalnız sınırı değişen konumlarla ek bir çekim seçeneği de bulunan konumları ayır.
2. 90 hedefin çoklu okuma veren 57’sinde iyelik, hâl ve diğer olay farklarını ayır.
3. Eski 89 önerinin ve 69 doğru seçimin özgün anahtarlarını doğrula.
4. Beş “başkanlığında” ve bir “uzaklığında” konumunu tam cümle ve komşu adaylarıyla incele. Otomatik ipucunu ajan notundan (yerel kayıt) ayrı kaydet.

`status.json` son aşamayı, `runs/<koşu>/run.log` ilerlemeyi gösterir. Koşu sonunda `SONUC.md` üzerinden tablolara ulaşılabilir. Aynı hazırlıkla yeniden başlatılırsa tamamlanan tarama kullanılır. Bitmiş koşunun makbuzu doğrulanır. Tamamlandığında “P510 bitti” demen yeterli.

| Dosya | İçerik |
|---|---|
| `sinirlar.tsv` | Fiziksel ek kimlikleri, türetme dizisi ve sınır sonrası zincir |
| `konumlar_807.tsv` | Bütün konumlar, adaylar, ipuçları ve karşılaştırmalar |
| `kaynak_630.tsv` | Aynı kaynak yolunun farklı sınır gösterimleri |
| `coklu_57.tsv` | Birden fazla ek okuması bulunan hedefler |
| `koruma_69.tsv` | Kayıtlı doğru öneriler ve riskler |
| `secimler_89.tsv` | Eski seçim, hedef ve bunların TDK görünümüyle ilişkisi |
| `kisi_6.tsv` | Altı bağlam, iki iyelik adayı ve ayrı yorumlar |

[Yöntem](YONTEM.md) · [Kararlı P21](../early/P021/README-STABLE.md) · P503 eğitim kararı (yerel kayıt)

İç TRAIN incelemesi ve ajan taslağı. Özgün anahtar, sözlük, etiket, 345.127 kimlik ve üretim korunur. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
