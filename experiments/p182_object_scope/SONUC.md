# P182 · İyelik ve belirtme

11 hedefte A3 doğru tam yolu 8 kez seçti. A2 bu hedeflerin 0 tanesinde beklenen fiziksel ek ID’sini kabul etti.

| Tüm DEV | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE |
|---|---:|---:|---:|---:|
| Kararlı P21 | 19293 | 174 | 3 | 3898 |
| P181D | 19519 | 155 | 3 | 3691 |
| P182 | 19325 | 149 | 3 | 3891 |

| Hedef | Grup | P181D yol / kabul edilen ID | P182 yol / kabul edilen ID | Beklenen ID |
|---|---|---|---|---:|
| kiliseleri (37) | hedef | POSS_3_SING / 224055 | CASE_ACC / BPE | 223449 |
| sonuçları (44) | hedef | POSS_3_SING / 224054 | CASE_ACC / BPE | 223448 |
| takımı (52) | hedef | POSS_3_SING / 224054 | CASE_ACC / BPE | 223448 |
| düğümü (58) | hedef | POSS_3_SING / 224060 | POSS_3_SING / BPE | 223454 |
| kuralları (71) | hedef | POSS_3_SING / 224054 | CASE_ACC / BPE | 223448 |
| istikrarı (73) | hedef | POSS_3_SING / 224054 | POSS_3_SING / 224054 | 223448 |
| istikrarı (74) | hedef | POSS_3_SING / 224054 | CASE_ACC / BPE | 223448 |
| çocukları (107) | ters_yon | CASE_ACC / 223448 | POSS_3_SING / BPE | 224054 |
| kararı (122) | hedef | POSS_3_SING / 224054 | POSS_3_SING / BPE | 223448 |
| ürünleri (124) | tamlama | POSS_3_SING / 224055 | POSS_3_SING / 224055 | 224055 |
| harcı (127) | hedef | POSS_3_SING / 224054 | CASE_ACC / BPE | 223448 |
| faizleri (152) | hedef | POSS_3_SING / 224055 | CASE_ACC / BPE | 223449 |
| balıkları (158) | hedef | POSS_3_SING / 224054 | CASE_ACC / BPE | 223448 |

Kapsama giren 1042 kaynak sözcüğünde 188 yol değişti. Referansla eşleşen A3 yolu P181D’de 948, P182’de 806.
Tüm DEV’de 11 yeni uyuşmaz kabul oluştu. 17 eski uyuşmaz kabul kalktı.

TRAIN’de 597 yalın nesne, 62 bütün tamlamanın nesne olduğu iyelik ve 1607 diğer tanıklı iyelik kullanıldı. A2 594 etiketli CALIB örneğinde eğitildi. Ayrı belgelerde seçilen eşik 0.8889203464760584.

Ürünleri için dilsel kontrol iyelik, özgün referans belirtme. Genel DEV sayımı özgün referansı kullanır. 13 hedefin yolu ve kabul edilen fiziksel ID’si canlı girişte doğrulandı. Sonuç tekrar kullanılmış DEV üzerinde bir regresyon ölçümüdür.
