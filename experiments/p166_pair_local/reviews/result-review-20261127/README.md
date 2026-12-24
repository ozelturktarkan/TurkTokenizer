# P166 sonuç incelemesi — mevcut kayıtlardan

Koşu: `20261127T205207689332Z`, COMPLETE, 59,438 saniye, CPU. Nöral eğitim yok. Bu incelemede koşu yeniden başlatılmadı, yeni deney/eğitim/eşik seçimi yapılmadı. P21'e veya sonuç dosyalarına müdahale edilmedi.

## Hedef ve kontroller

| Grup | Doğru seçim P21 → P166 | Doğru kabul P21 → P166 |
|---|---:|---:|
| İki radikal | 0 → 2 | 0 → 2 |
| 59 ADJ kontrolü | 59 → 59 | 58 → 58 |
| 45 NOUN kontrolü | 45 → 45 | 45 → 45 |
| Kapsam dışı YAKIN / Sevgili | 0 → 0 | 0 → 0 |

104 kontrolün tek tek yol ve kabul bayrakları da aynı; yalnız toplamların eşitliği kontrol edilmedi. İki radikal hedefinin yeni A2 skoru 0,906774; eşik 0,882005. Skor kalibre edilmiş doğruluk olasılığı olarak yorumlanmaz.

## Tam DEV sonucu

23.119 birimde 17 yol değişti: kaynak referansına göre 10 kazanç, 7 kayıp, net +3 seçim (21.073→21.076). Kazançlar radikal ×2, manyetik ×6, musallat ×1, entel ×1. Bunlardan yalnız radikal ×2 ve musallat yeni doğru kabul oldu. Manyetik ve entel doğru kaynak yoluna dönse de yeni A2 reddetti.

Doğru kabul 19.295→19.290, net −5: 3 yeni doğru kabul karşılığında 8 eski doğru kabul kaybedildi. Sekizin ikisi çekirdek değerler / çekirdek değerlerini satırlarında NOUN→ADJ değişimiyle; altısı A3 puanı ve seçimi aynı kalan satırlarda yeni A2 nedeniyle reddedildi: sindirilebildiği, kriterler, DENGE, söyleyenlerden, İstatistik, içte. Yeni kapının hem katsayıları hem eşiği değişti; altısını yalnız eşik artışına bağlamak doğru olmaz. Eski eşik 0,881806552, yeni eşik 0,882005324. DEV'e bakıp eşiği düşürme veya eski kapıyı yeni A3'e takma yapılmadı.

Kaynakla uyuşmayan kabul 174→174; ek yanlış kabul 0, kaldırılan yanlış kabul 0. Referansı belirsiz kabul 3→3. Böylece yanlış kabulleri azaltma kazancı yok; doğru kabul kapsamı azalmış.

## Yedi seçim kaybı gerçek hata mı?

Ham metrikler korunur. Aşağıdakiler yalnız ajan dilsel incelemesidir; yeni altın etiket veya eğitim etiketi değildir:

- **rulo şeklinde:** NOUN okuması açıkça destekleniyor; ADJ'ye çevirme gerçek seçici hatası adayı. İki model de bu yolu kabul etmemiş.
- **haklarına vakıf**, **Patron ceberut, ters…:** ADJ okumaları güçlü; kaynak NOUN etiketleri şüpheli. Kaynak uyuşmazlığını otomatik gerçek kayıp sayma. İkisi de önceden ve sonradan reddedilmiş.
- **çekirdek değerler** ×2, **konserve mantar** ×2: sözcüğün türü ile niteleme görevinin ve birleşik yapı etiketleme geleneğinin ayrılması gerekiyor. Temiz gerçek hata veya temiz kazanım diye yeniden sayılmadı. Çekirdek satırlarında mevcut iki kaynakla uyumlu kabul kaybı raporda korunur.

## CALIB'de dar kuralın desteği zayıf ve etiketler sorunlu

Kural fit'te 4, threshold'ta 4 satırı değiştiriyor. Kaynak etiketine göre fit'te yalnız 1, threshold'ta 0 doğru yeni seçim var. Bu sekiz satırın hepsi gerçek yanlış diye yorumlanamaz:

- **lirik fok destanı:** kaynak NOUN; bağlam ADJ'yi destekliyor, referans şüpheli.
- **sari giyen Hintli işkadınları:** kaynak ADJ; bağlam giyilen şeyi adlandıran NOUN okumasını destekliyor. Fit'in kaynakla uyumlu tek değişimi bu; onu temiz pozitif eğitim desteği sayamayız.
- **yengeç, tilki, kurt ve kuş gibi hayvanlar:** kaynak NOUN ve bağlam uyumlu; kuralın tilkiyi ADJ yapması somut bir aşırı müdahale karşı örneği.
- **vokal yaptığı**, **telif kapsamında**, **kupon ödemeli**, **asalak gibi**, **hasıl olur**: aynı yerel üstünlük koşulu farklı işlevlere taşınıyor; topluca sıfatlaştırmayı gerekçelendirmiyor. Bunlar ayrı tam bağlam incelemesi olmadan yeni etiket yapılmadı.

Sonuç: dar kural iki hedefte işe yarıyor, ancak genel kullanıma hazır değil. "Yerel ADJ üstünlüğü" tek başına güvenilir düzeltme kanıtı değil. Sonraki çalışma için önce bu mevcut isim karşı örnekleri ve CALIB referans sorunları ele alınmalı; ayrıca kuralın dışındaki altı kabul kaybı A2'nin kapsam dışı etkisi olarak ayrı tutulmalı. Bu bulgular yeni büyük model eğitimi gerektirmiyor; bu turda yeni pilot hazırlanmadı.

## Bütünlük ve kapsam

14 koşu çıktısının hash'i, hazırlık makbuzunun hash'i, 179 sabit kaynak ve P21'in 166 kilitli dosyası doğrulandı. Koşu kayıtlarında yanlış A2 eşleşmesi reddi ve 5 cümlede kayıpsız geri dönüş kontrolleri geçmiş. A2 CALIB fit/threshold belgeleriyle eğitilmiş; kontroller DEV'de kalmış. Tekrar kullanılan geliştirme verisi bağımsız test değildir. Ajan inceleme etiketleri aktarılmadı; P21, kaynak etiketleri, eşik ve mevcut modeller değişmedi. Teknik COMPLETE başarı/terfi anlamına gelmiyor.
