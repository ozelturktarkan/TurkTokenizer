# P166 — İsim karşı örnekleri ve altı kapsam dışı A2 kaybı

**En küçük somut düzeltme adayı A2 kapsamını sınırlamaktır:** A3'ün tam puanları ve karar kanıtları P21 ile aynıysa P21 kabul kararını koru; değişmişse P166 için yeniden eğitilmiş A2'yi kullan. Bu yeni bir A2 bileşeni olarak kimliklendirilmelidir. Bu turda yalnız mevcut kararlar üzerinden hesap yapıldı; çalışma zamanı değiştirilmedi.

İsim seçimi için tek bir güvenilir puan katsayısı bulunmuş değildir. Bağlamı tamamen sıfırlayan kural, gerçek isim kullanımlarına da müdahale ediyor. A2 kapsam ayrımı bu A3 hatalarını çözmüş sayılmaz.

## Altı A2 kaybının nedeni

P21 eşiği **0,881806552**, P166 eşiği **0,882005324**. Altı kayıtta tam karar nesnesi, sınırlar, arama durumu ve kodlanabilirlik değişmemiş; değişen kabul fonksiyonudur.

| Sözcük | Eski A2 skoru | Yeni A2 skoru | Yeni skor eski eşiğe yeter mi? |
|---|---:|---:|---|
| sindirilebildiği | 0,881883975 | 0,881984533 | Evet |
| kriterler | 0,881897491 | 0,881624597 | Hayır |
| DENGE | 0,882046434 | 0,881603476 | Hayır |
| söyleyenlerden | 0,881808772 | 0,881834064 | Evet |
| İstatistik | 0,881935648 | 0,881448726 | Hayır |
| içte | 0,882389989 | 0,881829114 | Evet |

İlk ve dördüncü satırda skor artmasına rağmen yükselen eşik yüzünden kabul kaybolmuş. İçte satırında skor düşmüş ama eski eşiğin üstünde kalmış. Diğer üçünde skor eski eşiğin de altına inmiş. Dolayısıyla yalnız eski eşiğe dönmek altı kaybın hepsini çözmez. Bu karşılaştırma kaydedilmiş iki eşik/puan çiftinin açıklamasıdır; DEV üzerinde yeni eşik seçilmedi. Skorlar kalibre edilmiş doğruluk olasılığı değildir.

## Sabit kapsam yönlendirmesinin kayıt hesabı

23.102 değişmemiş kararın P21 ile tam eşitliği doğrulandı. Değişen 17 kararda mevcut P166 kabulünü, diğerlerinde mevcut P21 kabulünü kullanma hesabı:

| Kaynak referansıyla uyum | P21 | Çalışmış P166 | Yalnız kayıtlardan kapsam ayrımı hesabı |
|---|---:|---:|---:|
| Doğru seçim | 21.073 | 21.076 | 21.076 |
| Doğru kabul | 19.295 | 19.290 | **19.296** |
| Uyuşmayan kabul | 174 | 174 | 174 |
| Belirsiz kabul | 3 | 3 | 3 |
| Toplam kabul | 19.472 | 19.467 | 19.473 |

Altı kayıp geri gelir. İki radikal doğru seçilip kabul edilmeyi sürdürür. 59 ADJ ve 45 NOUN kontrolünün tek tek yolları ve kabul bayrakları korunur; kabul sayıları 58/59 ve 45/45'tir. Referans uyumlu iki çekirdek kabulünün kaybı ve toplam yedi seçim uyuşmazlığı sürer. Net doğru kabul P21'e göre +1 görünür; bu **yeni koşu sonucu veya bağımsız başarı iddiası değildir**.

Bu hesap altı kayıt kimliğine özel istisna değildir: bütün DEV için tek koşul, A3 puanının değişip değişmediğidir. Doğruluk etiketi yönlendirme girdisi olarak kullanılmadı, yalnız sonuçları sayarken kullanıldı.

## Sözleşmeye uygun küçük uygulama taslağı

- Ayrı, P166 A3 kimliğine bağlı bir **bileşik A2**; kimliği P21 kapısını, yeni P166 kapısını ve yönlendirme sürümünü içersin. Eski A2'yi farklı A3'e doğrudan bağlamayı reddeden denetim korunmalı.
- Değişmeme bilgisi çalışma zamanında puanlayıcı/uyarlayıcıdan gelsin. Sadece kazanan yolun aynı olması yetmez: aday anahtarları, total/local/context vektörleri, karar kanıtları ve güvenlik girdileri de aynı olmalı. Dosyadaki `score_changed` bayrağı bu incelemede kullanıldı; çalışma zamanı bunu kayıt kimliklerinden veya etiketlerden okumamalı.
- Değişmiş puanlara eski P21 A2'si uygulanmasın; bu dalda modele özel eğitilmiş P166 kapısı kalsın. A2 yalnız kabul/red versin, seçilen fiziksel yolu değiştirmesin. Yeni A2 reddedince başka yola dönme kuralı eklenmesin.
- Bileşik kabul politikası CALIB'de denetlenmeden üretime alınmasın. Mevcut 4 fit/4 threshold değişimi ve şüpheli etiketler dar dalın güvenilirliği için yeterli kanıt değildir.

Bu taslak P21 kaynaklarını, `a23/runtime.py` sözleşmesini veya mevcut model kimliklerini değiştirmez. Bu turda yeni A2 kodu/kimliği, eğitim, pilot veya BASLAT hazırlanmadı.

## İsim karşı örnekleri: 15 kayıt

Yedi DEV seçim kaybı ile sekiz CALIB değişimi tam cümle ve puanlarıyla `noun-review.json` içindedir. Hükümler ajan incelemesidir; kaynak etiketleri aynen kalır ve `eligible_for_training=false` korunur.

| Okuma | Örnekler | Sonuç |
|---|---|---|
| NOUN güçlü biçimde destekleniyor | rulo şeklinde; tilki ... gibi hayvanlar; vokal yaptığı; telif kapsamında; kupon ödemeli | Yerel ADJ üstünlüğü isim bağlamını bastırmamalı. |
| NOUN destekleniyor, kaynak ADJ şüpheli | sari giyen | CALIB fit'teki tek kaynak uyumlu değişim temiz pozitif değildir; bağlamdaki ismi ADJ yapıyor. |
| ADJ destekleniyor, kaynak NOUN şüpheli | haklarına vakıf; Patron ceberut, ters...; lirik fok destanı | Referans uyuşmazlıkları otomatik gerçek seçici kaybı değildir. |
| Sözleşme/okuma ayrımı kesin değil | çekirdek değerler ×2; konserve mantar ×2; asalak gibi; hasıl olur | Topluca yeniden etiketlenmedi veya başarı/kayıp sayıları değiştirilmedi. |

"Sonraki sözcük isimse ADJ yap", "virgül varsa NOUN yap" veya "gibi varsa değişimi engelle" tek başına sağlam bir çözüm değil. Ceberut nitelik sıralamasında virgülle geliyor; adlar da başka adları niteliyor. Sözcük türü ile cümlede niteleme görevi ayrılmalı. Bu birkaç bağlamdan evrensel yasak listesi çıkarılmadı.

## Bağlamı biraz azaltmak neden tek başına yetmez?

Mevcut toplamı `yerel + α × bağlam` diye düşünürsek kayıtlı iki adayın eşitlik noktası doğrudan hesaplanabilir; yeni puanlayıcı çalıştırılmasına gerek yoktur:

- İki radikal örneğini birlikte ADJ yapmak için **α < 0,642977** gerekir.
- Vokal yaptığı örneğinde NOUN'u korumak için **α > 0,876056** gerekir.
- Tilki ve rulo için NOUN sınırları sırasıyla yaklaşık 0,400929 ve 0,127840'tır.

İlk iki koşul aynı sabit katsayıyla sağlanamaz. Bu, her bağlamlı modelin imkânsız olduğunu değil, bu örneklerde **tek ortak bağlam katsayısının yeterli olmadığını** gösterir. Eşitlikteki bağlayıcı sıralama bu ayrık sınırları uzlaştıramaz. Katsayı veya marj bu DEV örneklerine göre seçilmedi.

Öncelik: A2'nin değişmeyen kararları bozmasını ayırmak somut ve küçük adımdır. A3 için isim/sıfat bağlamını ayıran ek kanıt gerekiyor; sözcük istisnası veya başka tek eşik hazır düzeltme olarak önerilmedi. P166 kuralı üretime taşınmadı.

## Bütünlük

14 koşu çıktısı, 179 sabit kaynak, önceki inceleme makbuzu ve P21'in 166 kilitli dosyası doğrulanır. `A2-losses.json`, `noun-review.json`, `coefficient-limits.json`, `summary.json`, `receipt.json` ayrıntıları ve dosya hash'lerini tutar. `review.py` yalnız JSON/gzip kayıtlarını okur ve aritmetik yapar; model, aday motoru, eğitim veya kapalı TEST yüklemez.
