# P462 · Ettirgen eylem ve ortak ilgeç

İki yeni bağlantıda 2 uyum, 0 uyuşmazlık ve 0 erteleme var. P461’in beş bağlantısının 5 tanesi aynı aday yolları ve görevle korundu.

## İki yeni bağlantı

| Koşul | Öneri | Uyum | Fark | Erteleme | Üç kaynak yolu | Tek üçlü |
|---|---:|---:|---:|---:|---:|---:|
| P461 | 0 | 0 | 0 | 2 | 0 | 0 |
| P461 + ettirgen | 1 | 1 | 0 | 1 | 1 | 0 |
| P461 + ilgeç | 1 | 1 | 0 | 1 | 1 | 0 |
| Birlikte | 2 | 2 | 0 | 0 | 2 | 0 |

Uyum iki adın, ortak başın, dış hâlin ve görevin beklentiyle örtüşmesidir. Üç kaynak yolu, bu bağlantıda her üç kaynak anahtarının da bulunmasını gerektirir. Tek üçlü, her öge için koşullu kümede yalnız birer aday kaldığını gösterir.

| Bağlaç | Bağlam | Bulunan baş | Görev | Uyum | Sol × sağ × baş | Kaynak üçlüsü |
|---|---|---|---|---|---|---|
| 2.1.5387/7 | sesin hızını, şiddetini veya aralığını değiştirebilirsiniz | 2.1.5387/9 | belirtili_nesne | evet | 2 × 2 × 1 | evet |
| 2.1.2928/11 | Küme hizmeti hataları ve uyarıları için | 2.1.2928/13 | ortak_ilgeç | evet | 3 × 3 × 1 | evet |
| 2.1.2596/10 | günlükleri veya bir veri kaynağını açın | 2.1.2596/14 | belirtili_nesne | evet | 1 × 2 × 1 | hayır |
| 2.1.2596/18 | günlüklerden veya veri kaynağından Performans İzleyicisi görünümüne ekleyin | 2.1.2596/24 | kaynak | evet | 1 × 2 × 1 | evet |
| 2.1.5605/10 | günlükleri veya bir veri kaynağını açın | 2.1.5605/14 | belirtili_nesne | evet | 1 × 2 × 1 | hayır |
| 2.1.5605/18 | günlüklerden veya veri kaynağından Performans İzleyicisi görünümüne ekleyin | 2.1.5605/24 | kaynak | evet | 1 × 2 × 1 | evet |
| 2.1.5662/18 | dosyalarını veya günlük verilerini görüntüleyebilirsiniz | 2.1.5662/21 | belirtili_nesne | evet | 4 × 4 × 1 | evet |

## Liste ve ilgeç kapsamı

- “Sesin” ile üç adın kişi uyumu “hızını”yı listeye katmayı destekliyor mu? evet. Tamlayan ve üç adın kaynak yolları birlikte desteklendi mi? evet.
- “İçin”in emir adayı var mı? evet. Öneride kullanıldı mı? hayır. İki adın koşullu yollarında dış belirtme var mı? hayır.
- “Sistem günlüğünü denetlemek” ayrı tutuldu mu? evet. Bu üç sözcüğün kaynak yolları korunuyor mu? evet.

## P461 koruması

- Önceki beş bağlantıda kaynak üçlüsü 3/5. İki “günlükleri” için P317 önerisi ve sonraki komut desteği 2/2.
- “Açabilir ve … görüntülerken” ayrı kaldı mı? evet. “Birden çok günlük” kaydı korundu mu? evet. Tüm korumalar sağlandı mı? evet.
- Diğer 30 bağlaçta 0 puanlanmamış öneri var. Adresler yok. Birden fazla mekanizmanın öneri verdiği adresler yok.
- 84 cümlede 38 bağlaç tarandı. 1.220 sözcüğün önceki izleri ve fiziksel adayları aynı. 51 yapay sınama geçti.

Tek TRAIN belgesinden geliştirme örnekleri kullanıldı. İlişkiler için bağımsız doğruluk ölçülmedi. P21, etiketler ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST yok.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt) · [Veri](runs/20261220T132623634442Z/result.json) · [Makbuz](runs/20261220T132623634442Z/receipt.json)
