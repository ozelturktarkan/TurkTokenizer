# P166 — İki adaylı ADJ–NOUN çatışmasının dar pilotu

Hazırlandı; deney henüz çalıştırılmadı. Kullanıcı bu klasördeki `BASLAT.cmd` veya proje kökündeki `BASLAT-P166.cmd` dosyasını çalıştırır. Kök `BASLAT.cmd` önceki makbuzlarda sabittir ve P162'ye yönelmeye devam eder; P166 için onu kullanma.

## Sabit kural

P21'in mevcut adayları ve puanları temel alınır. Aşağıdaki koşulların hepsi varsa ayrı A3 bileşeni iki adayın toplam puanları yerine yerel puanlarını kullanır; bağlam katkısı sıfır yazılır:

1. Tam iki benzersiz kanonik aday vardır: `[kök, ADJ, [], ADJ]` ve `[aynı kök, NOUN, [], NOUN]`.
2. P21 toplam puanı NOUN'u kesin olarak üstün tutar.
3. P21 yerel puanı ADJ'yi kesin olarak üstün tutar.

Diğer bütün durumda P21 puan vektörleri aynı kalır. Eşitlik, farklı kök, ekli/türemiş yol, ADJ sonucu veren başka kök türü ve üçüncü aday kapsam dışıdır. Kural sözcük beyaz listesi, cümle/kayıt kimliği veya referans etiketi kullanmaz. P162/P165 nöral puanları bu pilotta kullanılmaz. Yeni aday, fiziksel yol veya ID üretilmez; P21'e ait kaynak/model/temsil/sözlük/kapı değiştirilmez.

Bu, iki radikal geliştirme hatasından türetilmiş bir hipotezdir. Bağlamın doğru biçimde yerel önceliği düzelttiği başka durumlarda zarar verebilir. Kuralın yalnız radikal sözcüğünde çalıştığı varsayılmaz; tüm mevcut CALIB/DEV içindeki tetiklenmeler raporlanır. YAKIN ve Sevgili hedefleri çok adaylı olduklarından müdahale kapsamı dışındadır; tam aday puanları bu koşuda destek kaydına yazılır.

## Yeni A2 ve ölçüm

- Tek A3 kuralı, tek yeni A2. Nöral eğitim, model indirme, API, GPU kullanımı, varyant veya eşik taraması yoktur. CPU kullanılır. İlk sekize kadar yeniden puanlamanın maliyeti gözlem olarak kaydedilir; yapay süre bütçesiyle durdurulmaz.
- P162'nin mevcut belge ayrımı ve bloke edilmiş tam bağlam imzaları korunur. CALIB: 27.336 birim, 24 fit ve 17 threshold belgesi. DEV: 23.119 birim, 36 değerlendirme belgesi. Belge ve tam bağlam örtüşmesi yeniden denetlenir; yakın kopya garantisi verilmez.
- A2'nin mevcut sabit `train_fixed` yöntemi yalnız CALIB'de kullanılır: baseline + anchored_evidence, sabit düzenleme katsayıları ve mevcut threshold seçme yöntemi. DEV, hedefler veya kontrol hükümleri A2 eğitimine/eşik seçimine girmez. Kaynak etiketleri değiştirilmez. Kuralın değiştirdiği CALIB altkümesinin örnek/belge/doğru/uyuşmayan/belirsiz desteği ayrıca raporlanır; genel A2 uyumu bu dar altkümenin yeterli kanıtı sayılmaz.
- 59 ADJ ve 45 NOUN kontrolü için seçim ve kabul ayrı sayılır. Her kontrolün P21 ve P166 yolu, kabul kararı, kapı gerekçesi ve skoru kaydedilir. 59 doğru seçim eskiden 58 doğru kabul içeriyordu; bu fark gizlenmez. A2 puanları değişmeyen bir A3 yolunun kabulünü de değiştirebilir.
- İki radikal hedefi, iki kapsam dışı hedef ve önceki karşı örnekler ayrı gruplardır. Karşı örneklerdeki şüpheli kaynak etiketleri insan altın standardı veya eğitim etiketi yapılmaz.
- Tam DEV'de seçim kazancı/kaybı, doğru kabul kaybı/kazancı, ek/kaldırılan yanlış kabul, belirsiz kabul, değişen yollar ve belge dökümü raporlanır. A1'de erişilemeyen doğru referanslar seçici kaybı sayılmaz. Kaynak uyumu gerçek doğrulukla eşitlenmez.
- Yeni kapı yeni A3 ve A1 kimliğine bağlanır; eski P21 A2'sinin bu A3'e takılması reddedilmelidir. Değişen puanlar ve tüm kontrollere gerçek P21 yeniden puanlama eşitliği uygulanır. Diğer kayıtlarda kuralın zorunlu önkoşulları yoksa sabit P21 kararı yeniden kullanılarak maliyet azaltılır. Tam DEV kabul değerlendirmesi yine yeni A2 ile yapılır.

## Çıktılar

`LATEST_RUN.txt` koşu klasörünü gösterir. `status.json` aşama/durum/süreyi, `GUNLUK.log` olayları, koşunun `run.log` dosyası ayrıntıları tutar. Windows durum dosyası paylaşım hatalarında benzersiz geçici dosya ve sınırlı tekrar kullanan mevcut yazıcı kullanılır; durum ekranı yazılamadı diye hesaplanan sonuç geçersiz sayılmaz.

`SONUC.md` ve `result.json` özetleri verir. Koşu klasöründeki `controls.json` 2/59/45 kontrolünü ve karşı örnekleri; `comparison.json` tüm değişiklikleri; `dev-score-ledger.json` yeniden puanlanan adayların tam vektörlerini; `calibration-support.json` A2 desteğini; `admission-model.json` yeni kapıyı; `split-audit.json`, `cost.json` ve `receipt.json` ayrım/maliyet/hash kayıtlarını içerir. Tam CALIB/DEV önerileri ve DEV kabul kararları sıkıştırılmış olarak saklanır.

`COMPLETE` yalnız koşunun tamamlandığını belirtir. Gerilemeler sonuçta açıkça işaretlenir; koşu bunları hata diye gizleyip raporu kesmez. Kontrol/altyapı ihlali `FAILED` olur. Hiçbir sonuç kararlı sürüme otomatik geçmez. Tamamlanmış koşu yeniden başlatılmaz. Olağandışı kesinti sonrası kalan `RUNNING.lock` ikinci koşuyu engeller; çalışan süreç kontrol edilmeden silinmemelidir.

Hazırlık kontrolü: `python -B experiments/p166_pair_local/run.py --check`. Yalnız sözdizimi, dosya hash'leri, kontrol listesi boyutları ve yapay puan/kural sözleşmelerini denetler; model yüklemez, korpus puanlamaz ve A2 eğitmez. Asıl pilot kullanıcı tarafından başlatılır.

P21'in 166 dosyalı kilidi, eski başlatıcı ve P165 sonuçları korunur. Kapalı TEST veya 84 metin açılmaz. Bu ölçüm tekrar kullanılan geliştirme verisidir; bağımsız başarı iddiası yoktur.
