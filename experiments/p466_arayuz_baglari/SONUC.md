# P466 · Arayüz adları ve yönergeler

**Beklenen ad sınırı ve bağlantı 12/14 konumda bulundu.** Tekrarlanan metinler bir kez sayıldığında 10/12. 1 uyuşmazlık ve 1 erteleme var.

## Dallar

| Dal | Bağ | Tekrarsız bağ | Erteleme | Yanlış bağ | Boş aday | Bağ ve uyumlu yol | Bağ ve kaynak* | Tercih* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| K07.1 Seçilen etiket | 5/5 | 4/4 | 0 | 0 | 3 | 2/5 | 2/2 | 2/2 |
| K07.2 İşlem ortamı | 2/3 | 2/3 | 1 | 0 | 3 | 0/3 | — | — |
| K07.3 Araca bağlı tamlayan | 2/3 | 2/3 | 0 | 1 | 1 | 1/3 | — | — |
| K07.4 Doğrudan yönerge | 3/3 | 2/2 | 0 | 0 | 0 | 3/3 | 2/2 | 3/3 |

\* Bağla birlikte hedefin kaynak veya tercih edilen anahtarı aranır. Payda yalnız ilgili anahtarın bulunduğu tam aday listeleridir. Çizgi uygun aday olmadığını gösterir. Kaynak ve tercih büyük harfli “Açın” için farklıdır. Etiket değişmedi.

## Ayrı kontroller

- Tıklama dışındaki beş belirtme örneğinde 0 yanlış K07.1 önerisi ve 0 diğer dal önerisi var.
- Ek ilgi bağında 1/1 sınır ve bağlantı uyumu.
- Hedef ve kontrollerin dışında 4 ek öneri. Arşiv adaylarından farklı liste sayısı 0.
- 29 yapay sınama geçti. 187 sözcük izi kaydedildi.

Bu inceleme önceden görülmüş TRAIN kayıtlarındaki ajan beklentilerini ölçer. Bir adayın yokluğu seçici hatası sayılmadı. Bağlamla bulunan görev tek başına tam yol veya anlam doğrulaması sağlamaz. P21 ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

Ana konumlar (yerel kayıt) · Kontroller (yerel kayıt) · Dallar (yerel kayıt) · Karşılaştırma (yerel kayıt) · Denetimler (yerel kayıt) · [Sonuç](runs/20261220T144738732506Z/result.json) · Birimler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261220T144738732506Z/receipt.json)
