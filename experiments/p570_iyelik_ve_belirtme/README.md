# P570 · Üçüncü tekil iyelik ve belirtme

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [Hazırlık kaydı](preparation.json) · [P569 incelemesi](../p569_kaynak_ve_gorev/KOSU-INCELEMESI.md)

## Çalıştırma

Kullanıcı bu klasördeki `BASLAT.cmd` dosyasına çift tıklar. Tek yerel CPU koşusunda iki koşul birlikte değerlendirilir. İlk aşama P21 kilidini ve kaynak makbuzlarını denetler. Ardından 69 yapay sınama, aday izleri, kaynak karşılaştırması ve son denetim gelir. Eğitim, yeniden kalibrasyon, eşik araması veya üretim değişikliği yapılmaz. Kapalı TEST açılmaz.

## İnceleme kapsamı

P569'un temel aldığı 2.497 cümlede P567'nin etiketsiz izlerine kaydettiği alternatifler okunur. Bu izler P185 kararı ve önceki adaylar üzerinden elde edilmiştir. Aynı ad kökü, son tür ve aynı önceki ek zincirinde yalnız `POSS_3_SING` ile `CASE_ACC` arasında ayrılan iki kayıtlı aday değerlendirilir. Bu kapsam mevcut alternatif çiftleriyle sınırlıdır.

| P569’da kayıtlı durum | Konum |
|---|---:|
| Kaynakla eşleşen mevcut seçim | 140 |
| Kaynakla eşleşen alternatif | 20 |
| İki yolun da kaynakla uyuşmadığı “notları” | 1 |
| Belirsiz referans | 4 |

20 fırsatın 16’sı belirtme, dördü iyelik yönünde. 140 doğru, 22.021 genel doğrunun içindedir. Yerel grup, daha önce geri alınan dört doğruyu ve bir panel konumunu içerir. Belirsizler ayrı sayılır.

## Karar ve ölçüm

- Dar koşul ana karşılaştırmadır. Tamlayan ve kişi, sağdaki ölçü veya yan cümle, niteleyici, çatı ve nesne bağlantısını birlikte inceler. Birleşik kanıt zayıfsa mevcut seçimi tutar.
- Geniş koşul dar önerilere daha zayıf ilgi ve etkin eylem bağlantılarını ekler. Kazanç ve risk yan yana gösterilir. Sonuçlara bakarak otomatik kol seçimi yapılmaz.
- Komşular aynı metin grubundan gelir. Satır ve noktalama sınırları denetlenir. Komşunun mevcut aday önerisi BPE’ye dönmüş olabilir. Hedefin kabul yolu ise her iki kolda da değişmeden kalır.
- Üçüncü çoğul iyelik adayının fiziksel yolu, aynı kök ve önceki ekler üzerinden ayrıca araştırılır. Kaynak etiketi karar kuralına verilmez. Üçüncü yolun gözlenmesi kazanım sayılmaz.
- P21 adaylarının kimlikleri, kod çözümü ve tam metin geri dönüşü doğrulanır. İki kolda da yalnızca karşılaştırma kopyasında, zaten kabul edilmiş konumun alternatif kimlikleri değerlendirilir. A2’nin seçeceği yol değiştirilmez. Bu önerilere eski güven olasılığı atanmaz.
- Mühürlenen izlerden sonra DEV ve P225 referansları ile P569 grupları okunur. Kaynakla uyum tam çözümlemeye göre ölçülür. P225 için fiziksel kimlikler de gerekir. Her kolun 28.450 konumu, 28.285 dış konumu ve koruma adresleri denetlenir. Kayıp oluşursa açıkça raporlanır.

DEV ve P225, tasarımda incelenen geliştirme ve regresyon verisidir. Öneri kazancı bağımsız doğruluk artışı veya kalibre edilmiş yeni model sonucu sayılmaz. Bir A3 değişikliği uygulanacaksa yeni A2 kalibrasyonu ayrıca gerekir.

## Kayıtlar

`status.json` ilerlemeyi, `LATEST_RUN.txt` koşu klasörünü gösterir. Günlük `runs/<koşu>/run.log` dosyasındadır. Geçerli iz makbuzu varsa başlatıcı karşılaştırmadan devam eder. Tamamlanmış koşu açıldığında mevcut kayıtları doğrular. Başarıyla bitince bu klasörde `SONUC.md`, `LATEST_COMPLETE.txt` ve koşuda `receipt.json` bulunur.

| Koşu dosyaları | İçerik |
|---|---|
| `inceleme_165.tsv`, `firsat_20.tsv`, `koruma_140.tsv` | İki yön, bağlam, ekler, adaylar ve kol bazında etkiler |
| `ucuncu_yol.tsv`, `belirsiz_4.tsv` | “Notları” ve kaynak belirsizlikleri |
| `kazanclar.tsv`, `kayiplar.tsv`, `degisenler.tsv` | İki kolun birleşimi. Dar öneriler geniş kümenin içindedir |
| `kalan_firsatlar.tsv` | Dar koşulun kullanmadığı fırsatlar |
| `karsilastirma.tsv`, `kaynak_olcumleri.tsv`, `gerekceler.tsv` | Gruplar, DEV ve P225 sonuçları, kural bazında etkiler |
| `kararlar.tsv.gz`, `koruma_22021.tsv.gz`, `engellenen_27.tsv`, `panel_515.tsv` | Tüm adresler ve koruma grupları |

Tablolarda P569 sütunları aynen saklanır. Öneri etkileri için `dar_effect` ve `genis_effect`, aday değişimleri için `dar_changed` ve `genis_changed` okunur. 489 tarihsel eşleşmenin başlangıçta 484’ü doğru kabul, beşi BPE’dir. Tarihsel konumların aynı kalması ve fiziksel doğru kabuller ayrı raporlanır.
