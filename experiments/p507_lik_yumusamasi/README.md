# P507 · -lık, -lik, -luk ve -lük yumuşaması

[**BASLAT.cmd**](BASLAT.cmd) yedi hedefi ve 84 kontrolü tek koşuda inceleyecek. Yerel CPU ve önceki TDK kayıtları kullanılacak. İnternet, eğitim ve kalibrasyon yok.

[P506 incelemesi](../p506_kok_turetme_siniri/KOSU-INCELEMESI.md) · Kaynak konumlar (yerel kayıt) · [Yöntem](YONTEM.md)

## Kapsam

| Grup | Konum | Denetim |
|---|---:|---|
| Altı kökün ünlü öncesi biçimleri | 7 | “bozukluğunun”, iki “adaylığını”, “gençliğimden”, “mezarlığında”, “rekabetçiliği” ve “öncülüğünde” |
| Diğer kök sınırları | 45 | Kayıtlı seçime ve diğer adaylara ait eşleşmeler |
| Ek uyuşmazlıkları | 6 | Fazladan iyelik, çoğul veya hâl kaybı |
| Tür rakipleri | 12 | Yanlış kök türü veya özel ad üzerinden eşleşme |
| Boş adaylar | 21 | Yeni P21 adayı eklenmemesi |

## Koşu ve sonuç

`status.json` ilerlemeyi, `LATEST_RUN.txt` koşu klasörünü gösterir. Günlük `runs/<koşu>/run.log` altında tutulur. Tamamlandığında [başlatıcı](BASLAT.cmd) yeniden çalıştırılırsa mevcut sonuç doğrulanır. Fiziksel tarama kaydı kapanmışsa raporlama bu kayıttan devam eder.

`SONUC.md` koşu özetini ve tablolara bağlantıları içerir. Bittiğinde “P507 bitti” demen yeterli.

- `hedef_7.tsv` ve `kontrol_84.tsv` kayıtlı seçimi ve diğer adayları ayrı ayrı karşılaştırır.
- `konumlar_91.tsv` tüm adresleri, `degisenler.tsv` yeni karşılaştırma görünümü bulunan adresleri içerir. Boş değişiklik tablosunda başlık korunur.
- `ek_ciftleri.tsv` fiziksel ek kimliklerini, `fiziksel_izler.tsv` incelenen sınırları, ham yüzeyi, sonraki sesi ve kalan ekleri gösterir.
- `izler.jsonl.gz`, `girdiler.json`, `kontroller.json`, `result.json` ve `receipt.json` denetim kayıtlarını tutar.

Bu paket P21’in tam yol ölçütünü, sözlüğünü, ek kurallarını ve kimliklerini değiştirmez. Bir karşılaştırmanın kaynakla uyuşması üretim başarısı olarak sayılmaz.
