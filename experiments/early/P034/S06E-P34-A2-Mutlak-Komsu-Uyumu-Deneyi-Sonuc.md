# P34 — Seçilen analizin mutlak komşu uyumu

**P34 geçiş koşullarını sağlamadı.** P29'a göre doğru tam morfolojik kabul +2, uyuşmaz kabul +0, belirsiz kabul +0 değişti. Brier kötüleşti. Önceden tanımlanan durdurma koşulu uygulandı; tam model/DEV aşamasına geçilmedi. Seçili kararlı sürüm P21 kaldı.

## Tek varyasyonun tarifi

P32, genel mimari doygunluğunu kanıtlamadı. P33'te aynı iki roles özelliğinin kaybını değiştirmek güvenli kapsam kazancı vermemişti. P34 bu nedenle P29'un noktasal lojistik eğitimine döndü ve yalnız kanıt temsilini genişletti. P33 çiftli kaybı ve P30 kararlılık filtresi taşınmadı.

Eski iki özellik, seçilen adayın diğer adaylara göre komşu ilişkilerinden ne kadar destek aldığını ölçüyordu; tek adayda fark sıfırdı. P34 bu iki sayıyı birebir korudu. Bunlara sol ve sağ komşu için ikişer destek/çatışma değeri eklendi: seçilen güvenli fiziksel yolun işlev durumu ile hemen yanındaki aday durumları arasındaki eski P27 uyum değerinin ağırlıklı ortalaması. Ağırlıklar komşunun donmuş P21 A3 toplam puanlarının softmax dönüşümü. İmzalar sözcük kökü kimliğini içermez; son sözcük türü ve mevcut işlev sınıflarını kullanır.

Her yöndeki işaretli ortalama önce hesaplanır, sonra pozitif/negatif parçaya ayrılır. Uyumluluk [-2,2], altı özelliğin her biri [0,2] aralığında. Ek ölçek çarpanı veya ayarlanabilir pencere yok. Bu değerler bir dilbilgisi ispatı veya kalibre doğruluk olasılığı değildir; TRAIN'den öğrenilmiş yan yana görülme kanıtıdır.

Gerçek ham metin grupları ve tuple kimlikleri kullanıldı. Noktalama, nötr düğüm veya korunmuş alanın ötesine atlanmadı. Güvenli olmayan seçilmiş yolun mutlak kanıtı sıfır. Komşudaki güvenli olmayan adayların ağırlığı sıfır katkı verir; güvenli adaylara yeniden dağıtılmaz. Komşunun altın etiketi veya kesinleştirilmiş analizi kullanılmadı.

A1, bütün A3 toplam/yerel/bağlam puanları ve seçilen kök/ek yolları, kimlikler, BPE, metin sınırları ve etiketler aynı. Yeni özellikler yalnız A2'ye ayrı kanaldan iletildi; A3 öneri sözlüğüne yazılmadı.

## Eğitim ve karşılaştırma

Tarif ve kaynaklar özellik çıkarımı/eğitimden önce protokolle (yerel kayıt) donduruldu. P25'in 24 CALIB fit belgesi dört altışarlı dış grupta, 17 ayrı CALIB belgesi eşik için kullanıldı. Dört 18-belgelik dış temel kapı ve P29'un altı 12-belgelik iç temel kapısı değişmeden kullanıldı. Her dış modelin altı katsayısı, dış grubu görmeyen iç OOF temel logitlerinde eğitildi. Ortak içerik imzaları nüfustan çıkarılıyor; mevcut bölünmede dış gruplar arasında ortak bağlam bulunmadı.

Kayıp P28/P29 ile aynı: ortalama noktasal lojistik kayıp + .01 L2. Her eğitim nüfusunda RMS ölçekleme, ortalama çıkarmama, ek sabit terim olmaması, sıfır başlangıç ve aynı L-BFGS-B durdurma ayarları korundu. Altı katsayının hepsi birlikte yeniden öğrenildi. Eşik yine 17 belgede bütün eşit puan gruplarıyla ≥300 kabul, ≥5 belge ve Wilson alt skor≥.99 kuralından hesaplandı. Dört modelin fit işlemi tamamlanmadan dış sonuçlar ölçülmedi. Eşik veya özellik taraması yapılmadı.

Katsayı sırası: göreli destek, göreli çatışma, sol destek, sol çatışma, sağ destek, sağ çatışma. İşaretler eğitime bırakıldı; isimler zorunlu monotonluk kuralı değildir.

| Dış grup | Fit birimi | Altı katsayı | Eşik |
|---|---:|---|---:|
| 1 | 12575 | +0.158868, -0.100629, +0.000912, +0.026300, +0.074486, +0.009262 | 0.892902068161 |
| 2 | 9878 | +0.154805, -0.083200, +0.040095, +0.008066, +0.034602, -0.000404 | 0.879208995826 |
| 3 | 12178 | +0.141153, -0.112795, +0.038266, +0.012443, +0.083221, -0.044890 | 0.888357863925 |
| 4 | 12181 | +0.149796, -0.109877, +0.024887, +0.004342, +0.070307, -0.059724 | 0.889583778647 |

## Sonuç

1511 dış cümlede 16184 kaynak sözcük ve 15987 morfolojik birim değerlendirildi. Bu tarihsel CALIB'dir; yeni bağımsız test değildir.

| Sistem | Doğru tam MORPH | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| Aynı dış temel A2 | 13350 | 128 | 2 | 2635 |
| P29: göreli roles | 13399 | 129 | 2 | 2585 |
| P34: göreli + mutlak komşu | 13401 | 129 | 2 | 2583 |

Her sistemde ayrıca 69 bölünmüş kaynak sözcük var; bunların 6 tanesindeki MORPH alt aralıkları tam sözcük başarısı sayılmadı. Uyuşmazlık yarı otomatik kanonik referansa göredir; her biri bağımsız insan onaylı hata değildir.

P29'a göre 26 doğru kabul kazanılıp 24 kaybedildi. 3 riskli kabul eklendi, 3 kaldırıldı. Net +2 doğru kabulün betimsel belge bootstrap %95 aralığı `[-14.0, 18.0]`. Risk farkı aralığı `[-5.0, 5.0]`.

Brier 0.031694959186 → 0.031829625799; fark +0.000134666613, daha yüksek daha kötü. Betimsel belge %95 aralığı `[6.366335200919602e-06, 0.00029554083558277697]`. Log-loss 0.111247301228 → 0.111364073002. Bootstrap 2.000 kez belgeleri örnekler; sabit tarihsel tahminlerin belirsizliğini betimler, deney seçiminin veya yeni veriye genellemenin belirsizliğini kapsamaz.

| Dış grup | Brier farkı P34−P29 | Doğru kabul farkı | Uyuşmaz kabul farkı |
|---|---:|---:|---:|
| 1 | +0.000108526 | +11 | +0 |
| 2 | +0.000054250 | +2 | -1 |
| 3 | +0.000301818 | -6 | +2 |
| 4 | +0.000125021 | -5 | -1 |

| TRAIN'de yüzey | Sözcük | P29 → P34 doğru kabul | P29 → P34 riskli kabul |
|---|---:|---:|---:|
| seen | 12614 | 11902 → 11903 | 76 → 74 |
| unseen | 3570 | 1497 → 1498 | 55 → 57 |

Görülmeyen yüzeylerde doğru kabul yalnız 1 artarken riskli kabul 2 arttı; toplam riskin değişmemesi, bu dağılımı gizlememeli.

## Sıfır kanıt boşluğu kapandı mı?

Özellik çıkarımında 2.441 CALIB cümlesinin 27336 birimi işlendi. Eski kanıtın sıfır olduğu 10687 birimin 9246 tanesi artık mutlak kanıt taşıyor. Tek adaylı 8255 birimin 7854 tanesinde yeni kanıt var. Bu sayılar fit ve eşik nüfuslarının toplamı; başarı ölçümü değildir.

Aşağıdaki tablo yalnız dış değerlendirmedeki A2'ye uygun birimlerdir. Tek aday grubu sıfır-göreli grubunun alt kümesidir; satırlar toplanamaz. Brier yalnız etiketi çözümlenmiş birimlerde hesaplandı.

| Grup | Uygun birim | Mutlak kanıt taşıyan | P29 → P34 doğru birim kabulü | P29 → P34 Brier |
|---|---:|---:|---:|---|
| relative_zero | 5757 | 5269 | 4920 → 4926 | 0.029269337 → 0.029523332 |
| relative_nonzero | 9853 | 9852 | 8485 → 8481 | 0.033111527 → 0.033176505 |
| singleton | 4616 | 4423 | 4027 → 4035 | 0.024240190 → 0.024569238 |

Temsil açısından boşluk kapandı; fakat yeni sayılar doğru/yanlış kabulü yeterince iyi ayırmadı. Sıfır-göreli gruptaki +6 doğru kabul, göreli kanıtı olan gruptaki −4 kayıpla büyük ölçüde silindi. Tek aday grubunda +8 doğru kabul olsa da Brier kötüleşti. Bu alt grupları sonuçtan sonra ayrı eşik veya yeni eğitime çevirmedik.

Geçiş koşulları: `{"pooled_brier_lower_than_P29": false, "more_correct_source_than_P29": true, "source_risk_not_higher_than_P29": true, "source_risk_not_higher_than_same_base": false, "unit_risk_not_higher_than_P29": true, "unit_risk_not_higher_than_same_base": false}`. P29'a göre Brier iyileşmedi; aynı dış temel kapıya göre kaynak/birim riskli kabul sayısı 1 yüksek. Bu nedenle tam model, DEV ve yazılmış regresyon kümesine geçilmedi.

## Doğrulama ve karar

11 test geçti: ağırlıklı ortalama/yön, tek aday, güvenli olmayan aday payı, nötr bariyer, sınırlar/sonlu değerler, puan kaydırma/sıra, altı özellikli kapı, karar kimliği/kopyalama ve belge dışlama. 46812 OOF kaydının nüfusu, dışlanan belgeleri, etiketleri, özellikleri ve temel logitleri denetlendi.

Özellik çıkarımında 86179 adayın A3 puan izinin özeti eski P28 ile birebir aynı; eski iki özellik de her birimde aynı. Gerçek dış tokenizer çalıştırmasında 50811 adayın tüm A3 puanları ve önerileri değişmedi. Bütün 1511 cümlenin A2 kanıt/skor/rota paritesi doğrulandı. Bütün 345.127 ID, 256 byte ve dış grup başına 16 ek ham metin kayıpsız korundu. Ret aralıklarında MORPH ID sızıntısı sıfır; yanlış A3 modeli reddedildi. Önceki makbuzlar ve P21 kilidi doğrulandı.

**Bu varyasyonu kararlı sürüme almadık.** P33 kayıp değişimi ve P34 mutlak komşu kanıtı, mevcut roles ailesinde güvenli ilerleme göstermedi. Aynı tablodan yeni katsayı/eşik türevleri aramayı burada durdurmak uygun. Bu, tüm mimarinin doygunluğunun kanıtı değildir; P32'nin iki mevcut eğitim boyutundaki iyileşme bulgusu ve donmuş seçicideki kapasite sınırı devam ediyor.

Sonraki olası işlev sorusu, aynı kanıtı doğrusal toplam yerine koşullu etkileşimlerle değerlendiren sınırlı bir A2 öğrenicisinin yararlı olup olmadığıdır. Önce daha önce denenmiş kalibrasyon dönüşümlerinden farkı ve sabit kapasitesi yazılmalı; bu rapordaki kaybedilen sözcüklere özel kurallar üretilmemeli. Bu henüz denenmedi, faydası kanıtlanmadı ve P34 içinde yeni varyasyon başlatılmadı. A1/A3 dondurma kararı geçerli. Paketleme ve yeni bağımsız küme hazırlığı ertelenmiş durumda; TEST açılmadı.
