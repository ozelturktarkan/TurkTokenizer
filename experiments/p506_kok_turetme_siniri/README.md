# P506 · Kök, türetme ve çekim sınırı

[**BASLAT.cmd**](BASLAT.cmd) ile dört grubu tek seferde çalıştır. Çalışma çevrim dışı ve yerel CPU üzerindedir. Yeni TDK sorgusu yapılmaz. Eğitim ve kalibrasyon yok.

[Önceki inceleme](../p505_tdk_toplu_denetim/KOSU-INCELEMESI.md) · 91 konumun kaynağı (yerel kayıt) · [Yöntem](YONTEM.md)

| Grup | Konum | Soru | Koşu tablosu |
|---|---:|---|---|
| Kök sınırı | 52 | Sözlükteki türemiş başı ayırınca kalan olaylar aynen korunuyor mu? | `sinir_52.tsv` |
| Uyuşmazlık | 6 | Eski önerinin açıklayamadığı farkı başka bir aday açıklıyor mu? | `uyusmazlik_6.tsv` |
| Tür rakibi | 12 | Aynı kökte fiil, sıfat veya özel ad hangi bağlamda isimle yarışıyor? | `tur_12.tsv` |
| Aday yok | 21 | Yazım denemesi ile sınırlı isim taslağı neleri ayrı ayrı açıklıyor? | `bos_21.tsv` |

## Koşuyu izleme

`status.json` ilerlemeyi, `LATEST_RUN.txt` geçerli koşunun klasör adını gösterir. Günlük `runs/<koşu>/run.log` altında. Tamamlandığında ana klasörde `SONUC.md` oluşur. “P506 bitti” demen yeterli.

Aynı başlatıcı yerel tarama tamamlandıysa kayıtlı izlerden rapora devam eder. Tamamlanmış bir koşuda makbuzu denetler. Derlenmiş paket veya önceki kayıt değişmişse koşu durur.

## Çıktılar

- `konumlar_91.tsv` kaynak, eski öneri, aday sayısı, bağlam ve gözlemleri karşılaştırır.
- `adaylar.tsv` her özgün P21 yolu için sözlükte karşılığı bulunan sınırları gösterir. Eşleşme olmayan konumlar ana tabloda kalır.
- `izler.jsonl.gz` ve `girdiler.json` hedeflerle karşılaştırma öncesindeki kayıtları içerir.
- `kontroller.json` ayrılan eski grupları, karşılaştırılamayan konumları ve kaynak incelemesi işaretlerini tutar.
- `result.json`, `SONUC.md` ve `receipt.json` sayımları, raporu ve doğrulama bilgilerini içerir.

Bu bir iç geliştirme incelemesidir. Sözlük maddesiyle örtüşen bir sınır, sözcüğün cümledeki anlamını kanıtlamaz. P21 adayları, kaynak etiketleri ve tam yol ölçütü korunur.
