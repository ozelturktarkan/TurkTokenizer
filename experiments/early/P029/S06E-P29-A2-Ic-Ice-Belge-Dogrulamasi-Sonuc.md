# P29 — P28 A2 tarifinin belge dışında doğrulanması

**P28'in iki roles sinyali, kendi etiketlerini öğrenmede kullanmadığı belgelerde toplam olasılık hatasını azalttı. Doğru morfolojik kabul +49, uyuşmaz + belirsiz kabul +1 değişti.** Brier hatası dört grubun 3 tanesinde azaldı. Birlikte belirlenen kalite koşulları geçmedi. P21 kararlı, P28 ayrı deney olarak aynı kaldı.

Bu sonuç, eski DEV'deki 19.293 → 19.323 doğru kabul sayımının yeni sürümü değildir. Aşağıdaki sayımlar **24 CALIB fit belgesinin dışarıda tutulan bölümlerinde**, daha az belgeyle öğrenilmiş doğrulama kapılarına aittir. P28'in mevcut tam kapısı veya P21'in kararlı kapısı değiştirilmedi.

## Bu tur neden doğrulama yaptı?

P28 tekrar kullanılan DEV'de 30 ek doğru kabul ve 5 daha az uyuşmazlık sağlamıştı; görülmemiş yüzeylerde risk 3 artmış, yazılmış 216 örnekte doğru kabul 5 azalmıştı. Aynı DEV üzerinde yeni katsayı, özellik veya eşik denemek yerine, **öğrenme tarifinin belge değişiminde dayanıklılığı** sınandı.

P21 A1 ve bütün A3 toplam/yerel/bağlam puanları, seçilen fiziksel yollar, ID'ler, BPE ve metin sınırları sabit. P27 roles tablosu ve P28'in destek/çatışma sinyalleri aynı. Roles bilgisi yalnız A2'ye gidiyor. Yeni özellik, sözcük istisnası, alt grup eşiği veya hiperparametre taraması eklenmedi.

## İç içe belge ayrımı

Mevcut P25 planındaki 24 belge, önceden var olan dört altışarlı grupla kullanıldı. Her dış turda altı belge değerlendirmeye ayrıldı; diğer 18 belge temel kapı ve roles katkısının öğrenme havuzu oldu.

Roles katkısının öğreniminde kullanılacak temel logitleri üretmek için bu 18 belge içeride tekrar ayrıldı: her iç kapı 12 belgeyle eğitildi, altı farklı belgede puan verdi. Dış değerlendirme belgeleri hem bu iç kapılardan hem de roles katsayılarının öğreniminden tamamen çıkarıldı. İki dışlama grubunun sırası sonucu değiştirmediği için toplam altı farklı 12-belgelik temel kapı yeterli oldu. Dış tahminlerin 18-belgelik temel kapıları, P25'te doğrulanmış modellerden birebir kullanıldı.

Her dış modelin iki roles katsayısı, kalan 18 belgenin iç OOF logitlerinde öğrenildi. P28 tarifi aynı: ortalama lojistik kayıp + .01 L2, RMS ölçekleme/ortalama çıkarma yok, sabit terim yok, sıfır başlangıç, L-BFGS-B en çok 200 adım. Değerlendirme belgelerinden ölçek veya katsayı öğrenilmedi. Daha önce kaydedilmiş P28 katsayıları da değerlendirme belgelerini görmüş olacağından bu dış tahminlerde kullanılmadı.

Her turda temel ve roles kapısının eşiği ayrı ayrı, diğer **17 CALIB eşik belgesinde** aynı P21 ≥300 kabul/≥5 belge/Wilson alt skor ≥.99/eşit puanı bölmeme tarifinden seçildi. Dış grubun değerlendirme etiketleri eşiğe girmedi. Bu ölçüt bir nüfus doğruluğu garantisi değildir.

46812 iç OOF satırının hangi kapıdan geldiği, etiket/özellik kimliği ve dışlanan belgeleri denetlendi. Altı iç eğitim nüfusu ve dört dış modelin eğitim nüfusu ayrı özetlerle doğrulandı. Eş bağlamın başka belgede bulunması durumunda eğitimden çıkaran denetim çalışıyor; bu veride dış gruplar arasında fiilen örtüşen bağlam sayısı sıfır. 2440 ham bağlam imzası yeniden hesaplandı. TEST açılmadı; bu tur DEV tahminleri/etiketleriyle model veya eşik değerlendirmesi yapılmadı.

## Dışarıda tutulan belgelerin toplamı

1511 cümle, 16184 kaynak sözcük, 15987 morfolojik birim. Etiketi çözülmüş ve güvenlik koşullarını geçen 15604 birimde olasılık ölçümü:

- Brier: 0.032011880 → 0.031694959. Daha düşük daha iyi.
- Log-loss: 0.112634946 → 0.111247301.
- Birleştirilmiş Brier farkının betimsel belge bootstrap %95 aralığı: `[-0.0005126222725544676, -0.00012292296260327208]`.
- Her belgeye eşit ağırlık verilen Brier farkı: -0.000265423; aralık `[-0.0004851833443181503, -4.873508181553399e-05]`.

| Doğrulama sistemi | Doğru tam MORPH kabul | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| Dış grubun temel A2 kapısı | 13350 | 128 | 2 | 2635 |
| Aynı kapı + P28 roles tarifi | 13399 | 129 | 2 | 2585 |

Her iki sistemde ayrıca 69 bölünmüş kaynak sözcük ve bunların 6 tanesinde MORPH alt aralığı var; alt aralıklar tam sözcük başarısı sayılmadı. Seçilen analizler aynı olduğundan değişimler yalnız kabul/ret kararlarında.

Doğru kabulde 83 kazanım ve 34 kayıp; 7 eski riskli kabul kalkarken 8 yeni riskli kabul oluştu. Doğru kabul farkının betimsel %95 aralığı `[23.0, 78.0]`, risk farkının aralığı `[-6.0, 8.0]`. Uyuşmazlık yarı otomatik referansa göredir; insan tarafından doğrulanmış dilbilimsel hata sayısı değildir.

## Grup bazında sonuçlar

| Dış grup | Kaynak sözcük | Brier farkı | Doğru kabul farkı | Riskli kabul farkı |
|---|---:|---:|---:|---:|
| 1 | 3143 | -0.0006689 | +4 | +0 |
| 2 | 5836 | -0.0003418 | +26 | +0 |
| 3 | 3601 | +0.0001320 | +2 | +0 |
| 4 | 3604 | -0.0004132 | +17 | +1 |

| TRAIN'de yüzey görülmesi | Sözcük | Doğru kabul temel → roles | Riskli kabul temel → roles |
|---|---:|---:|---:|
| seen | 12614 | 11891 → 11902 | 77 → 76 |
| unseen | 3570 | 1459 → 1497 | 53 → 55 |

Her dış grupta doğru kabul arttı; olasılık hatası bütün gruplarda aynı yönde gitmedi. Görülmemiş yüzeylerde kapsam kazanımına risk artışı eşlik ediyor. Bu grupların sonucuna göre modele özel eşik veya istisna eklenmedi.

| Dış grup | Roles fit örneği | Destek katsayısı | Çatışma katsayısı | Temel eşik | Roles eşik |
|---|---:|---:|---:|---:|---:|
| 1 | 12575 | 0.179190 | -0.090678 | 0.889153153 | 0.892723341 |
| 2 | 9878 | 0.175118 | -0.079490 | 0.878955330 | 0.876280410 |
| 3 | 12178 | 0.169037 | -0.119285 | 0.880158929 | 0.882824236 |
| 4 | 12181 | 0.169795 | -0.123698 | 0.887736342 | 0.885772458 |

Katsayılar RMS ile ölçeklenmiş özellikler içindir; ham etki katsayı/ölçek oranıdır. Dört modelde de desteğin yönü pozitif, çatışmanın yönü negatiftir. İşaretlerin korunması kabul hatasının artmayacağını garanti etmez. Hiçbir dış model kazanan seçilmedi veya kalıcı kapı yapılmadı.

## Gerçek çıktı ve sınırlar

Üç belge ayırma testi geçti. Bütün 46812 OOF tanığı ve altı eğitim nüfusu ayrı denetimden geçti. Dört dış turun gerçek tokenizer'ları bütün 1511 cümlede çalıştı: 50811 adayın toplam/yerel/bağlam puanları aynı; öneriler, fiziksel yollar ve ham sınırlar P21/P28 kayıtlarıyla aynı. A2 özellikleri, olasılıkları ve kabul kararları kaydedilmiş değerlendirmeyle birebir eşleşti.

Bütün 345.127 ID ve 256 byte değeri korundu; her dış modelde 16 ek ham metin kayıpsız döndü. Ret aralığından MORPH ID sızıntısı sıfır; yanlış A3/kanıt bağlaması reddediliyor. Eski kaynak/model/makbuzlar doğrulandı.

Bu, bu çalıştırmada etiketi dışarıda bırakılmış **tarihsel CALIB verisi** üzerinde bir doğrulamadır. Bu belgeler proje tasarım geçmişinde kullanıldı; dolayısıyla yeni bağımsız test veya tasarım seçiliminden arınmış genelleme tahmini değildir. İç/dış kapılar 12/18 belgeyle, tam çalışma kapısı daha çok belgeyle öğrenir. Eşik belgeleri turlar arasında ortaktır; modellerin eğitim nüfusları da örtüşür. 2.000 tekrar/tohum 2901 belge bootstrap aralıkları, modeller yeniden eğitilmeden hesaplanmış betimsel aralıklardır.

## Karar ve devam

Roles bilgisinin A2 olasılığına katkısı bu daha sıkı ayırmada da görülüyor. **Yanlış kabulün artmaması koşulu ise tümüyle karşılanmadı.** Koşullar: `{"pooled_brier_lower": true, "more_correct_source_accepts": true, "no_more_source_risk": false, "no_more_unit_risk": false, "all_A3_scores_and_choices_unchanged": true}`. P28'in DEV kazanımı geçersiz sayılmadı; bunun her belge grubunda aynı güvenlik kazanımına dönüşmediği kaydedildi.

P21 kararlı sürüm olarak kaldı; P28 kodu ve tam modeli değişmedi. P29 yalnız sabit tarifi sınayan doğrulama dosyaları ve modelleri üretir. Sonraki A2 çalışmasının açıklaması gereken konu, roles desteğinin özellikle görülmemiş sözcükte ne zaman güvenilir olduğudur. Bunu aynı DEV'de istisna veya eşik taramasıyla çözülmüş saymamalıyız; yeni hipotez için eğitimden gelen kanıtın güvenilirliğini ve ayrı değerlendirme düzenini baştan tanımlamak gerekir. Bağımsız başarım iddiası hâlâ tasarımda kullanılmamış, belge/içerik örtüşmesi denetlenmiş veri gerektirir. Kullanıcı değiştirmedikçe P21 A1 ve A3 donuk kalır.
