# P532 · Başlık tekrarı ve yan cümle bağlantısı

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Yerel CPU’da 66 yapay sınama, tek TRAIN taraması ve kayıtların ölçümü yapılır. Ağ, eğitim, kalibrasyon, DEV ve kapalı TEST kullanılmaz.

| P531 ek kararının gerekçesi | Kayıp | Kazanım | Konum |
|---|---:|---:|---:|
| Yinelenen başlık | 1 | 4 | 5 |
| İçerik adı ve aktarım | 2 | 3 | 5 |
| Yeterlik ve derece | 0 | 2 | 2 |
| Durum değişimi | 0 | 5 | 5 |
| **Toplam** | **3** | **14** | **17** |

Korunacak 6.764 eşleşmenin 14’ü bu tabloda, 6.750’si sabit grupta. İlk “bakacak” sabit kontrol, ikinci kullanım üç kayıptan biridir. 295.907 uygun konum taranır. Bunlar koşu öncesi değerleridir.

- [Durum](status.json) hazırlıkta READY, koşuda RUNNING ve tüm denetimler geçince COMPLETE olur. Günlük `runs/<koşu>/run.log` içindedir. `LATEST_RUN.txt` koşu adını gösterir.
- Bittiğinde `SONUC.md` ve `LATEST_COMPLETE.txt` yayımlanır. `etkin_17.tsv`, `kayip_3.tsv` ve `kazanim_14.tsv` tüm koşulları gösterir. `baslik_cifti_2.tsv` iki soruyu karşılaştırır.
- `kaynak_adaylari.tsv` olası kaynak sorunları için inceleme listesidir. İşaretler ana puanlamayı değiştirmez. `degisimler.tsv`, `kayiplar.tsv` ve `acik_kalan.tsv` ortak koşula aittir.
- FAILED durumunda günlükteki son hata saklanır. Geçerli tarama kaydı varsa aynı hazırlıkla yeniden açıldığında ölçümden devam eder. Makbuz varsa yalnız kayıtları doğrular.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [P531 incelemesi](../p531_gelecek_kaynak_ayrimi/KOSU-INCELEMESI.md)
