# P500 · Çoğul tamlayan ve alternatif okumalar

[P499’da](../p499_tamlayan_ve_sayi/KOSU-INCELEMESI.md) çoğul iyeliği zorlamak 315 ek kaynak çiftini dışarıda bıraktı. İkinci kişi adayı bulunan her bağlantıyı ertelemek bütün önerileri durdurdu. P500, başlangıçtaki çiftleri koruyup ek okumaların getirisini ve maliyetini karşılaştırır.

[BASLAT.cmd](BASLAT.cmd) kullanıcı tarafından çalıştırılır. Projenin yerel Python ortamı ve CPU kullanılır. İlerleme `status.json` ve `runs/<koşu>/run.log` içinde görülür. Geçerli ara kayıt varsa aynı başlatıcı raporlamadan devam eder. Tamamlanınca `SONUC.md` yayımlanır ve durum COMPLETE olur.

| Çıktı | Ne gösterir? |
|---|---|
| `etki.tsv` | Dört koşulda kaynak desteği, tekten çokluya geçen konumlar ve ek çift sayıları |
| `ayrisma_36.tsv` | Önceki 36 uyuşmazlığın kaynak biçimi ve yeni destek |
| `aday_ciftleri.tsv` | Her ek çiftin dayandığı eski çift ve okuma türü |
| `baglantilar.tsv` | 423 bağlantı, kaynak durumu ve ayrı yan cümle olasılıkları |
| `koruma.tsv` | P499’dan taşınan yedi sayı ve altı ikinci kişi kontrolü |

[Yöntem](YONTEM.md) · Önceki 36 kayıt (yerel kayıt) · Yol haritası (yerel kayıt)

Bu çalışma arşivdeki P21 adayları üzerinde yürür. Yeni aday üretilmez. Etiket, model, seçilen sürüm ve sözlük sabit kalır. Eğitim, kalibrasyon veya kapalı TEST kullanımı yok.
