# P539 · Dört grupta karar ve erteleme maliyeti

[BASLAT.cmd](BASLAT.cmd) tek yerel CPU koşusunu başlatır. Çalıştırıcı P21 kilidini, [P538 inceleme kaydını](../p538_dort_grup_kaynak_denetimi/KOSU-INCELEMESI.md) ve paket özetlerini doğrular. 90 yapay sınama geçtikten sonra önceki kararları yeniden üretir ve 27.512 TRAIN cümlesindeki 295.907 uygun konumu denetler. Eğitim, kalibrasyon, ağ erişimi ve üretime aktarım yapılmaz.

## Hedef

P538 ortak koşulundaki 6.966 kaynak eşleşmesi adres düzeyinde izlenir. 31 yeni eşleşme ve geniş koşulun kaybettiği 11 doğru bu toplamın içindedir. İki eski kayıp ve geniş koşulun 15 ek eşleşmesi ayrıca izlenir. Bunların tümü kazanılıp hiçbir eşleşme kaybolmazsa toplam 6.983 olur. Sonuç koşu bittiğinde belli olacak.

## Çalıştırma ve kayıtlar

1. [BASLAT.cmd](BASLAT.cmd) dosyasını aç. İlerleme [status.json](status.json) ve `runs/<koşu>/run.log` içinde izlenebilir.
2. `COMPLETE` durumunda ana rapor `SONUC.md` içinde yer alır. `LATEST_COMPLETE.txt` doğrulanmış koşuyu gösterir. `receipt.json` koşu dizinindeki çıktı özetlerini içerir.
3. İzler kapandıktan sonra `tarama.json` oluşmuşsa değişmemiş paketle yeniden açıldığında kayıtlı izden devam edilir. Tamamlanan koşu yinelenmez.

## Önce hangi tablolara bakmalı?

| Dosya | Gösterdiği sonuç |
|---|---|
| `hedefler.tsv` | 6.966 koruma, iki geri alım, 15 ek eşleşme, 11 risk ve odak dışı etkiler |
| `aday_denetimi_59.tsv` | Her kararın tam adayları, kanıtı, inceleme notu ve koşullara göre uyumu |
| `kazanimlar.tsv`, `kayiplar.tsv`, `odak_disi_degisimler.tsv` | P539 ortak koşulunun ham değişimleri |
| `tek_uyusmazliklar.tsv` | Dört ana dalda erteleme öncesi kaynakla uyuşmayan tek öneriler |
| `tek_puan_disi.tsv` | Kaynak adayı eksik veya etiketi belirsiz tek öneriler |
| `erteleme.tsv` | İki erteleme senaryosunda önlenebilecek uyuşmazlıklar ve vazgeçilen eşleşmeler |
| `erteleme_adresleri.tsv` | Karar ayrılığı bulunan tek öneriler ve işaretleri |

[Yöntem](YONTEM.md) · Sayım hedefleri (yerel kayıt) · [Hazırlık kaydı](preparation.json)
