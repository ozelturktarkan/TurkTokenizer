# P537 · Kök sınırı ve ek fiil

P536’nın dar koşulundaki 6.918 eşleşmeyi korumayı ve geniş koşulun 16 ek eşleşmesini kazanmayı amaçlar. Dört grup tek yerel TRAIN taramasında incelenir. [Yöntem](YONTEM.md) · [P536 incelemesi](../p536_dort_grup_aday_secimi/KOSU-INCELEMESI.md)

## Çalıştırma

1. Windows’ta [BASLAT.cmd](BASLAT.cmd) dosyasını aç. Projenin mevcut yerel Python ortamını kullanır.
2. [status.json](status.json) ve `runs/<kimlik>/run.log` ilerlemeyi gösterir. Aynı hazırlıkla tekrar başlatılırsa doğrulanmış, tamamlanmış tarama kaydını yeniden kullanır.
3. Durum `COMPLETE` olduğunda bu dizindeki `SONUC.md` raporunu aç. `FAILED` durumunda koşu kimliği ve günlükteki son hata inceleme için yeterlidir.

## Sonuçları okuma

- `hedefler.tsv` her koşulun toplam kaybını, 16 ek kazanımdan kaçını aldığını ve bunun dışındaki kazanımları ayrı verir. `koruma_6918.tsv` ile `ek_kazanim_16.tsv` aynı adresi iki kez saymaz.
- `aday_denetimi_28.tsv` önceki iki kararı, seçilen adayları, gerekçeyi ve ek fiil tanıklarını gösterir. `yol_ozeti.tsv` dört grubun karşılaştırmasıdır.
- `genis_kayip_5.tsv`, `eski_farkli_2.tsv`, `esitlik_1.tsv` ve `puan_disi_1.tsv` P536’da farklı davranmış alt kümelerdir. `kaynak_kontrol_4.tsv` tartışmalı dört etiketi izler.
- `kazanimlar.tsv`, `kayiplar.tsv`, `farkli_yanlis.tsv` ve `odak_disi_degisimler.tsv` P537 ortak koşuluna aittir. `tum_degisimler.tsv` bütün koşulları içerir. `acik_kalan.tsv` iki daldaki puanlanabilir tek önerilerden kaynakla uyuşmayanları gösterir.
- `kontroller.json`, `result.json` ve `receipt.json` sayaçları ve dosya bütünlüğünü denetlemek içindir.

Veri, etiket, P21 ve üretim kararı sabittir. Eğitim veya kalibrasyon yapılmaz.
