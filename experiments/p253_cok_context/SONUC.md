# P253 · “çok” zarfı için bağlam kanıtı

Ortak zarf önerilerindeki 54 doğru konumdan **53** tanesi kabul edildi. 10 uyuşmazlıktan **9** tanesi açıldı. P251’e göre yeni belirsiz kabul sayısı 0, fiziksel çıktısı değişen bölünmüş sözcük sayısı 0.
64 kaynak konumu içinde aynı metindeki tekrarlı konum da sayılır. DEV metinlerinde 63 farklı konum incelendi.

## TRAIN ve CALIB

Model 212 TRAIN belgesinden 1385 konumla eğitildi. Zarf sayısı 1053, diğer yol sayısı 332. Her belgenin toplam ağırlığı eşit.
CALIB’de 19 belgede 72 ortak zarf önerisi var. 18 belgeden 57 öneri eşikleri geçti.

| Kaynak türü | TRAIN | CALIB |
|---|---:|---:|
| ADJ | 57 | 4 |
| ADV | 1053 | 65 |
| DET | 266 | 3 |
| PROPN | 9 | 0 |

İsim adayı sağdaki sözcüğün olası isim ve özel isim yollarını kapsar. Her sütundaki ilk sayı öneri, ikinci sayı belge sayısıdır.

| Bağlam | TRAIN zarf | CALIB öğrenme | CALIB eşik | Karar |
|---|---:|---:|---:|---|
| Diğer sol · isim adayı var | 550 / 141 | 11 / 6 | 13 / 5 | Açık · 0.373700 |
| Diğer sol · isim adayı yok | 457 / 143 | 20 / 9 | 13 / 5 | Açık · 0.619123 |
| en çok · isim adayı var | 39 / 28 | 0 / 0 | 12 / 2 | CALIB desteği yetersiz |
| en çok · isim adayı yok | 7 / 4 | 1 / 1 | 1 / 1 | CALIB desteği yetersiz |

### Tek belge çıkarıldığında eşik veya açılma durumu değişen gruplar

- Diğer sol · isim adayı var · 3.145
- Diğer sol · isim adayı yok · 3.112

Belge çıkarma hesabı yalnız duyarlılık ölçümüdür. Tüm CALIB belgeleri asıl karara dahildir. Yetersiz destek durumunda P251’in BPE kararı korunur. Sağ komşusu eksik veya analizi tamamlanmamış konumlar açılmaz.

## Tekrar incelenen DEV

| Kaynak türü | Ortak zarf önerisi | Zarf kabulü | BPE |
|---|---:|---:|---:|
| ADJ | 3 | 3 | 0 |
| ADV | 54 | 53 | 1 |
| DET | 7 | 6 | 1 |
| Bağlam | Doğru aday | Uyuşmayan aday | Açılan doğru | Açılan uyuşmazlık |
|---|---:|---:|---:|---:|
| Diğer sol · isim adayı var | 26 | 7 | 26 | 7 |
| Diğer sol · isim adayı yok | 27 | 3 | 27 | 2 |
| en çok · isim adayı var | 1 | 0 | 0 | 0 |

| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P249 | 19280 | 182 | 3 | 3903 | 110 | 3 |
| P251 | 19522 | 155 | 3 | 3688 | 110 | 3 |
| P252 | 19522 | 159 | 3 | 3684 | 110 | 3 |
| P253 | 19575 | 164 | 3 | 3626 | 110 | 3 |

Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.

| P185 → P249 | Kapıya ulaşan | P253 doğru | Uyuşmayan | Belirsiz | BPE |
|---|---:|---:|---:|---:|---:|
| 194 yeni doğru | 54 | 53 | 0 | 0 | 141 |
| 53 yeni uyuşmazlık | 10 | 0 | 9 | 0 | 44 |
| 436 kayıp doğru | 0 | 436 | 0 | 0 | 0 |
| 26 geri çekilen uyuşmazlık | 0 | 0 | 26 | 0 | 0 |

Yeni uyuşmazlıklarda doğru yol 9 kez A1’de var, 0 kez eksik. 0 konumda arama tamamlanmadı. Eksik yol seçici hatası sayılmaz.
Toplam 69 metin yeniden işlendi. Değişemeyeceği doğrulanan 2410 metin P251’den alındı.

## 539 tarihsel kontrol

| Panel | P251 | P253 | Kayıp | Geri dönen |
|---|---:|---:|---:|---:|
| P185 | 4/4 | 4/4 | 0 | 0 |
| P185/gain | 3/3 | 3/3 | 0 | 0 |
| P185/veto | 1/1 | 1/1 | 0 | 0 |
| P241 | 44/44 | 44/44 | 0 | 0 |
| P241/fit_documents | 4/4 | 4/4 | 0 | 0 |
| P241/train | 40/40 | 40/40 | 0 | 0 |
| P243 | 17/18 | 17/18 | 0 | 0 |
| P243/income | 6/6 | 6/6 | 0 | 0 |
| P243/manner | 6/6 | 6/6 | 0 | 0 |
| P243/target | 4/4 | 4/4 | 0 | 0 |
| P243/unlinked | 1/2 | 1/2 | 0 | 0 |
| P244 | 4/16 | 4/16 | 0 | 0 |
| P244/broader_pos_match | 0/1 | 0/1 | 0 | 0 |
| P244/chandrika | 0/1 | 0/1 | 0 | 0 |
| P244/confirmed | 2/6 | 2/6 | 0 | 0 |
| P244/multiple_commas_and_reference_differs | 0/1 | 0/1 | 0 | 0 |
| P244/no_proposal | 0/2 | 0/2 | 0 | 0 |
| P244/reference_path_differs | 1/3 | 1/3 | 0 | 0 |
| P244/second_gate_rejection | 1/1 | 1/1 | 0 | 0 |
| P244/source_alignment_problem | 0/1 | 0/1 | 0 | 0 |
| P246 | 362/378 | 362/378 | 0 | 0 |
| P246/other_doc | 296/296 | 296/296 | 0 | 0 |
| P246/panel_doc | 24/40 | 24/40 | 0 | 0 |
| P246/training_doc | 42/42 | 42/42 | 0 | 0 |
| P249 | 53/59 | 53/59 | 0 | 0 |
| P249/control | 37/43 | 37/43 | 0 | 0 |
| P249/target | 16/16 | 16/16 | 0 | 0 |
| draft | 20/20 | 20/20 | 0 | 0 |
| draft/negative | 12/12 | 12/12 | 0 | 0 |
| draft/positive | 8/8 | 8/8 | 0 | 0 |

P244’te hedef rota ve ID eşleşmesi 16/16, bütün cümle ID eşleşmesi 4/16.
P246’da önceki düzeltmeler hesaba katıldığında beklenmeyen değişiklik sayısı 0. P249’da 16 hedefin 16 tanesinde isim ID’si çıktı. Bunların 2 tanesi kaynak türüyle çelişiyor.
Kontrol metinlerinde P251’e göre 4 ek fiziksel kabul var. Tüm denemeler decisions.json içinde, kaynak örnekleri review.json içinde kayıtlı.

P21, A1, A3 ve üretim seçimi korunmuştur. CALIB daha önce kullanılmıştır. DEV geliştirme ve regresyon verisidir. Taslaklar bağımsız insan incelemesi sayılmaz. Kapalı TEST açılmadı.
