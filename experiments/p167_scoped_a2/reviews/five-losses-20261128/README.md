# P167 — Beş kalan kabul kaybının bağlam incelemesi

**Ajan incelemesinin sonucu: 1 açık seçici hatası (tilki), 1 güçlü referans şüphesi (lirik), 3 kesinleştirilemeyen kayıt (çekirdek ×2, hasıl).** Bu sınıflama bağımsız insan altın standardı değildir. Kaynak etiketleri, önceki sonuç sayıları, model ve eşikler değişmedi; hiçbir kayıt eğitim etiketi yapılmadı.

## Kayıt bazında karar

| Kayıt | Tam bağlamdaki kullanım | İnceleme | Sonuç |
|---|---|---|---|
| DEV 3.58.5:4 | Ve bu çekirdek değerler, insanların beğendiği bir kişilik olarak sunulurlar. | Kök türü / niteleme geleneği belirsiz | Kaynak NOUN'u yanlış ilan etmek için yeterli kanıt yok; yeni ADJ seçimini de kesin kazanım sayma. |
| DEV 3.58.13:16 | Milligan'a göre Beckham, markasını iyi yöneterek, çekirdek değerlerini iyi yayarak ve denetleyerek kendi raf ömrünü uzatmış. | Aynı belgedeki aynı terim, aynı belirsizlik | Önceki kayıtla iki bağımsız dilsel kanıt değildir. İki kaynak uyumlu kabul kaybı raporda korunur. |
| CALIB fit 3.1.14:4 | Süreyya Berfe'nin lirik fok destanı bu dizelerle başlıyor. | ADJ okuması güçlü; kaynak NOUN şüpheli | Lirik, destanın niteliğini belirtiyor. A3'ün ADJ seçimini güvenilir bir yanlış örnek gibi eğitime taşımamak gerekir. Etiket otomatik düzeltilmedi. |
| CALIB threshold 3.37.73:20 | ... yengeç, tilki, kurt ve kuş gibi hayvanlara yem olmadan ... | NOUN okuması açık | Tilki, hayvan listesinde bir hayvanı adlandırıyor. P21'in NOUN yolunu ADJ'ye çevirme bu incelemedeki en temiz gerçek seçici hatasıdır. |
| CALIB threshold 3.340.22:12 | Bölgeye yerli yabancı sermaye getirilirse maksat hasıl olur. | Birleşik yüklemde tür ayrımı belirsiz | Hasıl olur birlikte yüklem kuruyor; yalnız olur komşuluğundan tek başına NOUN/ADJ etiketi çıkarılamaz. Tek mevcut bağlam kaynak veya seçici hatasını kesinleştirmiyor. |

Lirik ve tilki için anlam yorumu tam cümleye dayanır; sözlük veya insan incelemesi varmış gibi sunulmadı. Hasıl'ın referansı sırf tereddüt var diye hatalı sayılmadı.

## Çekirdek için yeni bulunan aynı terim kontrolü

Aynı 3.58 belgesindeki **3.58.4:18**: “Markalar insanların hayranlık duyduğu **çekirdek değerler** üzerine kurulurlar.” Kaynak burada da `[çekirdek,NOUN,[],NOUN]`; fakat P21 ve P167 `[çekirdek,ADJ,[],ADJ]` seçip reddediyor.

Üç eksiz çekirdek kullanımında kaynak **NOUN/NOUN/NOUN** olarak tutarlı. P21 seçimi **ADJ/NOUN/NOUN**, P167 ise **ADJ/ADJ/ADJ**. Sonuncunun üçünde aynı etiketi vermesi tek başına doğru olduğunu kanıtlamaz. Kaynaktaki kök türü ile cümlede niteleme görevinin ayrılması gerekir; “değerleri niteliyor” gözlemi otomatik ADJ etiketi değildir.

Yerel puan üçünde de ADJ'yi **0,466323** destekliyor. P21 bağlamı ilkinde ADJ'yi **0,286762**, diğer ikisinde NOUN'u **1,463082** ve **0,941145** destekliyor. İlk kayıt zaten ADJ olduğundan P166 kuralı onu değiştirmiyor. Diğer iki kayıtta bağlam sıfırlanınca yerel ADJ önceliği kalıyor. Böylece kabul kaybının mekanizması belli, doğru dilsel etiket ise hâlâ belirsiz.

Aynı belgedeki **marka çekirdeğinde** (`3.58.9:6`) ve başka belgedeki **incir çekirdeğini** (`3.240.51:12`) kayıtlarında kaynak ve iki sürüm NOUN yolunda uyuşuyor. Bunlar farklı iyelik/hâl zincirleri taşıyor; eksiz çekirdek değerler için tam zincirli karşı çift veya bağımsız ADJ/NOUN çözümü sayılamaz. İkisi de mevcut A2 tarafından reddedilmiş; ek doğru kabul kazanımı gibi sunulmadı.

## Bölümleme veya aday eksikliği görünmüyor

Beş hedefin hepsi `EXACT_WORD`, `projection_witness=null`, referans adayı erişilebilir ve iki benzersiz kanonik adaylı. İki yol aynı lemma ve boş zincirde yalnız NOUN/ADJ türü açısından ayrılıyor. P12'nin donmuş leksik genişletme tablosunda bu dört köke ait şablon yok. Bu gözlemler, bu beş kayıtta eksik A1 adayı veya kayıtlı hizalama problemi açıklamasını desteklemiyor; semantik referansın insan doğruluğunu kanıtlamıyor.

## A3 müdahalesi ve A2 kabulü ayrı

| Sözcük | P21 NOUN−ADJ toplam farkı | Yerel NOUN−ADJ | Bağlam NOUN−ADJ | Yeni A2 skoru |
|---|---:|---:|---:|---:|
| çekirdek (3.58.5) | 0,996759 | −0,466323 | 1,463082 | 0,028465 |
| çekirdek (3.58.13) | 0,474823 | −0,466323 | 0,941145 | 0,028465 |
| lirik | 0,903148 | −0,339362 | 1,242510 | 0,025779 |
| tilki | 2,147011 | −1,436891 | 3,583901 | 0,056697 |
| hasıl | 0,711679 | −1,139297 | 1,850976 | 0,046775 |

P166/P167 bu beşinde bağlamı sıfırlayıp yereli toplam puan yapıyor; NOUN yerine ADJ seçiliyor. P167 bu nedenle doğru biçimde **değişen puanlar için P166 A2 dalını** kullanıyor. Kapsam yönlendirmesinde yeni bir hata saptanmadı. Yeni A2 eşiği 0,882005; beş yeni skor da bunun çok altında. Bunlar önceki altı kayıptaki küçük puan/eşik farklarından farklıdır.

A2 kabulünü açmak seçilmiş ADJ yolunu NOUN'a geri döndürmez. Beşini birden kabul ettirmek tilki örneğinde yanlış ADJ yolunu da kabul etmek olur. Yüksek eski A2 skoru da tek başına kaynak etiketini doğru ilan ettirmez; lirik bunun neden ayrı incelenmesi gerektiğini gösteriyor. Skorlar kalibre edilmiş semantik doğruluk olasılığı değildir.

## İlerleme sınırı

- En temiz hata odağı **hayvan listesindeki tilki NOUN yolunun yerel ADJ önceliğiyle ezilmesi**. Bu tek örnekten tüm virgüllü dizileri isim sayan bir kural veya tilki sözcüğüne istisna çıkarılmadı.
- **Lirik**, temiz hata/negatif eğitim desteği listesine katılmamalı; referans şüphesi olarak ayrı durmalı. Mevcut CALIB etiketi ve A2 modeli bu turda değiştirilmedi.
- **Çekirdek ×2 ve hasıl**, belirsizlik kuyruğunda kalır. Veriyle doğrulanmamış etiket ya da kelimeye özel puan ayarı yapılmadı. P21'in her kabulünü doğru varsayıp donduran yeni bir kural da bu inceleme sonucu olarak ilan edilmedi.

Arama yalnız mevcut P21 DEV/CALIB kayıtlarında kaynak veya seçilmiş kanonik kökü çekirdek/lirik/tilki/hasıl olan satırlarla sınırlı: 5 DEV ve 3 CALIB kaydı bulundu. Diğer kök yazımları veya tüm alternatif adaylar üzerinden kapsamlı sözlük taraması, TRAIN madenciliği, dış sözlük araştırması veya kapalı TEST incelemesi yapılmadı. Lirik, tilki ve hasıl için bu aramada tek kayıt olması, dilde başka kullanım olmadığı anlamına gelmez.

## Koruma ve kayıtlar

P21'in 166 kilitli dosyası, 213 sabit kaynak ve 13 P167 çıktı hash'i doğrulandı. 59 ADJ ve 45 NOUN kontrolünün tek tek yol/kabul bayrakları korundu. `cases.json` beş kaydı, `support-contexts.json` üç ek bağlamı, `summary.json` kapsamı ve hash'leri, `receipt.json` inceleme dosyalarını saklar. Önceki inceleme/sonuçlar korunur. Yeni deney, model çağrısı, eğitim, eşik değişikliği veya BASLAT yoktur.
