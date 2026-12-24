# P167 — Değişmeyen A3 kararlarında P21 kapısını koruma

Hazır; pilot henüz çalıştırılmadı. Bu klasördeki `BASLAT.cmd` veya proje kökündeki `BASLAT-P167.cmd` ile kullanıcı başlatır. Kök eski `BASLAT.cmd` önceki makbuzlarda sabittir ve P162'ye gider; P167 için onu kullanma.

## Tek değişiklik: A2 yönlendirmesi

P166 A3 aynen kullanılır; model kimliği ve bütün puanları değişmez. Değişmeyen dalda donmuş P21 kapısı, değişen dalda aynı A3 için P166 koşusunda zaten eğitilmiş A2 kullanılır. P166 A2 katsayıları/eşiği veya P21 kapısı yeniden eğitilmez ve değiştirilmez. Bileşik A2'nin ayrı `P167:` kimliği iki kapı kimliğini, A1/A3 sözleşmelerini ve yönlendirme kodunu bağlar. Eski kapıyı farklı A3'e doğrudan takmayı engelleyen sözleşme korunur.

`a23/model_p167.py` kararlı girişten ayrı bir çalışma zamanı bileşenidir. Normal kullanımda puanlayıcı mevcut kanonik adaylar için P21 ve P166 vektörlerini üretir. Bütün total/local/context vektörleri eşitse **tam karar nesnesinin de** aynı olduğu denetlenir. Kazanan yolun tek başına aynı olması yeterli değildir. Karar ile aday/puan kanıtı işlem içindeki kayıtla bağlanır; kapı eksik kanıtı, başka sözcüğe taşınmış kanıtı veya sonradan değiştirilmiş kararı reddeder. Bu, dışarıdan verilen bir boolean bayrağa güvenen yönlendirme değildir. Çalışma zamanı kayıt kimliği, referans etiketi veya başarı sonucunu girdi olarak kullanmaz.

A2 yalnız kabul/red verir. Değişmiş dal reddedildiğinde P21 yoluna dönülmez; seçilen fiziksel yol değiştirilmez. Eksik aday, kodlanamama, isim güvenliği ve diğer ortak güvenlik retleri korunur. P21 dosyaları ve `a23/runtime.py` değiştirilmez.

## En düşük maliyetle ölçüm

- CPU; yeni A3/A2 eğitimi, GPU, indirme, API veya eşik taraması yok. Yapay süre sınırı yok.
- Sabit P166 koşusu `20261127T205207689332Z` kullanılır. 27.336 CALIB ve 23.119 DEV önerisi, mevcut model kapıları ve belge ayrımı hash denetiminden geçer. CALIB fit/threshold bölümleri ayrı raporlanır; yeni seçim/öğrenme yapılmaz. P166'nın tam bağlam ayrım denetimi, aynı metinler ve hash'lerle korunur.
- Önbellekte tam puan vektörü olan satırlarda bu vektörler, sabit P166 dönüşümü ve kararlar birlikte denetlenir. Diğer satırlarda sabit kuralın gerekli önkoşullarının bulunmadığı ve karar/güvenlik girdilerinin tam eşitliği doğrulanır. Dosyadaki `score_changed` bayrağı yönlendirmeyi belirlemez; ancak bağımsız kanıt üretildikten sonra tutarlılık için karşılaştırılır.
- 104 kontrol, iki radikal, altı A2 kaybı ve P166 puan dökümündeki diğer örnekler gerçek yerel adaylarla yeniden puanlanır. Canlı çalışma zamanı kapısının kararı ile önbellekten doğrulanmış karar aynı olmalıdır. Aynı A3 kimliğine rağmen puan/yol sapması varsa koşu hata verir.
- Bütün CALIB ve DEV birimleri gerçek bileşik A2'den geçirilir. Bu, önceki kayıt aritmetiğinin tekrarıyla sınırlı değildir. DEV'de ayrıca yeni kapı çağrıları, önceki sabit yönlendirme hesabıyla tek tek karşılaştırılır. Eski eşiklere elle dönme veya DEV'e göre katsayı seçme yoktur.
- Doğru seçim, doğru kabul, uyuşmayan/belirsiz kabul, kaybedilen doğru kabul ve ek yanlış kabul ayrı sayılır. 59 ADJ/45 NOUN kontrolünün yalnız toplamları değil, tek tek yolları ve kabul bayrakları korunmalıdır. İki radikal seçilip kabul edilmeli; altı A2 kaybı ayrı grupta görünmelidir. Referans şüpheleri ve kapsam dışındaki YAKIN/Sevgili de korunur.
- Yanlış A2 bağlama reddi, canlı/önbellek karar eşitliği ve URL/e-posta/yeni satır dahil kayıpsız geri dönüş kontrolleri bulunur.

Önceki kayıt hesabı 19.296 kaynak uyumlu doğru kabul, 174 uyuşmayan kabul öngörüyordu. Bu sayı yeni pilotun sonucu diye yazılmaz; çalışınca gerçek kapı sonuçları raporlanır. A3 değişmediği için yedi kayıtlı seçim kaybı ve iki çekirdek kabul kaybının sürmesi beklenir. P167 isim seçimi hatalarını çözmüş sayılmaz.

## Çıktılar ve sınırlar

`status.json`, `GUNLUK.log`, `LATEST_RUN.txt`, koşunun `run.log` dosyası ilerlemeyi tutar. `SONUC.md` ve `result.json` P21/P166/P167 karşılaştırmasını verir. `controls.json` 104 kontrol, iki hedef ve altı kabul kaybını içerir. `calib-comparison.json`, `dev-comparison.json`, sıkıştırılmış kabul kayıtları ve `calibration-support.json` tüm sonucu ve dar dalın desteğini saklar. `live-proof-checks.json` canlı doğrulama, `admission-routing.json` bileşik A2 kimliği, `P166-to-P167-acceptance-changes.json` değişen kabuller, `cost.json`, `split-audit.json` ve `receipt.json` maliyet/ayrım/hash kaydıdır.

Durum dosyası Windows paylaşım hatalarında mevcut dayanıklı yazıcıyla güncellenir; durum ekranı yazımı hesaplanan sonucu geçersiz saymaz. Aynı anda ikinci koşu ve tamamlanmış koşunun otomatik tekrarı engellenir. Kesinti sonrası kalan RUNNING.lock, çalışan süreç kontrol edilmeden silinmemelidir.

`COMPLETE` teknik tamamlanmadır; kalan gerilemeler raporlanır, otomatik terfi yoktur. P166'nın değişmiş CALIB dalı yalnız 4 fit/4 threshold örneği içeriyor ve referans sorunları var. Politika denetimi bu dal için bağımsız güvenilirlik veya genel doğruluk kanıtı değildir. Kaynak etiketleri değiştirilmez; ajan incelemeleri eğitime aktarılmaz; kapalı TEST ve 84 metin açılmaz.

`BASLAT-P167.cmd --check` yalnız AST/hash ve yapay yönlendirme/kanıt kontrolleridir; model, korpus veya A2 eğitimi çalıştırmaz. Hazırlıkta bu kontrol yapılır; asıl pilotu kullanıcı başlatır.
