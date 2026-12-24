# P255 · Sağ komşunun seçilen türü ve “çok” zarfı

P251’e göre **41 ek doğru kabul** ve **3 ek uyuşmazlık** var. P254’teki 3 uyuşmazlığın **0** tanesi önlendi. 41 doğru kazanımın **0** tanesi BPE’ye döndü.

Etkin bir geri çekme kuralı oluşmadı. P254 kararları korunuyor.

## TRAIN ve ortak CALIB desteği

P254’ün belge dışında üretilen puanlarından eşiği geçen 674 TRAIN konumu incelendi. Bunların 628 tanesi zarf, 46 tanesi zarf dışı. İki kolun hedef sözcükteki ortak öneri koşulunu 470 konum karşılıyor. TRAIN sayıları güven sinyali için kullanılır. A3 modelleri bu belgeleri daha önce görmüş olabilir.

Sağ komşu için iki A3’ün seçtiği son tür karşılaştırılır. Komşunun kabul edilmesi gerekmez. Türler farklıysa veya kanıt eksikse P254 kararı korunur.

| Bağlam ve sağ tür | TRAIN zarf | TRAIN zarf dışı | Zarf dışı belge | Belge ağırlıklı fark | Korunan ortak CALIB | Karar |
|---|---:|---:|---:|---:|---:|---|
| Diğer sol · isim adayı var · ADJ | 270 | 5 | 4 | -59,09 | 9 | Fark tutarlı değil |
| Diğer sol · isim adayı var · ADP | 5 | 0 | 0 | -1,25 | 1 | TRAIN desteği yetersiz |
| Diğer sol · isim adayı var · ADV | 56 | 1 | 1 | -9,00 | 4 | TRAIN desteği yetersiz |
| Diğer sol · isim adayı var · CONJ | 0 | 1 | 1 | +3,12 | 0 | TRAIN desteği yetersiz |
| Diğer sol · isim adayı var · NOUN | 31 | 27 | 25 | +67,76 | 2 | Doğru CALIB kabulü korunuyor |
| Diğer sol · isim adayı var · VERB | 26 | 3 | 3 | -0,77 | 3 | Fark tutarlı değil |
| Diğer sol · isim adayı yok · ADJ | 189 | 7 | 7 | -3,72 | 15 | Fark tutarlı değil |
| Diğer sol · isim adayı yok · ADV | 20 | 1 | 1 | +4,26 | 0 | TRAIN desteği yetersiz |
| Diğer sol · isim adayı yok · DET | 3 | 0 | 0 | -1,20 | 0 | TRAIN desteği yetersiz |
| Diğer sol · isim adayı yok · VERB | 27 | 1 | 1 | +0,66 | 0 | TRAIN desteği yetersiz |

Fark, sağdaki türün zarf dışı örneklerdeki belge ortalamasından zarf örneklerindeki ortalaması çıkarılarak yüzde puan cinsinden hesaplanır. Her seferinde bir TRAIN grubu çıkarılınca da pozitif kalmalıdır.

Ortak 72 CALIB konumunda P254’ün açtığı 34 öneri 16 belgeye yayılıyor. Bu grupta geri çekilen doğru sayısı 0. Bu koruma geri çekme kararının seçiminde kullanıldı.

## Ayrı 82 CALIB konumu

Karar sabitlendikten sonra P254 puan eşiğini geçen 22 konum incelendi. Bunlar yalnız puan karşılaştırmasıdır. Gerçek kabul ve DEV toplamlarına eklenmez.

| Referans | P254 eşiğini geçen | P255 sonrası kalan |
|---|---:|---:|
| ADV | 17 | 17 |
| DET | 4 | 4 |
| ADJ | 1 | 1 |
| PROPN | 0 | 0 |

## Tekrar incelenen DEV

64 kaynak konumu 63 farklı metin ve konum çiftine karşılık geliyor. Tekilleştirmeden sonra 44 ek kabul var.

| Kaynak türü | Öneri | P254 zarf kabulü | P255 zarf kabulü | BPE’ye dönen |
|---|---:|---:|---:|---:|
| ADJ | 3 | 1 | 1 | 0 |
| ADV | 54 | 41 | 41 | 0 |
| DET | 7 | 2 | 2 | 0 |

| Bağlam | Korunan doğru | BPE’ye dönen doğru | Kalan uyuşmazlık | Önlenen uyuşmazlık |
|---|---:|---:|---:|---:|
| Diğer sol · isim adayı var | 23 | 0 | 3 | 0 |
| Diğer sol · isim adayı yok | 18 | 0 | 0 | 0 |
| en çok · isim adayı var | 0 | 0 | 0 | 0 |

| P254 ek kabulünde sağdaki tür | Korunan doğru | Geri çekilen doğru | Kalan uyuşmazlık | Önlenen uyuşmazlık |
|---|---:|---:|---:|---:|
| ADJ | 26 | 0 | 0 | 0 |
| ADV | 12 | 0 | 0 | 0 |
| NOUN | 0 | 0 | 3 | 0 |
| VERB | 3 | 0 | 0 | 0 |

| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P249 | 19280 | 182 | 3 | 3903 | 110 | 3 |
| P251 | 19522 | 155 | 3 | 3688 | 110 | 3 |
| P253 | 19575 | 164 | 3 | 3626 | 110 | 3 |
| P254 | 19563 | 158 | 3 | 3644 | 110 | 3 |
| P255 | 19563 | 158 | 3 | 3644 | 110 | 3 |

Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.

| P185 → P249 | Kapıya ulaşan | P255 doğru | Uyuşmayan | Belirsiz | BPE |
|---|---:|---:|---:|---:|---:|
| 194 yeni doğru | 54 | 41 | 0 | 0 | 153 |
| 53 yeni uyuşmazlık | 10 | 0 | 3 | 0 | 50 |
| 436 kayıp doğru | 0 | 436 | 0 | 0 | 0 |
| 26 geri çekilen uyuşmazlık | 0 | 0 | 26 | 0 | 0 |

Yeni uyuşmazlıklarda doğru yol 3 kez A1’de var, 0 kez eksik. 0 konumda arama tamamlanmadı. Eksik yol seçici hatası sayılmaz.
Toplam 44 metin yeniden işlendi. Değişemeyeceği doğrulanan 2435 metin P254 arşivinden alındı.

## 539 tarihsel kontrol

| Panel | P251 | P255 | Kayıp | Geri dönen |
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
P254’e göre 0 hedef çıktısı değişti, 0 kontrol eşleşmesi kayboldu.
Kontrol metinlerinde P251’e göre 0 ek fiziksel kabul var. Tüm denemeler decisions.json içinde, kaynak örnekleri review.json içinde kayıtlı.

P21, A1, A3 ve üretim seçimi korunmuştur. CALIB daha önce kullanılmıştır. DEV geliştirme ve regresyon verisidir. Taslaklar bağımsız insan incelemesi sayılmaz. Kapalı TEST açılmadı.
