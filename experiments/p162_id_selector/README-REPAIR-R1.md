# P162-R1 — Toplu tensör hazırlama ve aynı ID verisini kullanma

27 Kasım kullanıcı koşusu `runs/20261127T154252825920Z` COST_LIMIT ile durdu. Sekiz profil adımı tamamlandı; asıl eğitim, best/epoch seçimi, A2 ve DEV başlamadı. Checkpoint yok. Bu sonuç model başarısı hakkında kanıt değildir.

Ölçüm: 285.353 parametre; 4.081 TRAIN/206 belge, 477 doğrulama/48 belge. Profil GPU tepe 60,81 MiB ayrılmış /106 MiB rezerve. Ağır profil örneklerinden bütün epoch’a uygulanan muhafazakâr süre tahmini820,534sn (13,68dk); eğitim bütçesi600sn, en az10epoch koşulu nedeniyle planlanan epoch0. Bu bir tam epoch süre ölçümü değildir.

R0 `collate`, her aday zinciri için ayrı GPU tensörleri oluşturup GPU üzerinde pad ediyordu. R1 önce CPU listelerinde iki tam matrisi hazırlar ve10toplu tensör oluşturur. R0’da N aday oluşumu için2N+8tensör oluşturma çağrısı vardı. Aday sırası/tekrarı, padding, bütün kök/işlev/tür ID’leri, zincirler, hedef, mimari, kayıp, optimizer, tohum, batch8, veri bölmeleri ve9/3kuralları değişmez. `ContextSelector` sınıfının AST’si arşivle birebir denetlenir. Bu düzenleme hız kazancı beklentisidir; henüz yeni GPU ölçümü yapılmadı.

Orijinal veri hazırlama kodu kaynak seçimi ve belge ayrımını yeniden denetler. Önceki ID veri dosyaları kaynak kayıtlarıyla karşılaştırılıp aynen yeni koşuya kopyalanır. ID üretimi ve tüm TRAIN bağlamlarını tekrar analiz etme aşaması atlanır; model sıfırdan, aynı tohumla eğitilecek çünkü önceki koşuda kaydedilmiş eğitim modeli yoktur. `reuse-plan.json`16ebeveyn dosyasını ve önceki hazırlık/config özetini sabitler. Ebeveyn koşusu yazılmaz.

Kullanıcı koşusunda önce eski ve yeni collate çıktıları ağır bir TRAIN batch’i için tensör düzeyinde bit bit karşılaştırılır (`packing-parity.json`), sonra8adımlık yeni profil yapılır. Eski süre yeni hız diye sunulmaz; 600sn eğitim /1200sn toplam /4GiB sınırları gevşetilmez. Profil yine sığmazsa actual training başlamaz. Beklenen COST_LIMIT artık traceback/işçi hatası yerine ayrı bütçe duruşu olarak raporlanır; gerçek hatalar hâlâ FAILED olur.

R0 değiştirilen kaynaklar, makbuz, durum ve sonuçları `revisions/r0-before-bulk-packing/` içinde saklandı. Yeni kaynaklar yeni hazırlık makbuzuna bağlı. P21 kilidi, model kaynakları, eski etiketler ve fiziksel ID’ler korunur. `BASLAT.cmd --check` yalnız AST/saf sözleşme/hash denetimidir; Torch veya deney çalıştırmaz.

Kullanıcı kök `BASLAT.cmd` dosyasını normal çift tıkla çalıştırır. Bitince “P162-R1 bitti” diyebilir. Yeni koşunun cost.json, packing-parity.json, epochs.json, training-result.json ve SONUC.md dosyaları okunur; otomatik yeniden eğitim yapılmaz.
