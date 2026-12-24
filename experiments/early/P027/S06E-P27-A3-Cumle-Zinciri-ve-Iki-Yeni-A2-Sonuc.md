# P27 — Cümlede aday olasılıklarını birlikte değerlendirme

İki yeni A3 hipotezi ve her birinin kendisine özgü yeni A2 kapısı tamamlandı. **Kararlı P21 seçimi korunuyor.** İki deney de sonuçları görülmeden aynı protokolde sabitlendi; DEV sonuçlarına göre ağırlık, etiket veya kural değiştirilmedi.

- **pos:** doğru seçim farkı +3 (6 kazanım, 3 kayıp); doğru kabul farkı +24; uyuşmaz + belirsiz kabul farkı +3. Önceden tanımlı kalite koşullarının tamamı geçmedi.
- **roles:** doğru seçim farkı -7 (12 kazanım, 19 kayıp); doğru kabul farkı +68; uyuşmaz + belirsiz kabul farkı +0. Önceden tanımlı kalite koşullarının tamamı geçmedi.

## Neyin farklı olduğu

P26 komşuların harf dizilerinden ek özellikler öğrenmişti. P27'de P21'in öğrenilmiş yerel ve bağlamsal puanları aynen korunuyor; komşuların mevcut morfolojik adayları arasında bir ilişki tablosu öğreniliyor. Adayların tek en iyi seçimi yerine bütün adaylara dağılan olasılık cümle zincirinde ileri–geri hesaplanıyor. Bu bir sinir ağı veya bağımlılık ayrıştırıcısı değildir; yeni kök, ek, aday ya da ID üretmez. Ortak cümle çözümünün Viterbi yolu da çıkarılmaz: her konumdaki adayın marjinal puanı kullanılır.

İki kol arasındaki tek temsili fark: `pos` yalnız son sözcük türünü; `roles` son türle birlikte mevcut aday anahtarındaki sıralı CASE/POSS/AGR/TAM/COP/PART/CONV olaylarını kullanır. Kök yazılışı ilişki tablosuna girmez. Komşu rol tablosu, POS tablosuna eklenmez; iki ayrı hipotezdir. P22'nin ALL/SOME komşu özellikleri, P23 etiketleri, P25 kalibrasyonu ve P26 harf özellikleri birleştirilmedi.

Bağlamın Türkçe morfolojik belirsizlikte işe yarayabileceği araştırma motivasyonu [Shen ve diğerleri, 2016](https://aclanthology.org/C16-1018/) ile uyumlu. Buradaki sayım tablosu ve zincir deneyi bizim sınadığımız tarif; o makalenin LSTM mimarisinin yeniden üretimi veya başarımının aktarımı değildir.

## Sabit öğrenme tarifi

Değişmemiş doğal TRAIN referanslarında, P21'in fiziksel olarak üretebildiği ve güvenlik koşullarını geçen komşu hedeflerin ilişkileri sayıldı. 27512 cümle, 271 belge, 287421 güvenli hedef ve 226208 komşu hedef çifti kullanıldı. 77422 tek adaylı hedef de ilişki öğrenimine katıldı. Bu, çok adaylı örnekler üzerinde sıralama kaybı eğitmekten farklı bir örneklem; P21'in 210.096 örneğine yeni pozitif etiket eklemek anlamına gelmez.

P21 sıralama eğitimindeki **210096 örneğin tamamının** hedefi, mevcut aday anahtar kümesi, belgesi ve bağlam imzası tekrar doğrulandı; bu örneklerde 944360 aday satırı aynı. Tek adaylı ek ilişki örnekleri de aynı P21 kaynak/projeksiyon politikasından geldi. Etiketi belirsiz, doğru adayı eksik ve güvenli olmayan birimler ilişki zincirini keser; üzerlerinden atlayarak çift kurulmaz. TRAIN sayımları: `{"P21_candidate_rows": 944360, "morph_units": 302451, "P21_examples_verified": 210096, "safe_gold_units": 287421, "safe_singleton_units": 77422, "train_sentences": 27512, "gold_missing_in_A1": 12901, "unresolved": 2032, "gold_unsafe": 97}`.

Sağ durum önseli 0,5 sözde sayımla; koşullu ilişki 100 önsel örneklik yumuşatmayla hesaplandı. Koşullu/önsel oranının logaritması [-2,2] aralığına kırpıldı; her bağlantıya sabit 0,25 ağırlık verildi. Olasılık aktarımı log uzayında ileri–geri hesaplanır. Yerel puan çıkarıldıktan sonra mesajın maksimumu sıfıra alınır; aynı mesaj P21 toplam ve bağlam puanına eklenir, yerel puan değişmez. Bir sözcükte adaylar arasındaki ek puan farkı en çok 2'dir. Bu sınır bir doğruluk garantisi değildir.

Ham metin planı doğrudan kullanıldı; sözcükleri yeniden boşlukla birleştirerek sınır tahmini yapılmadı. Noktalama, korunan aralıklar, engelli sınırlar ve eksik aramalar etkileşimi keser. Kodlanamayan veya özel ad vetosu alan adayların ilişki değeri nötrdür. Bu adaylar A1 kümesinden çıkarılmaz; son güvenlik korumaları yine morfolojik kabulü engeller. Ana P21 bağlam özellikleri zaten kendi sınır sözleşmesiyle aynen korunur; yeni zincirin kesilmesi bütün eski özelliklerin sıfırlanması demek değildir.

İki A3'ün CALIB tahminleri ayrı üretildi; her biri için A2, aynı 24 fit ve 17 eşik belgesinde .001 temel lojistik ve ardından .01 bağlam kanıtı uyarlamasıyla eğitildi. P21'in ≥300 kabul, ≥5 belge, tek taraflı Wilson alt skor ≥.99 ve eşit puan grubunu bölmeme eşik tarifi korundu. Bu koşul nüfus doğruluğu garantisi değildir. A2, kendi A3 ve donmuş A1 kimliğine bağlıdır.

- pos: 11 durum, 120 gözlenmiş ilişki türü; A2 eşiği `0.8809652125004169`. Seçim farkının belge bootstrap %95 aralığı [-3.0, 10.0]; doğru kabul farkının aralığı [10.0, 39.0].
- roles: 607 durum, 11759 gözlenmiş ilişki türü; A2 eşiği `0.8773678056197887`. Seçim farkının belge bootstrap %95 aralığı [-17.0, 3.0]; doğru kabul farkının aralığı [43.0, 98.0].

## Doğal geliştirme verisindeki sonuç

Aynı 36 belgedeki 1.985 cümle ve 23.478 kaynak sözcük. Bu veri çok kez görülmüş DEV'dir; yeni bağımsız test sonucu değildir. Kapalı TEST değerlendirmeye veya ayara sokulmadı. Referans yarı otomatik morfolojik yoldur; bu uyuşmazlık sayıları insan tarafından doğrulanmış dilbilimsel hata sayısı değildir.

| Model | Doğru seçim | Doğru tam MORPH kabul | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|---:|
| P21 kararlı | 21071 | 19293 | 174 | 3 | 3898 |
| P27 pos | 21074 | 19317 | 177 | 3 | 3871 |
| P27 roles | 21064 | 19361 | 174 | 3 | 3830 |

Üç modelde de 110 bölünmüş kaynak sözcük ayrıca raporlanır. Bunların MORPH alt aralıkları tam sözcük başarısı sayılmaz; gerçek alt aralık sayımları `runtime-verification.json` dosyalarında bulunur. A1'de erişilebilir doğru kaynak hedefi üçünde de 21.634'tür. Kapıdan önce doğru seçim ile güvenli kabul kapsamı ayrı ölçülür; %90 hedefine yaklaşmak uğruna kabul kotası veya BPE üst sınırı uygulanmaz.

- pos: 2 eski riskli kabul kalktı, 5 yeni riskli kabul oluştu. Kabul/ret değişiminin 2 tanesinde yol değişti, 59 tanesinde aynı kaldı.
- roles: 8 eski riskli kabul kalktı, 8 yeni riskli kabul oluştu. Kabul/ret değişiminin 5 tanesinde yol değişti, 123 tanesinde aynı kaldı.

İki kapı da yeniden eğitildiğinden doğru kabul farkı yalnız A3 değişiminin etkisi değildir. Aynı yolda kapı değişimleri ayrıca kaydedildi. Bütün belge bootstrap aralıkları 2.000 tekrar, tohum 2701 ile betimsel olarak hesaplandı; iki hipotez arasında seçim için bağımsız kanıt olarak kullanılmadı.

| Kol / TRAIN yüzey görülmesi | Sözcük | Doğru seçim P21 → P27 | Doğru kabul P21 → P27 |
|---|---:|---:|---:|
| pos / seen | 18343 | 17418 → 17421 | 17167 → 17184 |
| pos / unseen | 5135 | 3653 → 3653 | 2126 → 2133 |
| roles / seen | 18343 | 17418 → 17419 | 17167 → 17195 |
| roles / unseen | 5135 | 3653 → 3645 | 2126 → 2166 |

Sonuç sonrası yalnız tanı amaçlı seçim değişimi sınıfları: `{"pos": {"gains": {"root_or_root_POS": 4, "events_or_scope": 2}, "losses": {"events_or_scope": 1, "root_or_root_POS": 2}}, "roles": {"gains": {"events_or_scope": 7, "root_or_root_POS": 5}, "losses": {"events_or_scope": 10, "root_or_root_POS": 9}}}`. Bunlara göre yeni istisna veya parametre taraması yapılmadı.

Temsilin sınırı ayrıca ölçüldü: P21'in doğru aday mevcutken yaptığı seçim hatalarında hedef ile yanlış seçimin durum anahtarları karşılaştırıldı: `{"pos": {"reachable_selection_errors": 563, "different_state": 265, "same_state": 298}, "roles": {"reachable_selection_errors": 563, "different_state": 452, "same_state": 111}}`. Aynı duruma kodlanan iki güvenli aday zincirden aynı düzeltmeyi alır; aralarındaki P21 puan farkı değişmez. Dolayısıyla bu ilişki tablosu bütün kök ve analiz belirsizliklerini ayırabilecek bir temsil değildir. Bu sayım yalnız durum anahtarlarının eşitliğidir; aday güvenlik nötrleştirmesi ayrı mekanizmadır.

## Çalışan sistem doğrulamaları

Sekiz matematiksel/sözleşme testi geçti: tüm birleşimlerle hesaplanan marjinallerle eşitlik, sıfır etkiyle özdeşlik, engelin iki tarafının ayrılması, uzak aday belirsizliğinin aktarılması, iki durum temsilinin ayrılması, görülmemiş durum davranışı, puan etkisi sınırı ve geçersiz sayı reddi.

Her kolun gerçek tokenizer'ı 1.985 cümle ve 23.119 morfolojik birimde çalıştırıldı. Kayıtlı öneri ve kabul kararlarıyla birebir eşleşti; seçilen bütün fiziksel yollar mevcut P21 adaylarında bulundu. Bütün 345.127 ID, 256 byte değeri, 76 ek ham metin ve özgün metne kayıpsız dönüş denetlendi. Retten MORPH ID sızıntısı sıfır. Yanlış A3/A2 çifti, yeni A3'e P21 kapısı ve hazırlanmış ham bağlamı olmayan çağrı reddedildi. P21/P24/P25/P26 makbuzları ve kararlı sürüm kilidi doğrulandı.

Ek ham bağlam denetiminde `ev,oda` ile `ev, oda` aynı sözcük dizisine ayrıldığı halde farklı sınır güvenliğinin korunduğu doğrulandı. Aynı cümlede bu iki grup birbirine karışmadı; hazırlanmamış eşit içerikli grup ve dışarıdan eklenmiş aday anahtarı reddedildi.

| Kol / yazılmış küme | Doğru seçim P21 → P27 | Doğru kabul | Uyuşmaz kabul |
|---|---:|---:|---:|
| pos / authored216 | 179 → 180 | 141 → 141 | 17 → 16 |
| pos / old13 | 11 → 11 | 9 → 9 | 2 → 2 |
| pos / old32 | 27 → 27 | 15 → 15 | 4 → 4 |
| roles / authored216 | 179 → 182 | 141 → 139 | 17 → 16 |
| roles / old13 | 11 → 12 | 9 → 9 | 2 → 1 |
| roles / old32 | 27 → 27 | 15 → 16 | 4 → 4 |

- pos: 20 cümle, sıcak önbellek ve tek geçişte P21 0.305 sn, P27 0.383 sn.
- roles: 20 cümle, sıcak önbellek ve tek geçişte P21 0.295 sn, P27 0.378 sn.

Bu küçük sıralı ölçüm genel hız testi değildir. Kalite koşulları: `{"pos": {"more_selected_correct_source": true, "more_correct_source_accepts": true, "no_more_source_risk": false, "no_more_unit_risk": false, "no_more_authored216_mismatches": true, "no_more_old13_mismatches": true, "no_more_old32_mismatches": true}, "roles": {"more_selected_correct_source": false, "more_correct_source_accepts": true, "no_more_source_risk": true, "no_more_unit_risk": true, "no_more_authored216_mismatches": true, "no_more_old13_mismatches": true, "no_more_old32_mismatches": true}}`.

## Karar ve devam

İki deney de tamamlanmış, ayrı sürümler olarak saklandı. Kullanım `from a23.model_p27 import tokenizer; model = tokenizer('pos')` veya `tokenizer('roles')`; güncel kararlı giriş `from turktokenizer import load_selected`.

Bu tur, iki komşu ilişki hipotezini ölçer; sonucu bütün cümle modelleri hakkında bir hüküm sayamayız. Aynı DEV üzerinde durum listesini veya 0,25 ağırlığını değiştirerek yeni tur açılmamalı. Sonraki farklı hipotez, sözcük sırasındaki yakınlıktan bağımsız uzun mesafeli bağlamı öğrenen bir seçici olabilir. Bunun için önce TRAIN içinde belge ayrılmış öğrenme/erken durdurma düzeni ve ortak değerlendirme planı belirlenmeli; yalnız ilişki sıklıklarını saymak yerine aday ayrımını doğrudan öğrenen hedef açıkça tanımlanmalı. Yeni bağımsız ilerleme iddiası için tasarımda kullanılmamış, belge ve içerik örtüşmesi denetlenmiş değerlendirme gerekir. A1 sabit kalır; yeni A3 yine kendi A2'siyle birlikte ölçülür.

**Daha dar bir sonraki kontrol hipotezi:** P21'in seçtiği yolu ve bütün A3 puanlarını sabit tutup, işlev ilişkisinin tutarlılık bilgisini yalnız A2'ye ek kanıt olarak sunmak. `roles` kolundaki doğru kabul artışı ile doğru seçim kaybı, bu ayrıştırmayı sınamaya değer kılıyor. Böylece mevcut doğru seçimlerden vazgeçmeden kabul kazanımının korunup korunamadığı ölçülebilir. Bu henüz yapılmış bir deney veya kazanım garantisi değildir; yeni sürümde tek tarif ve kendisine özgü A2 eğitimiyle sınanmalı. P27'nin olumlu görünen kapsam sayısını seçerek kararlı sürüm değiştirilmedi.
