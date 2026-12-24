# P35 — Mevcut A2 kanıtlarının etkileşimi

**Puan hatası iyileşti, fakat güvenli kabul koşulları geçmedi. P35 kararlı sürüme alınmadı.** P34'e göre doğru tam morfolojik kabul +8, referansla uyuşmayan kabul +8, belirsiz kabul +1 değişti. P29'a göre +10 doğru kabul karşılığında toplam riskli kabul +9 arttı. Seçili sürüm P21 kaldı; bu tek varyasyon tam model/DEV aşamasına geçmeden kapatıldı.

## Soru ve tek değişiklik

P34 altı kanıtı bağımsız doğrusal katkılarla topluyordu. P35 aynı altı sayıyı değiştirmeden, bir kanıtın katkısının diğer kanıta ve temel A2 güvenine bağlı olmasını sağladı. Yeni kök, ek, aday, sözcük istisnası, komşu tablosu veya dilbilgisi kuralı eklenmedi.

`v` mevcut altı kanıt, `z` temel A2 logiti olmak üzere sabit tasarım:

1. Altı ana katkı `v_i`.
2. Farklı destek/çatışma çiftlerinden gelen 12 çapraz çarpım `v_i × v_j`.
3. Altı güven etkileşimi `v_i × (2 × sigmoid(clip(z,−60,60)) − 1)`.

Toplam 24 katsayı birlikte öğrenildi. Aynı işaret çiftinin destek ve çatışması birlikte pozitif olamayacağından üç çarpım cebirsel olarak sıfırdır ve baştan çıkarılmıştır. Kare terim, ek sabit terim, tek başına güven sütunu, öğrenilen eşik/düğüm, gizli katman veya sözcük bayrağı yok. Bütün kanıt sıfırsa yeni katkı tam sıfırdır. Ek 18 katsayı sıfırlandığında P34, modelin birebir alt durumudur.

Bu değişim P25'in genel logit eğimi/sabit terim ve görülmeyen/tek-aday bayraklı kalibrasyonundan farklıdır: burada mevcut kanıtın etkisi diğer kanıta göre değişir. Ham dil kanıtı ve A3 seçimi aynı kalır. Ek ilişkili sütunlar kapasiteyle birlikte düzenlileştirmenin etkisini de değiştirir; bu deney olası kazanımı yalnız etkileşimlerin temsil gücüne bağlayamaz.

## Deney disiplini

Öğrenici, değerlendirme kodu ve tarif (yerel kayıt) eğitimden önce özetlerle donduruldu. Aynı 24 fit belgesi dört altışarlı dış grupta, 17 ayrı belge eşik seçiminde kullanıldı. Dört dış temel kapı ve altı P29 iç temel kapı yeniden eğitilmeden kullanıldı. Her residual eğitim kaydında hem logit ofseti hem güven etkileşimi, dış grup ile o kaydın iç grubunu birlikte dışlayan kapıdan geldi. Dış belge kendi güven etkileşiminin eğitimine sızmadı.

P34'ün altı giriş özelliği, ofsetleri, etiketleri ve nüfusları 46812 kayıtta birebir doğrulandı. Ortak bağlamlar dışlanıyor; mevcut dış gruplar arasında ortak ham bağlam yok. 24 tasarım sütununun RMS ölçekleri yalnız eğitim nüfusunda hesaplandı; ortalama çıkarılmadı. İlk altı ölçek P34 ile aynı.

Kayıp aynı ortalama noktasal lojistik kayıp + .01 L2. Sıfır başlangıç ve L-BFGS-B en çok 200 adım/ftol1e-12/gtol1e-8 aynı. Kapasite, ceza, eşik veya tohum taraması yapılmadı. Dört fit tamamlanmadan dış sonuçlar ölçülmedi. Eşik, aynı 17 belgede bütün eşit puan gruplarıyla ≥300 kabul, ≥5 belge ve Wilson alt skor≥.99 koşulundan seçildi.

| Dış grup | Fit birimi | Optimizasyon adımı | Eşik |
|---|---:|---:|---:|
| 1 | 12575 | 14 | 0.897964788377 |
| 2 | 9878 | 15 | 0.880422008465 |
| 3 | 12178 | 16 | 0.895707572306 |
| 4 | 12181 | 16 | 0.891706135806 |

Geçiş için hem P34 hem P29'dan düşük Brier ve fazla doğru tam sözcük kabulü; P34, P29 ve aynı temel kapıdan fazla olmayan kaynak/birim riskli kabul; gerçek runtime paritesi gerekliydi. Runtime geçti, risk koşulları geçmedi. Sonuçtan sonra daha iyi görünen bir eşik seçilmedi.

## Sonuçlar

1511 dış cümle, 16184 kaynak sözcük, 15987 morfolojik birim. Bu tarihsel CALIB üzerindeki iç içe belge değerlendirmesidir; yeni bağımsız test değildir.

| Sistem | Doğru tam MORPH | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| Aynı dış temel A2 | 13350 | 128 | 2 | 2635 |
| P29: göreli kanıt | 13399 | 129 | 2 | 2585 |
| P34: altı kanıtın toplamı | 13401 | 129 | 2 | 2583 |
| P35: etkileşimler | 13409 | 137 | 3 | 2566 |

Her sistemde ayrıca 69 bölünmüş kaynak sözcük ve bunların 6 tanesinde MORPH alt aralığı bulunuyor. Alt aralıklar tam sözcük başarısı sayılmadı. Uyuşmazlık yarı otomatik kanonik referansa göre; her uyuşmaz kayıt bağımsız insan onaylı hata değildir. Risk sayısı uyuşmaz + belirsiz kabulü birlikte içerir.

| Sistem | Brier | Log-loss |
|---|---:|---:|
| Temel A2 | 0.032011880278 | 0.112634945637 |
| P29 | 0.031694959186 | 0.111247301228 |
| P34 | 0.031829625799 | 0.111364073002 |
| P35 | 0.031502756377 | 0.110544510326 |

Bu puan ölçülerinde düşük daha iyi; sigmoid çıktısının kalibre doğruluk olasılığı olduğu iddia edilmiyor. P34'e göre Brier farkı -0.000326869423; betimsel belge bootstrap %95 aralığı `[-0.0006364335636613057, -9.276945853103583e-05]`. P29'a göre fark -0.000192202810; aralık `[-0.00041936584474181046, 3.859272447641296e-05]` ve sıfırı içeriyor.

P34'e göre 53 doğru kazanılıp 45 kaybedildi; 14 riskli kabul eklenip 5 çıkarıldı. +8 doğru farkının belge aralığı `[-22.0, 36.0]`. P29'a göre risk farkının aralığı `[1.0, 18.0]`. 2.000 tekrar/tohum 3501 belge bootstrap, sabit tarihsel tahminleri betimler; deney seçiminin ve yeni dağılıma genellemenin belirsizliğini kapsamaz.

| Dış grup | Brier farkı P35−P34 | Doğru kabul farkı | Riskli kabul farkı |
|---|---:|---:|---:|
| 1 | -0.000472259 | -2 | +1 |
| 2 | -0.000511080 | +11 | +4 |
| 3 | -0.000300885 | -11 | -3 |
| 4 | +0.000083927 | +10 | +7 |

| TRAIN'de yüzey | Sözcük | P34 → P35 doğru kabul | P34 → P35 riskli kabul |
|---|---:|---:|---:|
| seen | 12614 | 11903 → 11900 | 74 → 80 |
| unseen | 3570 | 1498 → 1509 | 57 → 60 |

Görülmeyen yüzeylerde +11 doğruyla birlikte +3 riskli kabul; görülenlerde −3 doğruyla birlikte +6 riskli kabul var. Toplam Brier iyileşmesi bu işletim sonucunu örtmüyor.

| Uygun birim grubu | Birim | P34 → P35 doğru kabul | P34 → P35 riskli kabul | P34 → P35 Brier |
|---|---:|---:|---:|---|
| relative_zero | 5757 | 4926 → 4927 | 25 → 29 | 0.029523332 → 0.028895922 |
| relative_nonzero | 9853 | 8481 → 8488 | 106 → 111 | 0.033176505 → 0.033025152 |
| singleton | 4616 | 4035 → 4038 | 14 → 18 | 0.024569238 → 0.023697960 |

Tek aday satırı sıfır-göreli grubunun alt kümesidir; satırlar toplanamaz. Brier yalnız etiketi çözümlenmiş uygun birimlerde hesaplandı. Tek adaylı birimlerde puan hatası azalırken +3 doğruya karşı +4 riskli kabul oluştu. Bu gruba sonuçtan sonra özel model/eşik eklenmedi.

## Doğrulama

11 test geçti: 24 terimin tarifi/sınırları, P34'ün birebir alt model olması, sıfır kanıt, etkileşim davranışı, kullanılan ofset, sonlu değerler, 24 katsayının sayısal gradyanı, karar kimliği/kopyalama ve belge dışlama. 46812 iç OOF kaydı denetlendi; altı eski giriş ve ofset değişmedi.

Gerçek tokenizer 1511 cümlenin tamamında çalıştırıldı. 50811 adayın bütün A3 toplam/yerel/bağlam puanları, önerileri ve fiziksel yolları aynı. A2'nin altı ham kanıtı, 24 tasarım değeri, puanı ve rotası kayıtlarla birebir eşleşti. Bütün 345.127 ID, 256 byte ve dış grup başına 16 ek ham metin korundu; reddedilen aralıklarda MORPH ID sızıntısı sıfır. Yanlış A3 kimliği ve yanlış etkileşim dönüşümü reddedildi. Kararlı P21 kilidi ve eski makbuzlar doğrulandı.

## Doygunluk konusunda güncellenen karar

**Bu kanıt ailesinde güvenli kapsam artışı arayan yeni varyasyon döngüsünü durdurmayı öneriyorum.** P33 öğrenme hedefini, P34 sıfır kanıt temsilini, P35 kanıtların etkileşimini değiştirdi. Üçü de önceden tanımlanan birlikte kalite koşullarını geçmedi. Bu, mevcut geliştirme düzeni için bir mühendislik durdurma kararıdır.

**Tüm mimarinin doygunluğu kanıtlanmış değildir.** P35 Brier'i iyileştirdi; P32'de mevcut 12→18 belge temel A2 modelleri de veri artışına tepki verdi. Bunlar bilgi/öğrenme kapasitesinin tamamen tükendiğini söylememizi engeller. Donmuş A1/A3 ile mevcut DEV'deki 21.055 uygun doğru seçim tavanı da Türkçe genelinin tavanı değildir. Aynı küçük tarihsel nüfusta daha çok varyasyon denemek, bağımsız genelleme kanıtı sağlamaz.

Sonraki öneri, kararlı P21'in bağımsız ve örtüşmesi denetlenmiş metinlerde durumunu ölçmektir. Önce değerlendirme protokolü sabitlenmeli; sıradan Türkçe, sohbet, teknik metin, özel ad/marka, yabancı sözcük, kod/URL ve bileşik sözcükler ayrı izlenmeli. Yeni küme eşik/model ayarı için kullanılmamalı. Paketleme kararı ölçülen eksiklere göre daha sonra verilmeli. Bu çalışmada bağımsız küme veya paketleme başlatılmadı; kapalı TEST açılmadı. Kullanıcının A1/A3 dondurma kararı geçerli.
