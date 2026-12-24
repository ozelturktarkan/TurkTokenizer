# P418 · Açık tamlayan–tamlanan bağları

Ana TRAIN · Geliştirme karşılaştırması · Önceki ajan taslakları

97 cümlede 101 hedef. Önceki açık tamlayanların 50/55 konumunda beklenen bütün uçlar olası çiftler arasında yer aldı. Bu sayıya engellenmiş çiftler de dahildir.

| Durum | Hedef | Önceden bağ var | Önceden bağ yok | Tam eşleşme | Uyuşmazlık |
|---|---:|---:|---:|---:|---:|
| Destekli | 0 | 0 | 0 | 0 | 0 |
| Yalnız varsayım | 5 | 5 | 0 | 5 | 0 |
| Çekimser | 52 | 46 | 6 | — | — |
| Yerel çift yok | 44 | 4 | 40 | — | — |

Tam eşleşme için bütün açık tamlayan adreslerinin tutması gerekir. Varsayım satırı koşullu bir karşılaştırmadır. Çekimser satırlarda seçim yapılmadı.

## İki uçta P416 koşulları

| Dal | Destekli | Bağ varsayılırsa |
|---|---:|---:|
| K03.1 | 0 | 5 |
| K03.2 | 0 | 5 |
| K04.2 | 0 | 0 |
| K05.4 | 0 | 0 |

Dal sayıları bağlam koşulları karşılanan çağrıları gösterir. Bir bağ iki uçta sayılabilir. Aday uyuşmazlıkları ve anahtar listeleri hedef dosyasında ayrıca tutulur.

## Metin tekrarları çıkarılınca

- Destekli grubunda 0 / 98 konum ve 0 tam eşleşme.
- Yalnız varsayım grubunda 5 / 98 konum ve 5 tam eşleşme.

## Açık kalan koşullar

Aynı hedefin birden fazla gerekçesi olabilir.

- Niteleyicinin başka bir okuması var · 57
- Her iki uçtaki yolların tümü birbiriyle uyumlu değil · 57
- Uçlardan biri başka bir tamlamaya katılabilir · 57
- Tamlananın rakip okuması var · 57
- Aynı kesitte kişi uyumlu çift yok · 44
- Fiilimsi veya yan cümle olasılığı · 38
- Tamlayanın rakip okuması var · 36
- Birden çok olası tamlanan · 26
- Arada ad veya derece sözü bulunabilir · 22
- Bağlaç veya eşgüdüm olasılığı · 16
- Aradaki birim başka bir tamlama ucu olabilir · 15
- Aradaki birime uygun niteleyici okuması yok · 13
- Zincirleme tamlama · 6
- Birden çok olası tamlayan · 6
- Kanonik aday yok · 3
- Kesişen veya iç içe geçen bağlar · 3

Kaynak etiketi, model ve kararlı sürüm değişmedi. Bu çalışma bir A3 başarım ölçümü sunmaz. Üç yazım ve 52 eski aday eksikliği ayrı kaldı. Kapalı TEST kullanılmadı.

Hedef ayrıntıları (yerel kayıt) · Tüm çiftler (yerel kayıt) · [Özet](runs/20261217T190407922926Z/result.json) · [Makbuz](runs/20261217T190407922926Z/receipt.json)
