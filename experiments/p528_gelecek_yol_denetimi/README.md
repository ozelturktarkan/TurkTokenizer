# P528 · Gelecek zamanı ve sıfat-fiil ayrımında 38 uyuşmazlık

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Aynı yerel CPU koşusunda P527 ek, P528 dar ve P528 ek karşılaştırılır.

| P527 ek kararları | Konum | P528’de ölçülecek |
|---|---:|---|
| Kaybedilen eşleşmeler | 20 | Kaçı geri geldi? |
| Bir yanlıştan başka bir yanlışa geçenler | 18 | Kaçı kaynakla eşleşti? |
| Yeni kazanımlar | 79 | Aynı kural kaçıyla uyumlu kaldı? |
| **Toplam** | **117** | **Ortak karar alanı** |

6.661 eşleşmenin 79’u yeniden değerlendirilecek. Diğer 6.582’sinde P527 kararı yeniden hesaplanıp aynı kaldığı denetlenecek. Bu sayılar başlangıç değerleridir. 27.512 cümledeki 295.907 uygun TRAIN konumu taranacak. 14 çoğul baş ile 14 kaynak inceleme örneği ayrı izlenecek.

- [Durum](status.json) başlangıçta READY, çalışırken RUNNING, onaylanmış çıktılarda COMPLETE gösterir. Günlük `runs/<koşu>/run.log` içinde tutulur. Son koşunun adı `LATEST_RUN.txt` dosyasındadır.
- Tamamlanınca `SONUC.md` raporunu ve `LATEST_COMPLETE.txt` kaydını kontrol et. 38 hedef `odak_38.tsv`, etkin kararlar `etkin_117.tsv`, tüm korumalar `koruma_6661.tsv` dosyasındadır.
- FAILED durumunda günlük son hatayı içerir. Aynı paket yeniden açılırsa tamamlanmış tarama doğrulanarak ölçümden devam edilir. Makbuz varsa yalnız kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · [P527 incelemesi](../p527_gelecek_sifat_fiil/KOSU-INCELEMESI.md) · [Hazırlık](preparation.json)

Bu çalışma mevcut TRAIN üzerinde geliştirme denetimidir. Üretim, P21, etiketler ve modeller korunur. Ağ, eğitim, kalibrasyon, DEV ve kapalı TEST kullanılmaz.
