# P286 · Kaynak ve doğrulama kaydı

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P285](../p285_geri_vokal_archive/SONUC.md)

Yedi tamamlanmış koşunun hazırlık ve çıktı özetleri kendi makbuzlarıyla denetlendi. Kullanılan koşular ve karar dosyaları aşağıda.

| Aşama | Kayıt | Makbuz |
|---|---|---|
| P206 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p206_person_reading/runs/20261206T093052831446Z/result.json) | [Makbuz](../p206_person_reading/runs/20261206T093052831446Z/receipt.json) |
| P214 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p214_given_transfer/runs/20261206T192709316273Z/result.json) | [Makbuz](../p214_given_transfer/runs/20261206T192709316273Z/receipt.json) |
| P220 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p220_document_name/runs/20261207T003826289387Z/result.json) | [Makbuz](../p220_document_name/runs/20261207T003826289387Z/receipt.json) |
| P221 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p221_surname_reference/runs/20261209T145714039798Z/result.json) | [Makbuz](../p221_surname_reference/runs/20261209T145714039798Z/receipt.json) |
| P222 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p222_external_witness/runs/20261209T194628174117Z/result.json) | [Makbuz](../p222_external_witness/runs/20261209T194628174117Z/receipt.json) |
| P223 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p223_three_documents/runs/20261209T201658181482Z/result.json) | [Makbuz](../p223_three_documents/runs/20261209T201658181482Z/receipt.json) |
| P224 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · [Özet](../p224_institution_heads/runs/20261209T215432021202Z/result.json) | [Makbuz](../p224_institution_heads/runs/20261209T215432021202Z/receipt.json) |

## Kayıtların birleştirilmesi

- P206 odakları (yerel kayıt) 35 sözcük içeriyor. 59 kural dayanağının (yerel kayıt) kimliği ve birim numarası, P21’in eğitim üstverisindeki sözcük ve anahtarla doğrulandı. P15’te özgün sözcük sırası ve cümlesi bağlandı. Aynı sözcük tekrarlandığında ilk eşleşme varsayılmadı.
- P214 paneli (yerel kayıt) için P15’teki yazılış ve P214’te kullanılan kesmesiz küçük harfli biçim ayrı alanlarda. İki ön ad tanığı (yerel kayıt) P15 kaynak satırlarıyla bağlandı. İki farklı cümle tek belgeye ait.
- P221 ve P222 (yerel kayıt) kaynak satırı, cümle kimliği, belge, metin ve sözcükle eşleştirildi. P223 ile P224’te aynı cümle ve başlangıç konumu üzerinden hedefler, 33 yer ve kurum kontrolü ve ek örnekler doğrulandı. P220 ve ek kontroller bağlam dosyasında (yerel kayıt).
- Dış tanıklar (yerel kayıt) dosyasında 30 ayrı belge var. P222’deki 12 tanığın dokuzu P223’ün ilk tanıklarıyla birebir aynı. P223’ün 27 tanığı ile P222’nin 12 tanığını toplama. Her kayıtta kaynak, cümle, belge, hedef bağlantıları ve kök ID’si var. Vikipedi için belge ayrımı kayıtlı arşiv kimliğine dayanır.
- Kök dizini (yerel kayıt) 43 hedef yazılışını P15 TRAIN içinde tam yüzey veya kaynak köküyle arar. 103 eşleşmenin 98’i zaten P221 panelinde. Beş ek kayıt ayrı adres aldı. Bu 103 konumu P21 rakip adaylı eğitim üstverisiyle cümle ve sözcük sırasında karşılaştırdık. P21’in sıklık tabloları ayrıca incelendi.

## Belge ve cümle ayrımı

P221’in [paneli](../p221_surname_reference/source.py), [tanık sayımı](../p221_surname_reference/gate.py) ve [belge filtresi](../p221_surname_reference/pilot.py) esas alındı. Hedef belgedeki tüm panel cümlelerinin imzası [P208’deki](../p208_context_signals/lexicon.py) gibi NFC, Türkçe küçük harf, yalnız harf ve rakamlarla oluşturuldu. Düzeltme için yalnız 76 hedef içinden aynı yazılışlı satırlar tutuldu. Her adreste önce hedef belge, ardından kalan belgelerdeki eşleşen cümleler çıkarıldı. Kalan sayılar kayıtlı iki düzeltme sayacıyla aynı. Kapı puanları yeniden hesaplanmadı.

P222 ve P223’ün dış tanıkları aynı yazılış ve yalın yol için farklı kaynak belgelerden gelir. [P222 kapısı](../p222_external_witness/gate.py) ve P223 kayıtlarında hem sıklık hem de güvenilirlik kanıtı yer alıyor. Ön ad karşılaştırması, hedef ve tanıkta soyadının hemen solundaki sözcüğün tam yazılışına dayanıyor. Bu bir kişi kimliği denetimi değildir.

P15 ve P21 kaynakları proje kökünde TRAIN (yerel kayıt), karşıt aday üstverisi (yerel kayıt) ve sıklık tablosu (yerel kayıt) içinde. Yerleşik adresler cümle ve sözcük dizinini, @ ile sonlanan adresler karakter başlangıcını kullanıyor. [Desen kayıtları](DESENLER.md) ile iki ortak konumun sözcükleri ve cümleleri aynı. Her biri yalnız bir kez gösterildi.
