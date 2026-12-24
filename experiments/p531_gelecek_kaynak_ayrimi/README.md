# P531 · Dört grupta gelecek biçimleri ve olası kaynak sorunları

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Yerel CPU kullanılır. Önce 79 yapay sınama, ardından tek TRAIN taraması ve kayıtların ölçümü yapılır.

| P530’dan gelen grup | Açık | Korunacak | Kök eksiği | Konum |
|---|---:|---:|---:|---:|
| Yalın gelecek | 211 | 180 | 1 | 392 |
| Sağdaki adla niteleme | 117 | 155 | 1 | 273 |
| Zaman ve tarz | 45 | 131 | 0 | 176 |
| Sözlük adı ve diğer rakipler | 13 | 83 | 0 | 96 |
| **Toplam** | **386** | **549** | **2** | **937** |

6.753 eski eşleşmenin 549’u bu dört grupta, 6.204’ü dışarıda. 77 ayrı kontrol bu 6.204’e dahildir. 27.512 cümlede 295.907 uygun TRAIN konumu tekrar değerlendirilir. Bunlar başlangıç sayılarıdır.

- [Durum](status.json) hazırlıkta READY, koşuda RUNNING, makbuz ve denetim tamamlanınca COMPLETE olur. Günlük `runs/<koşu>/run.log` içindedir. Son koşuyu `LATEST_RUN.txt` gösterir.
- Bittiğinde `SONUC.md` ve `LATEST_COMPLETE.txt` yayımlanır. Raporda her koşulun net değişimini ve yeni kayıpları birlikte incele.
- `kaynak_adaylari.tsv` olası kaynak sorunlarını gösterir. Etiketler korunur. `kayiplar.tsv` ve `acik_kalan.tsv` ek koşul için hazırlanır. `tum_degisimler.tsv` tüm koşullardaki farkları içerir.
- FAILED durumunda günlükte hata saklanır. Yeniden başlatıldığında geçerli bir tarama kaydı varsa ölçüm oradan devam eder. Tamamlanmış koşu tekrar açılırsa kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json) · [P530 incelemesi](../p530_gelecek_bas_siniri/KOSU-INCELEMESI.md)

P21 ve üretim korunur. Ağ, eğitim, kalibrasyon, DEV ve kapalı TEST kullanılmaz.
