# P428 · Yüklem kanıtının güvenilirliği

Ana TRAIN · 29 bağlantı, 28 farklı içerik, sekiz belge · Ajan taslağı

P427’de askıdaki 22 bağın **20** tanesinde yüklem desteği korundu. **2** bağda son dayanak da zayıfladı. Önceden açık yedi bağla birlikte **9** bağ açık kaldı. “Bunu için” kaynak kontrolü ayrıca tutuldu.

## Aynı aralıkta beş ölçüm

| Yöntem | Çekimli yol / 41 | Yüklem konumu / 26 | Askı / 29 | Askıdan çıkan | Açık / 29 | Toplam askı / 143 | Açık / 143 |
|---|---:|---:|---:|---:|---:|---:|---:|
| P427 | 41 | 26 | 22 | 0 | 7 | 135 | 8 |
| KABA | 30 | 19 | 18 | 4 | 11 | 131 | 12 |
| EMIR | 40 | 25 | 21 | 1 | 8 | 134 | 9 |
| COGUL | 36 | 22 | 21 | 1 | 8 | 134 | 9 |
| BAGLAM | 35 | 21 | 20 | 2 | 9 | 133 | 10 |

P427 kayıtlı başlangıçtır. KABA bütün ikinci çoğul emirleri ve çoğul ad rakibi bulunan üçüncü tekil geniş zamanları yüklem desteğinden çıkarır. EMIR ilgeç ve mastar bağlamını, COGUL aynı gövdeli çoğul ad ile niteleyiciyi, BAGLAM bu iki denetimi birlikte kullanır. Son iki sütuna önceki 113 askı ve bir açık kaynak kontrolü dahildir.

## Önceden belirlenen okuma kontrolleri

Hücrelerde en az bir çekimli yolun yüklem kanıtı olarak kalıp kalmadığı gösterilir. Beklentiler geliştirme sırasında incelenen örneklerden gelir.

| Adres | Kesit | Beklenti | P427 | KABA | EMIR | COGUL | BAGLAM | Beklentiyle uyum |
|---|---|---|---|---|---|---|---|---|
| 2.1.87/5 | seçenekleri açıklar | var | var | yok | var | var | var | evet |
| 2.1.4419/11 | hücresi seçin | var | var | yok | var | var | var | evet |
| 2.1.6422/5 | yapmak için | yok | var | yok | yok | var | yok | evet |
| 2.1.6543/9 | olan işlemler | yok | var | yok | var | yok | yok | evet |
| 2.1.6543/9 | diğer görevler | yok | var | yok | var | yok | yok | evet |
| 3.5.159/4 | bazı şeyler | yok | var | yok | var | yok | yok | evet |
| 3.5.159/4 | yapmak istiyorum | var | var | var | var | var | var | evet |
| 3.321.29/22 | sunduğu projeler | yok | var | yok | var | yok | yok | evet |

## BAGLAM ile kanıtı değişen bağlantılar

| Adres | Sol ve sağ uç | Zayıflayan yol sayısı | Dayanağı kalmayan konum | Kalan dayanak | Bağ |
|---|---|---:|---|---|---|
| 2.1.6422/5 | için sertifikaları | 1 | için | — | askıdan çıktı |
| 2.1.6543/9 | için anlamı | 3 | işlemler, görevler | — | önceden açık |
| 3.5.159/4 | için bazı | 1 | şeyler | istiyorum | askı sürüyor |
| 3.321.29/22 | için yabancı altı | 1 | projeler | — | askıdan çıktı |

## Kapsam ve sınırlar

BAGLAM ile askıda kalan 20 bağ 19 farklı içerikte. 2.1 belgesinde 22 bağın 15 tanesi, diğer yedi belgede 7 bağın 5 tanesi askıda. Yinelenen iki kaydın izleri aynı.

25 yapısal sınama geçti. P427’nin dört eski örneği, iki doğal ve beş kurma kontrolü, P417’nin üç yazım ve 52 aday eksikliği adresi ayrı taşındı. Bu kontroller yeniden puanlanmadı.

Her karar koşulludur. Askıdan çıkmak, tamlama bağının doğru olduğu anlamına gelmez. P424 engeli sürüyor. P21 ve adayları değişmedi. Eğitim yapılmadı, kapalı TEST açılmadı. Bu geliştirme karşılaştırması bağımsız doğruluk ölçmez.

29 satırlık tablo (yerel kayıt) · Yol izleri (yerel kayıt) · Kontroller (yerel kayıt) · Karşılaştırma (yerel kayıt) · [Özet](runs/20261218T003224277151Z/result.json) · [Makbuz](runs/20261218T003224277151Z/receipt.json)
