# P254 · “çok” zarfı için belge bazında çapraz doğrulama

P251’e göre **41 ek doğru kabul** ve **3 ek uyuşmazlık** var. P253’ün 9 yeni uyuşmazlığından **6** tanesi önlendi. 53 doğru kazanımdan **12** tanesi BPE’ye döndü.

## TRAIN belgeleri

212 belgedeki 1385 konum beş gruba ayrıldı. Aynı belge veya bağlam imzası iki gruba dağılmadı. Her konumun puanını diğer dört gruptan öğrenen model üretti.

| Dışarıda tutulan grup | Belge | Zarf | Zarf dışı |
|---|---:|---:|---:|
| 1 | 34 | 201 | 76 |
| 2 | 43 | 213 | 64 |
| 3 | 45 | 209 | 68 |
| 4 | 45 | 220 | 57 |
| 5 | 45 | 210 | 67 |

Tabloda doğru zarf ve zarf dışı konumlardaki ortanca puanlar gösterilir. Sağda isim adayı bulunması, sağ komşunun olası çözümlemeleri arasında isim veya özel isim bulunmasıdır.

| Bağlam | Zarf sayısı | Ortanca | Zarf dışı sayı | Ortanca | P253 eşiği | P254 eşiği |
|---|---:|---:|---:|---:|---:|---:|
| Diğer sol · isim adayı var | 550 | 0,791053 | 272 | 0,410108 | 0,373700 | 0,668114 |
| Diğer sol · isim adayı yok | 457 | 0,855904 | 52 | 0,737229 | 0,619123 | 0,848862 |
| en çok · isim adayı var | 39 | 0,585017 | 7 | 0,505210 | kapalı | kapalı |
| en çok · isim adayı yok | 7 | 0,633120 | 1 | 0,440047 | kapalı | kapalı |

en çok · isim adayı var grubunun kapalı kalma gerekçesi — P253’te kapalıydı.

en çok · isim adayı yok grubunun kapalı kalma gerekçesi — P253’te kapalıydı.

### TRAIN’de dışarıda tutulan kayıtlara uygulanan eşikler

| Bağlam | P253 zarf | P254 zarf | P253 zarf dışı | P254 zarf dışı |
|---|---:|---:|---:|---:|
| Diğer sol · isim adayı var | 486 | 389 | 151 | 37 |
| Diğer sol · isim adayı yok | 435 | 239 | 34 | 9 |
| en çok · isim adayı var | 0 | 0 | 0 | 0 |
| en çok · isim adayı yok | 0 | 0 | 0 | 0 |

Her sınıfta belge başına geçiş oranlarının ortalaması alındı. Zarf geçiş oranı ile zarf dışı geçiş oranı arasındaki farkı en yüksek yapan destekli eşik seçildi. Eşitlikte yüksek eşik tercih edildi. TRAIN puanları eşik seçimine katıldığı için bu tablo geliştirme amaçlıdır.

## CALIB · 72 ortak zarf önerisi

P253’te 18 belgeden 57 öneri, P254’te 16 belgeden 34 öneri kabul edildi. İki CALIB bölümünün her birinde en az iki belge ve iki ayrı bağlam desteği korunur. P253’te kapalı olan gruplar kapalı kaldı.

## CALIB · 82 ayrı karşılaştırma konumu

Bu konumlar ortak zarf önerilerinin dışında. Tabloda yalnızca sabit eşikleri geçen puanlar gösterilir. Bu sayılar gerçek kabul veya kapsam hesabına eklenmez.

| Kaynak türü | Toplam | Puanlanabilir | P253 eşiğini geçen | P254 eşiğini geçen |
|---|---:|---:|---:|---:|
| ADJ | 9 | 8 | 7 | 1 |
| ADV | 39 | 38 | 30 | 17 |
| DET | 32 | 32 | 12 | 4 |
| PROPN | 2 | 2 | 2 | 0 |

## Tekrar incelenen DEV

64 kaynak konumu 63 farklı metin ve konum çiftine karşılık geliyor. Tekilleştirmeden sonra 44 ek kabul var.

| Kaynak türü | Öneri | P253 zarf kabulü | P254 zarf kabulü | BPE’ye dönen |
|---|---:|---:|---:|---:|
| ADJ | 3 | 3 | 1 | 2 |
| ADV | 54 | 53 | 41 | 12 |
| DET | 7 | 6 | 2 | 4 |

| Bağlam | Korunan doğru | BPE’ye dönen doğru | Kalan uyuşmazlık | Önlenen uyuşmazlık |
|---|---:|---:|---:|---:|
| Diğer sol · isim adayı var | 23 | 3 | 3 | 4 |
| Diğer sol · isim adayı yok | 18 | 9 | 0 | 2 |
| en çok · isim adayı var | 0 | 0 | 0 | 0 |

| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P249 | 19280 | 182 | 3 | 3903 | 110 | 3 |
| P251 | 19522 | 155 | 3 | 3688 | 110 | 3 |
| P253 | 19575 | 164 | 3 | 3626 | 110 | 3 |
| P254 | 19563 | 158 | 3 | 3644 | 110 | 3 |

Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.

| P185 → P249 | Kapıya ulaşan | P254 doğru | Uyuşmayan | Belirsiz | BPE |
|---|---:|---:|---:|---:|---:|
| 194 yeni doğru | 54 | 41 | 0 | 0 | 153 |
| 53 yeni uyuşmazlık | 10 | 0 | 3 | 0 | 50 |
| 436 kayıp doğru | 0 | 436 | 0 | 0 | 0 |
| 26 geri çekilen uyuşmazlık | 0 | 0 | 26 | 0 | 0 |

Yeni uyuşmazlıklarda doğru yol 3 kez A1’de var, 0 kez eksik. 0 konumda arama tamamlanmadı. Eksik yol seçici hatası sayılmaz.
Toplam 69 metin yeniden işlendi. Değişemeyeceği doğrulanan 2410 metin P251’den alındı.

## 539 tarihsel kontrol

| Panel | P251 | P254 | Kayıp | Geri dönen |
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
P253’e göre 0 hedef çıktısı değişti, 0 kontrol eşleşmesi kayboldu.
Kontrol metinlerinde P251’e göre 0 ek fiziksel kabul var. Tüm denemeler decisions.json içinde, kaynak örnekleri review.json içinde kayıtlı.

P21, A1, A3 ve üretim seçimi korunmuştur. CALIB daha önce kullanılmıştır. DEV geliştirme ve regresyon verisidir. Taslaklar bağımsız insan incelemesi sayılmaz. Kapalı TEST açılmadı.
