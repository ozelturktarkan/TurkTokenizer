# P252 · Aynı yolu seçen iki model için A2 deneyi

P249’un eklediği 194 doğru kabulden **0** tanesi geri geldi. 53 yeni uyuşmazlıktan **4** tanesi yeniden açıldı.
P251’e göre doğru kabul farkı **+0**, uyuşmayan kabul farkı **+4**. Yeni belirsiz kabul sayısı 0. Fiziksel çıktısı değişen bölünmüş sözcük sayısı 0.

## Öğrenme ve eşik

P21 iç TRAIN kaydında 51 belgeden 30709 öneri kullanıldı. Örtüşme nedeniyle 0 uygun kayıt çıkarıldı. Ortak yola özgü ikinci model yalnız CALIB öğrenme bölümündeki doğrulanabilir örneklerle eğitildi.

| CALIB | Aday | Doğru | Uyuşmayan | Belirsiz | Açılan | Açılan belge |
|---|---:|---:|---:|---:|---:|---:|
| Öğrenme · 24 belge | 167 | 143 | 24 | 0 | 5 | 4 |
| Eşik · 17 belge | 123 | 106 | 17 | 0 | 1 | 1 |

Eşik, ilk uyuşmazlık veya belirsizlik öncesindeki son tam puan grubundan alındı.
Kaydedilen eşik 0.9605652477075246. CALIB’de hatasız kalan grubun DEV’de aynı başarıyı göstermesi garanti edilemez.

## Tekrar incelenen DEV

| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P249 | 19280 | 182 | 3 | 3903 | 110 | 3 |
| P251 | 19522 | 155 | 3 | 3688 | 110 | 3 |
| P252 | 19522 | 159 | 3 | 3684 | 110 | 3 |

Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.

| P185 → P249 | Kapıya ulaşan | P252 doğru | Uyuşmayan | Belirsiz | BPE |
|---|---:|---:|---:|---:|---:|
| 194 yeni doğru | 193 | 0 | 0 | 0 | 194 |
| 53 yeni uyuşmazlık | 53 | 0 | 4 | 0 | 49 |
| 436 kayıp doğru | 0 | 436 | 0 | 0 | 0 |
| 26 geri çekilen uyuşmazlık | 0 | 0 | 26 | 0 | 0 |

Yeni uyuşmazlıklarda doğru yol 4 kez A1’de var, 0 kez eksik. 0 konumda arama tamamlanmadı. Eksik yol seçici hatası sayılmaz.
Toplam 1010 metin yeniden işlendi. Değişemeyeceği doğrulanan 1469 metin P251’den alındı.

## 539 tarihsel kontrol

| Panel | P251 | P252 | Kayıp | Geri dönen |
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
Kontrol metinlerinde P251’e göre 0 ek fiziksel kabul var. Tüm denemeler decisions.json içinde, kaynak örnekleri review.json içinde kayıtlı.

P21, A1, A3 ve üretim seçimi korunmuştur. CALIB daha önce kullanılmıştır. DEV geliştirme ve regresyon verisidir. Taslaklar bağımsız insan incelemesi sayılmaz. Kapalı TEST açılmadı.
