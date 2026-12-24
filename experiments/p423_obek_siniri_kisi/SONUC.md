# P423 · Öbek sınırı ve yüklem kişisi

- **Kısa TRAIN** · kesit bitti · ayrım yok
- **TRAIN · isterseniz** · 2. çoğul · özne yorumu zayıflıyor
- **Kurma · engelliyor** · 3. tekil · özne olabilir

Önceki 201 bağın 0 tanesinde ZED’e göre deneme kararı değişti. 11 ek kesit bağ sayımına alınmadı. Hiçbir seçim uygulanmadı.

## İlk öbek ayrı bir özne olabilir mi?

E, belirtme hâlinde biten iki paralel öbeğin ortak tanığıdır. K, tekil ad öbeği ile yüklemin kişi uyumudur. EK iki işareti birleştirir. Uyum, özne olasılığını açık bırakır. Uyumsuzluk tek başına belirtisiz tamlamayı kanıtlamaz.

| Kayıt | E | İncelenen devam | Kişi | K | EK |
|---|---|---|---|---|---|
| 2.1.3367 | var | denetlemek | kesit bitti | belirsiz | ayrım yok |
| T+ | var | denetlemek isterseniz | 2. çoğul | uyumsuz | özne yorumu zayıflıyor |
| T3 | var | denetlemek isterse | 3. tekil | uyumlu | özne olabilir |
| W | var | engelliyor | 3. tekil | uyumlu | özne olabilir |
| F3 | var | denetliyor | 3. tekil | uyumlu | özne olabilir |
| F2 | var | denetleyin | 2. çoğul | uyumsuz | özne yorumu zayıflıyor |
| TEK | yok | denetleyin | 2. çoğul | uyumsuz | ayrım yok |
| GEN | var | denetler | ortak çekim yok | belirsiz | ayrım yok |
| Y | yok | bakıyor | 3. tekil | uyumlu | ayrım yok |
| 1.15.172 | yok | çalındı | 3. tekil | uyumlu | ayrım yok |
| A | yok | açıldı | 3. tekil | uyumlu | ayrım yok |
| X | yok | açıldı | 3. tekil | uyumlu | ayrım yok |
| 2.1.2004 | var | — | sınır | belirsiz | ayrım yok |

## İki olası öbek sınırı

İlk satırda özne ayrı, ikinci satırda ilk adlar nesnenin içinde düşünülüyor. Köşeli ayraçlar yalnızca iki okuma olasılığını gösteriyor.

**T+**

- `[Dizin hizmeti] [erişimini veya nesne erişimini] denetlemek isterseniz`
- `[Dizin hizmeti erişimini veya nesne erişimini] denetlemek isterseniz`

**W**

- `[Evin kapısı] [girişini veya otopark girişini] engelliyor`
- `[Evin kapısı girişini veya otopark girişini] engelliyor`

## Karşılaştırmalar

- 2.1.3367 ve T+ için birleşik işaret ayrıştı.
- T+ ve W için birleşik işaret ayrıştı.
- T+ ve T3 için birleşik işaret ayrıştı.
- F3 ve F2 için birleşik işaret ayrıştı.
- F2 ve TEK için birleşik işaret ayrıştı.
- A ve X için birleşik işaret aynı kaldı.

T+ ve T3 yalnız son sözcükteki kişi bakımından karşılaştırılır. F3 ve F2’de kip de değişir. F2 ile TEK paralel öbeğin katkısını gösterir. A ve X aynı fiille biter. Kısa TRAIN ile T+ aynı kaydın iki görünümüdür.

## Ek kesitler

- 1.15.172 · TRAIN · evin kapısı çalındı
- 2.1.3367 · TRAIN · Dizin hizmeti erişimini veya nesne erişimini denetlemek
- X · kurma · Dizin hizmeti açıldı
- Y · kurma · Evin kapısı bahçe duvarına bakıyor
- W · kurma · Evin kapısı girişini veya otopark girişini engelliyor
- T+ · TRAIN · Dizin hizmeti erişimini veya nesne erişimini denetlemek isterseniz
- T3 · kurma · Dizin hizmeti erişimini veya nesne erişimini denetlemek isterse
- F3 · kurma · Dizin hizmeti erişimini veya nesne erişimini denetliyor
- F2 · kurma · Dizin hizmeti erişimini veya nesne erişimini denetleyin
- GEN · kurma · Dizin hizmeti erişimini veya nesne erişimini denetler
- TEK · kurma · Dizin hizmeti erişimini denetleyin

## Kayıtlı 201 bağ

Sıra varsayım / askıda / engelli. P422 ZED temel alındı. Yalnız iki eski bağ yeniden gözlenebilir. Diğer 199 bağın kararı korunur.

| Grup | ZED | ZED ve EK |
|---|---|---|
| Eski hedef | 22 / 0 / 0 | 22 / 0 / 0 |
| Uygun varsayım | 6 / 0 / 0 | 6 / 0 / 0 |
| Yanıltıcı | 0 / 3 / 0 | 0 / 3 / 0 |
| Belirsiz | 0 / 1 / 0 | 0 / 1 / 0 |
| Engelli | 0 / 0 / 164 | 0 / 0 / 164 |
| P421 beklenen | 3 / 0 / 1 | 3 / 0 / 1 |
| P421 yanıltıcı | 0 / 1 / 0 | 0 / 1 / 0 |

21 yapısal sınama geçti. Ajan taslağı ve geliştirme gözlemidir. Genel doğruluk ölçülmedi. Üç yazım ve 52 aday eksikliği ayrı kaldı.

Bağlar (yerel kayıt) · Kesitler (yerel kayıt) · [Sayımlar](runs/20261217T224659687726Z/result.json) · [Makbuz](runs/20261217T224659687726Z/receipt.json)
