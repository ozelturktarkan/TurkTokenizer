# P33 — A2 öğrenme hedefini değiştiren ilk varyasyon

**P29'a göre doğru tam morfolojik kabul +76, uyuşmaz kabul +18 değişti; belirsiz kabul aynı kaldı.** Güvenlik koşulları geçmedi. Önceden belirlenen durdurma kuralı uygulandı: yeni tam model eğitilmedi, DEV veya yeni veri üzerinde devam edilmedi. P21 kararlı sürüm aynı.

## Önce araştırma, sonra tek varyasyon

Kullanıcının sıralaması doğrultusunda önce [P32 doygunluk araştırması](../P032/S06E-P32-Mimari-Doygunluk-Arastirmasi.md) tamamlandı. Paketleme ve bağımsız küme hazırlığı ilerletilmedi. P32, mevcut A2'nin 12→18 eğitim belgesi aralığında veri artışına hâlâ tepki verdiğini ve donmuş katmanlarla kabul edilebilir 1.762 doğru seçimin reddedildiğini gösterdi. Aynı iki roles sinyalinin sıfır kaldığı 667 doğru ret de ayrı bir temsil sınırı olarak kaydedildi.

Bu bulgular bütün mimarinin doygunluğunu desteklemedi. İlk farklı işlev deneyi, mevcut iki sinyali genişletmeden öğrenme hedefini değiştirmek oldu. P33 yalnız bu soruyu sınadı; aynı anda başka varyasyonlar, paketleme veya yeni değerlendirme kümesi yapılmadı.

## Tek değişiklik

P28/P29, iki roles katsayısını noktasal lojistik kayıpla öğreniyordu. P33, her eğitim nüfusundaki bütün doğru–uyuşmaz analiz çiftleri için `log(1 + exp(-(z_doğru - z_uyuşmaz)))` ortalamasını ve aynı `.01 × katsayı_kareleri` cezasını kullandı. `z`, donmuş temel A2 logiti ile iki RMS ölçeklenmiş roles katkısının toplamı. Amaç doğru analize daha yüksek kabul skoru vermek.

Çiftli lojistik sıralama fikri [Burges ve diğerlerinin çalışmasından](https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/) yararlanır; bu uygulama iki doğrusal katsayıdan oluşur, sinir ağı veya tam RankNet değildir. Kabul/ret değerlendirmesi [seçici sınıflandırmanın risk–kapsam yaklaşımıyla](https://papers.nips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html) ele alındı; bu kaynakların teorik risk garantileri mevcut modele atfedilmez.

A1 adayları, fiziksel kök/ek yolu, bütün A3 toplam/yerel/bağlam puanları ve analiz seçimi aynı. Temel A2 katsayıları, P27 TRAIN tablosu ve P28'in destek/çatışma özellikleri aynı. P30 belge kararlılığı filtresi eklenmedi. Yeni sabit terim, sözcük kimliği, el yazısı istisna, özellik veya sınıf bazlı eşik yok. RMS ölçekleme/ortalama çıkarmama, sıfır başlangıç, L-BFGS-B en çok 200 adım/ftol1e-12/gtol1e-8 aynı.

Sigmoid ile 0–1'e dönüştürülen yeni skor **kalibre edilmiş doğruluk olasılığı değildir**. Runtime çıktısının `score_target` alanı bunu açıkça belirtir; `calibrated_probability` boş kalır. Brier ve log-loss ikincil tanı olarak verildi, yeni kaybın başarı ölçütü olarak seçilmedi.

## Aynı iç içe belge deneyi

P25 planındaki 24 CALIB fit belgesi dört altışarlı dış gruba ayrılmıştı. Her dış modelin iki katsayısı kalan 18 belgenin P29 iç OOF logitlerinde öğrenildi. Altı 12-belgelik iç temel kapı ve dört 18-belgelik dış temel kapı değiştirilmeden kullanıldı. Her eğitim çiftinin iki üyesi de ilgili dış grubun dışındaki fit nüfusundan gelir; dış etiketler katsayı, ölçek, temel kapı veya eşik eğitiminde kullanılmadı.

Her yeni eşik, diğer 17 CALIB belgesinde aynı P21 ≥300 kabul/≥5 belge/Wilson alt skor≥.99/eşit puanları bölmeme kuralından hesaplandı. Dört modelin eğitimi tamamlanmadan dış sonuçlar ölçülmedi. Hiperparametre veya eşik taraması yapılmadı. Çift sayıları bağımsız örnek sayısı değildir; aynı sözcük birçok çiftte yer alır.

| Dış grup | Fit birimi | Doğru–uyuşmaz çift | Destek katsayısı | Çatışma katsayısı | Eşik |
|---|---:|---:|---:|---:|---:|
| 1 | 12575 | 8513326 | 0.150567699 | -0.195190176 | 0.878697505322 |
| 2 | 9878 | 6041065 | 0.122032108 | -0.171423707 | 0.862933036287 |
| 3 | 12178 | 8239021 | 0.103651136 | -0.177983117 | 0.871935434983 |
| 4 | 12181 | 8369950 | 0.091318955 | -0.210323984 | 0.876742750878 |

## Sonuç

1511 dış cümle, 16184 kaynak sözcük, 15987 morfolojik birim. Sonuçlar tarihsel CALIB üzerinde, yeni bağımsız test değildir.

| Sistem | Doğru tam MORPH | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| Aynı dış temel A2 | 13350 | 128 | 2 | 2635 |
| P29 noktasal kayıp | 13399 | 129 | 2 | 2585 |
| P33 çiftli sıralama | 13475 | 147 | 2 | 2491 |

Her sistemde 69 bölünmüş kaynak sözcük ve bunların 6 tanesinde MORPH alt aralığı var; bu alt aralıklar tam sözcük başarısı sayılmadı. Uyuşmazlık yarı otomatik kanonik referansa göredir; her biri bağımsız insan onaylı hata değildir.

P29'a göre 91 doğru kabul kazanıldı, 15 doğru kabul kaybedildi. 21 riskli kabul eklendi, 3 riskli kabul kaldırıldı. Kaynak risk farkının betimsel belge bootstrap %95 aralığı `[5.0, 38.0]`.

Birincil ölçüt, her dış grubun kendi puan sıralamasında, eşit puan grubunu birlikte kabul eden risk–kapsam eğrisinin alanıydı. Her grubun son riski, o grubun birim sayısı/N ile ağırlıklandırıldı. Ayrı öğrenilmiş dış modellerin puanları birbirleriyle sıralanmadı; dış alanlar etiketli birim sayısına göre birleştirildi. Daha küçük daha iyi:

- P29: 0.004999707690.
- P33: 0.004990290247.
- Fark: -0.000009417443; betimsel belge %95 aralığı `[-4.412860339699581e-05, 3.828090086090772e-05]`.

Küçük sıralama kazancının aralığı sıfırı içeriyor. Buna karşılık işletim eşiğinde riskli kabul sayısı arttı. Eğri alanı ve işletim eşiği farklı soruları yanıtlar; biri iyileşti diye diğeri geçmiş sayılmadı.

| Dış grup | Alan farkı P33−P29 | Doğru kabul farkı | Uyuşmaz kabul farkı |
|---|---:|---:|---:|
| 1 | -0.000027340 | +30 | +1 |
| 2 | -0.000048635 | +21 | +3 |
| 3 | -0.000010536 | +14 | +2 |
| 4 | +0.000073165 | +11 | +12 |

| TRAIN'de yüzey | Sözcük | P29 → P33 doğru kabul | P29 → P33 riskli kabul |
|---|---:|---:|---:|
| seen | 12614 | 11902 → 11902 | 76 → 78 |
| unseen | 3570 | 1497 → 1573 | 55 → 71 |

P29→P33 Brier 0.031694959→0.031702623; log-loss 0.111247301→0.111452440. Bunlar kalibrasyon başarısı iddiası değildir.

Önceden kaydedilen tam aşamaya geçiş koşulları: `{"weighted_within_fold_grouped_AURC_lower": true, "more_correct_source_than_P29": true, "source_risk_not_higher_than_P29": false, "source_risk_not_higher_than_same_base": false, "unit_risk_not_higher_than_P29": false, "unit_risk_not_higher_than_same_base": false}`. Koşullar birlikte geçmediğinden bu varyasyon için yeni tam fit, DEV veya yazılmış küme değerlendirmesi yapılmadı. Sonuçtan sonra başka eşik seçilmedi.

## Doğrulama ve sınır

On test geçti: çiftli kayıp/sonlu fark gradyanı, ortak logit kaydırması, sıra değişmezliği, sıfır özellik, eksik sınıf, risk eğrisi/tie/belge ağırlığı ve belge dışlama. 46812 OOF tanığı ve altı temel eğitim nüfusu denetlendi.

Dört modelin gerçek tokenizer'ı bütün 1511 cümlede çalıştı. 50811 adayın tüm A3 puanları ve bütün öneri sözlükleri, fiziksel yollar ve sınırlar aynı. A2 özellik/skor/rota paritesi değerlendirme kayıtlarıyla aynı. Bütün 345.127 ID ve 256 byte korundu; dış grup başına 16 ek ham metin kayıpsız döndü, reddedilen aralıklarda MORPH ID sızıntısı sıfır. Yanlış A3 bileşeni reddedildi. Önceki makbuzlar ve kararlı kilit doğrulandı.

## Çıkarım ve sonraki tek soru

**Bu kayıp değişikliği güvenli işlev kazanımı sağlamadı. Bu sonuç bütün mimarinin doyduğu anlamına gelmiyor.** Aynı sıfır kanıtla yalnız katsayı veya kayıp değiştirerek ayrıştırılamayan örnekler kalıyor. P32'deki veri boyutu tepkisi ve temsil kör noktaları geçerli.

Sonraki olası P34 sorusu, alternatiflere göre üstünlük sinyaline ek olarak **seçilen kök/ek analizinin komşularıyla kendi başına tutarlılığını** A2'ye verebilmek. Böyle bir sinyal, tek adayda mevcut roles farkının sıfırladığı bilgiyi taşıyabilir. Bir öneridir; P33 içinde uygulanmadı ve faydası kanıtlanmadı. Tarifi önceden yazılacak, yalnız bir varyasyon olarak ve aynı A1/A3 donuğu altında sınanacak. Daha fazla genel katsayı/eşik taraması bu deneyi devam ettirmek sayılmayacak.

Paketleme ve bağımsız küme alanlarının hazırlanması ertelendi. Kararlı giriş P21 kaldı; kapalı TEST açılmadı. Yeni bağımsız başarım veya global doygunluk iddiası yok.
