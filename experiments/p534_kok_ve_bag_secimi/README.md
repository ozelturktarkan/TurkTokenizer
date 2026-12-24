# P534 · Ad kökü ve fiilimsi bağlantısı

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Yerel CPU’da önce 70 yapay sınama yapılır. Ardından tek karar taramasında 295.907 uygun TRAIN konumu için önceki seçimler ve yeni koşullar hesaplanır. Ağ, eğitim, kalibrasyon, DEV ve kapalı TEST kullanılmaz.

P533’te ekli kök ve ortak koşul 6.812’şer eşleşme elde etti. İki koşulun doğru seçtiği adresler farklı. P534’ün başlangıç noktası **ekli kök** seçimidir.

| 260 konumdaki ölçüm grubu | Sayı |
|---|---:|
| P532’de eşleşip iki P533 koşulunda kaybedilen | 52 |
| Yalnız P533 ortak koşulunda eşleşen | 46 |
| İki P533 koşulunda da açık kalan diğer örnekler | 18 |
| Ekli kök seçimiyle eşleşen, korumaya dahil | 143 |
| Kaynak adayı eksik olan, puan dışı | 1 |
| **Toplam** | **260** |

143 eşleşmeye odak dışındaki 6.669 eşleşme eklenince koruma hedefi 6.812 olur. Bunlar koşu öncesi sayılardır.

## Sonucu okuma

- [Durum](status.json) hazırken READY, çalışırken RUNNING, denetimler tamamlandığında COMPLETE olur. `LATEST_RUN.txt` koşu adını, `runs/<koşu>/run.log` ilerlemeyi gösterir.
- Koşu sonunda `SONUC.md` ve `LATEST_COMPLETE.txt` yayımlanır. `hedefler.tsv` yedi koşulun kazanım ve kayıplarını karşılaştırır. `odak_260.tsv` her seçim için kanıtları içerir.
- `geri_alinan.tsv` ve `ek_eslesmeler.tsv` ortak koşulda yakalanan iki hedefi gösterir. `kayiplar.tsv` eski eşleşmelerden vazgeçilenleri, `farkli_yanlis.tsv` başka bir yanlış yola geçilenleri listeler. Diğer koşulların değişimleri `tum_degisimler.tsv` içinde izlenebilir.
- FAILED durumunda hata günlükte kalır. Aynı hazırlıkla tekrar açıldığında geçerli tarama kaydı varsa ölçümden devam edilir. Makbuz varsa yalnız kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [P533 incelemesi](../p533_kok_tur_ve_hal/KOSU-INCELEMESI.md)
