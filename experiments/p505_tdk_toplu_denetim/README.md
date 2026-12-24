# P505 · Mevlevihane, Melami ve 416 madde–tür çifti

[P504 incelemesinin](../p504_tdk_on_sozluk_istem/KOSU-INCELEMESI.md) devamı. Tek koşuda 18 isim konumu, 10 ayrı sıfat kontrolü ve 573 konumdaki 416 çift incelenir. A1, A2 ve A3 eğitimi yok.

## Çalıştırma

- [BASLAT.cmd](BASLAT.cmd) yerel karşılaştırmayı yapar ve [TDK Güncel Türkçe Sözlük](https://sozluk.gov.tr/) üzerinden eksik madde başlarını sorgular. İlk tam taramada en çok 409 tekil GET isteği var. İstekler arasında iki saniye beklenir. Yalnız beklemelerin toplamı 13 dakika 36 saniyedir. Ağ ve yerel işlem süresi ayrıca eklenir.
- [YEREL.cmd](YEREL.cmd) çevrim dışı çalışır. 416 çiftin tamamını P21 ile karşılaştırır, TDK için yalnız önbelleği kullanır. İki başlatıcıdan birini seçmek yeterli.
- Çevrim içi seçenekte sorgu listesindeki (yerel kayıt) yalnız tekil madde başları, özel ad olabilecekler dahil, HTTPS sorgu metni olarak TDK’ye gider. Cümleler, etiketler, konumlar, model ve dosyalar gönderilmez. Yanıttan tanım ve örnek alınmaz. TDK erişiminde [yöntemdeki](YONTEM.md) durma koşulları geçerli.
- Ağ kesilir veya yanıt tanınmazsa yerel rapor üretilir. `PARTIAL` eksik sorgu olduğunu gösterir. Erişim sorunu giderildiğinde [BASLAT.cmd](BASLAT.cmd) daha önce kaydedilmiş yanıtları ve tamamlanmış yerel taramayı kullanır. `COMPLETE` 409 sorgunun tamamı için tanınan yanıt alındığı anlamına gelir. Sonuçsuz sorgular buna dahildir. Tamamlanmış koşu tekrar başlatılırsa makbuzu doğrulanır.

## Çıktılar

`status.json` son durumu, `SONUC.md` özet ve dosya bağlantılarını verir. `LATEST_RUN.txt` koşu klasörünü gösterir. İlerleme `runs/<koşu>/run.log` dosyasına yazılır. Tamamlandığında “P505 bitti” demen yeterli. Kısmi kaldıysa “P505 kısmi” yazabilirsin.

| Dosya | İçerik |
|---|---|
| `odak_18.tsv` | Bağlam, taslak, kaynak dizisi, eski tür, ajan notu |
| `sifat_10.tsv` | Melami sıfat kontrolleri |
| `yazimlar.tsv` | Ham yazım ile büyük harf ve kesme denemelerinin P21 adayları |
| `toplu_416.tsv` | Her çiftin belge, yazım, aday boşluğu, P21 ve TDK bilgisi |
| `konumlar_573.tsv` | Çiftlerden kaynak konumlarına geri bağlantı |
| `tdk.json` | Bu koşuda başvurulan sorgu kayıtları ve eksikler |
| `kontroller.json` | Dışarıda tutulan gruplar ve sınamalar |

İnceleme notları (yerel kayıt) ajan taslağıdır. [P21](../early/P021/README-STABLE.md) ve P503 eğitim kararı (yerel kayıt) korunur. Kapalı TEST kullanılmaz.
