# P30 — A2 roles kanıtının TRAIN belgesine bağımlılığı

**İç içe belge doğrulamasında P29'a göre doğru tam morfolojik kabul +4, uyuşmaz + belirsiz kabul +2 değişti.** Önceden belirlenen dört birincil koşul birlikte geçmedi; bu hipotez çözülmüş sayılmadı. Tam DEV regresyonunda P28'e göre doğru kabul +28, riskli kabul +2. P21 seçili kararlı sürüm olarak kaldı.

## Tek hipotez ve uygulama

P29, roles bilgisinin A2 olasılık hatasını düşürdüğünü fakat yanlış kabulü her grupta azaltmadığını gösterdi. P30'da ilişki çiftlerinin tek bir TRAIN belgesine bağımlılığı sınandı. Sözcük kimliğine veya görülen/görülmemiş yüzeye özel karar eklenmedi.

P27'nin 271 TRAIN belgesindeki 27512 cümlesi aynı denetimlerden geçirildi. 226208 komşu ilişki çiftinin toplamları, sol/sağ sayımları, 607 durumluk söz varlığı ve bütün morfolojik birimlerin referans anahtar özeti P27 ile **birebir eşleşti**. Çözülemeyen, güvensiz veya arada sınır bulunan birimlerin üzerinden yeni bağlantı kurulmadı. Etiketler, adaylar ve fiziksel kök/ek yolları değiştirilmedi.

Her ilişki puanı için tam TRAIN hesabına ek olarak her seferinde bir belge çıkarılarak 271 hesap yapıldı. Tam tablonun işaretini koruyan en küçük büyüklük alındı; herhangi bir belgeyi çıkarmak ilişkiyi sıfırlıyor veya tersine çeviriyorsa sonuç sıfıra çekildi. Yumuşatma 100, önsel .5, kesme ±2, mesaj çarpanı .25 ve tam TRAIN söz varlığı sabit. Bu, **belge duyarlılığına yönelik sabit bir sezgisel filtre**; güven aralığı veya genelleme garantisi değildir.

608×608 tabloda son satır/sütun görülmemiş durumlara ayrıldı. Güvensiz birimin `None` durumu nötr kalır ve görülmemiş bir durumla karıştırılmaz. 369664 tablo hücresi P27'nin tekil formülüyle doğrulandı; en büyük sayısal fark 2.22e-16. 294170 hücrenin büyüklüğü küçüldü, 79102 hücre sıfırlandı. Hiçbir çift puanı işaret değiştirmedi veya büyümedi. Zincirdeki başka etkiler değişebildiğinden bu özellik **son A2 destek/çatışma değerinin mutlaka küçüleceği anlamına gelmez**.

P28'in ham metin planını, güvenli fiziksel adaylarını ve P21 skor kayıtlarını kullanan `RoleEvidence.prepare` yöntemi aynen miras alındı. Yalnız ilişki tablosu değişti. P21'in toplam/yerel/bağlam A3 puanları ve seçtiği analizler aynı kaldı. Roles desteği ve çatışması yalnız A2'ye iki ayrı sinyal olarak verildi; öneri nesnesine eklenmedi.

## Öğrenme ve değerlendirme düzeni

Tarif ve kaynak özetleri TRAIN sayımından önce donduruldu. İki yeni A2 katsayısı, P28 ile aynı 24 CALIB fit belgesindeki P25 OOF temel logitlerde öğrenildi. Temel A2 katsayıları sabit; iki sinyal, sabit terim yok, ortalama çıkarılmadan RMS ölçekleme, .01 L2, sıfır başlangıç, L-BFGS-B en çok 200 adım, ftol 1e-12/gtol 1e-8. 15604 fit birimi ve 941 uyuşmaz etiket aynı kaldı.

İç içe doğrulamada P29'un dört dış grubu ve altı 12-belgelik iç temel kapısı aynen kullanıldı. Her dış grupta kalan 18 belgenin iç OOF logitleriyle iki yeni katsayı öğrenildi. Dış 6 belgenin etiketleri katsayıya, ölçeğe veya eşiğe girmedi. Dış tahminlerin temel kapıları P25'in aynı 18-belgelik modelleridir. 46812 iç OOF tanığı, altı temel eğitim nüfusu ve dört residual eğitim nüfusu/ölçeği doğrulandı.

Tam ve iç içe modellerin eşikleri, diğer 17 CALIB belgesinde aynı P21 kuralıyla seçildi: en az 300 kabul, en az 5 belge, tek taraflı Wilson alt skor ≥.99, eşit puanı bölmeme. Tam ve dört dış residual modelin eğitimi bitmeden dış değerlendirme veya DEV sonucu ölçülmedi. Sonuçlardan sonra yeniden eğitim, eşik/özellik taraması veya kazanan grup seçimi yapılmadı.

| Model | Destek katsayısı | Çatışma katsayısı | Eşik |
|---|---:|---:|---:|
| Tam P30 | 0.170221714 | -0.107269445 | 0.883598395353 |
| Dış grup 1 | 0.178654601 | -0.092627589 | 0.894916968373 |
| Dış grup 2 | 0.171091348 | -0.081174660 | 0.874241948698 |
| Dış grup 3 | 0.165482272 | -0.119719768 | 0.882770868577 |
| Dış grup 4 | 0.170474474 | -0.124616090 | 0.883936737944 |

Katsayılar RMS ile ölçeklenmiş özellikler içindir; ölçekler model JSON dosyalarında saklıdır. Eşik kuralı tek başına nüfus doğruluğu garantisi değildir.

## Birincil sonuç: P29 ile aynı dış belgeler

1511 cümle, 16184 kaynak sözcük. Bu sayımlar tam DEV ile aynı nüfus değildir.

| Sistem | Doğru tam MORPH | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| Aynı dış temel A2 | 13350 | 128 | 2 | 2635 |
| P29 roles | 13399 | 129 | 2 | 2585 |
| P30 belge kararlılığı | 13403 | 131 | 2 | 2579 |

69 bölünmüş kaynak sözcük ayrıca izlenir; 6 tanesinde MORPH alt aralığı vardır. Alt aralıklar tam sözcük başarısı sayılmadı.

P29 → P30 Brier: 0.031694959 → 0.031685710; log-loss: 0.111247301 → 0.111238166. Ölçüm uygun ve çözülmüş 15604 birim üzerindedir. Daha düşük daha iyi.

Doğru kabulde 17 kazanım / 13 kayıp; riskli kabulde 3 ekleme / 1 kaldırma. Birincil koşullar: `{"lower_pooled_brier": true, "more_correct_source_accepts": true, "no_more_source_risk": false, "no_more_unit_risk": false}`.

| Dış grup | Brier farkı P30−P29 | Doğru kabul farkı | Riskli kabul farkı |
|---|---:|---:|---:|
| 1 | +0.000001813 | -7 | +1 |
| 2 | -0.000028880 | +3 | -1 |
| 3 | -0.000014633 | +3 | +1 |
| 4 | +0.000019190 | +5 | +1 |

Sabit modellerle 2.000 tekrar/tohum 3001 belge bootstrap özeti:

```json
{
  "pooled_brier_delta": {
    "point": -9.248855189958921e-06,
    "percentile95": [
      -4.517230161371374e-05,
      3.634191208596552e-05
    ]
  },
  "equal_document_brier_delta": {
    "point": -7.806035499674175e-06,
    "percentile95": [
      -5.0613226330092924e-05,
      3.7459558094131315e-05
    ]
  },
  "correct_accept_delta": {
    "point": 4.0,
    "percentile95": [
      -8.0,
      14.0
    ]
  },
  "risk_accept_delta": {
    "point": 2.0,
    "percentile95": [
      -2.0,
      6.0
    ]
  }
}
```

Brier yalnız 2/4 dış grupta iyileşti. Birleştirilmiş Brier farkının betimsel aralığı sıfırı içeriyor. Küçük toplam farkı güvenilir bir ilerleme olarak yorumlamak için yeterli dayanak yok.

## Tam DEV regresyonu

1985 cümle, 23478 kaynak sözcük. Aynı tekrar kullanılmış DEV; yeni bağımsız test değildir.

| Sistem | Doğru tam MORPH | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P21 kararlı | 19293 | 174 | 3 | 3898 |
| P28 roles | 19323 | 169 | 3 | 3873 |
| P30 belge kararlılığı | 19351 | 171 | 3 | 3843 |

Her sistemde ayrıca 110 bölünmüş kaynak sözcük var; 2 tanesinde MORPH alt aralığı bulunuyor. A3'ün doğru seçtiği toplam kaynak sözcük sayısı 21.071, A1'de doğru adayı bulunan 21.634 ve aday bulunduğu halde seçim uyuşmazlığı 563 olarak korundu.

P28 → P30 Brier: 0.028467517 → 0.028467255; log-loss: 0.103023825 → 0.103006038. Doğru kabulde 34 kazanım / 6 kayıp; riskte 3 ekleme / 1 kaldırma.

Tam model regresyon koşulları: `{"correct_accepts_not_lower": true, "source_risk_not_higher": false, "unit_risk_not_higher": false}`. P21 karşılaştırması ve sabit eşik kontrolleri `full/evaluation.json`; P28'e göre belge bootstrap sonuçları `parent-comparison.json` içinde.

## Alt gruplar ve yazılmış örnekler

| Nüfus | TRAIN'de yüzey | Sözcük | Önceki roles → P30 doğru kabul | Önceki roles → P30 risk |
|---|---|---:|---:|---:|
| İç içe CALIB | Görülen | 12614 | 11902 → 11900 | 76 → 76 |
| İç içe CALIB | Görülmemiş | 3570 | 1497 → 1503 | 55 → 57 |
| Tam DEV | Görülen | 18343 | 17183 → 17189 | 110 → 109 |
| Tam DEV | Görülmemiş | 5135 | 2140 → 2162 | 62 → 65 |

| Yazılmış tanı kümesi | Örnek | P28 → P30 doğru kabul | P28 → P30 uyuşmaz kabul |
|---|---:|---:|---:|
| authored216 | 216 | 136 → 132 | 16 → 17 |
| old13 | 13 | 9 → 9 | 2 → 2 |
| old32 | 32 | 16 → 16 | 4 → 4 |

Görülmemiş yüzeylerde risk hem dış belgelerde hem DEV'de arttı. `authored216` kümesinde P28'e göre doğru kabul -4, uyuşmaz kabul +1 değişti. Çift puanlarının daha temkinli olması, seçilen analizin doğruluğunu tek başına ayırmaya yetmedi.

Bu gruplar tanı içindir; yeni eşik veya özel kural öğrenmekte kullanılmadı. Uyuşmazlık yarı otomatik kanonik referansa göredir; bağımsız insan onaylı hata sayısı değildir. Belirsiz referanslı kabuller doğru kabul sayılmadı.

## Çalışan tokenizer doğrulaması ve karar

Yedi matematik/belge ayırma ve üç bileşen bağlama testi geçti. İlk, henüz dondurulmamış matematik testinde sıfır gözlemli satırda 2e-16 yuvarlama kalıntısı yakalandı; analitik nötrlük açıkça sıfırlanarak eğitimden önce düzeltildi. İlk hata günlüğü saklandı.

Tam DEV'de 73348 ve iç içe belgelerde 50811 adayın **bütün toplam/yerel/bağlam puanları**, analiz önerileri ve fiziksel yolları gerçek tokenizer çalıştırmalarıyla birebir doğrulandı. A2 özellik/rota paritesi her iki çalıştırmada; olasılık paritesi iç içe çalıştırmada denetlendi. Bütün 345.127 ID, 256 byte ve ham metin sınırları aynı. Tam modelde 76, dış grup başına 16 ek ham metin kayıpsız döndü. BPE'ye reddedilen aralıklarda MORPH ID sızıntısı sıfır. Eski roles kanıtını yeni kapıya bağlamak ve farklı A3 kimliği kullanmak reddediliyor.

Önceden belirlenen dört birincil koşul birlikte geçmedi; bu hipotez çözülmüş sayılmadı. Deneyin kapsamı bu tek hipotezle kapatıldı. P21 kararlı seçim, P28 tam deney modeli ve P29 doğrulama kayıtları korunuyor. P30 `a23.gate_p30.tokenizer()` ile ayrı deney olarak çalıştırılabilir; seçili kullanıcı giriş noktası değiştirilmedi.

CALIB ve DEV daha önce proje tasarımında kullanıldı. Dış grupların bu eğitimde dışarıda kalması tarihsel tasarım etkisini ortadan kaldırmaz; belge bootstrap aralıkları da bu etkiyi ölçmez. TEST açılmadı. Bu sonuçlar bütün Türkçe için %90+ doğruluk veya hatasız bölümleme kanıtı değildir.

Sonraki çalışma aynı DEV üzerinde yeni eşik/roles varyantları döndürmek olmamalı. Öncelik, tasarımda kullanılmamış ve belge/içerik örtüşmesi denetlenmiş bir değerlendirme kümesi ile A2'nin yanlış kabul sınırını ölçmektir. Bu çalışmanın veriye ve insan etiketine ilişkin kapsamı önceden kaydedilmeli; P21 A1 ve tüm A3 seçim/puanları kullanıcı kararı değişmedikçe donuk kalmalıdır.
