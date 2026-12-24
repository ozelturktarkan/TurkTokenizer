# P162-R2 — Kullanıcı isteğiyle süre ve epoch bütçeleri kaldırıldı

Kullanıcı eğitimi kendi RTX4070 bilgisayarında elle başlatıyor. Kredi tasarrufu, ajan oturumunda deney çalıştırıp izlememek anlamında; yerel eğitimi600/1200saniyeyle kesmek istenmiyor. R2 bu açık talimatı uygular ve önceki README/R1’deki süre/epoch bütçelerini geçersiz kılar.

- Eğitim600sn ve toplam1200sn kesicileri tamamen kaldırıldı.
- Profil tahmininden epoch sayısı türetme ve en az10epoch sığma koşulu kaldırıldı.
- Yapay40epoch üst sınırı da yok. Yeni best geldikçe sayaç0/9olur ve eğitim devam eder.
- Normal duruş:9ardışık epoch yeni best yoksa best; kayıp oranı>1,5 üçardışık epoch ise güvenli best. Gerçek hata ve kullanıcının elle durdurması ayrı durumlardır.
- GPU4GiB bellek sınırı, sayıların sonlu olması, belge ayrımı, kaynak/P21kilidi ve A2bağlama kontrolleri korunur. Bellek sınırı artık MEMORY_LIMIT adıyla açıkça raporlanır; zaman bütçesi değildir.

Son R1koşusu `runs/20261127T155648766702Z`: tensör eşitliği geçti;2227aday oluşumunda4462küçük tensör çağrısı10toplu çağrıya indi. Muhafazakâr epoch tahmini820,534sn’den86,755sn’ye düştü. Ancak600sn bütçesi6epoch hesapladığı, eski koşul10istediği için asıl eğitim yine başlamadı. Bu tahminler gerçek tam epoch ölçümü değildir. Tepeprofil belleği60,81/106MiB. R0/R1koşularında kayıtlı eğitim checkpoint’i yok.

R2sekizprofiladımını ve collatekarşılaştırmasını tekrar çalıştırmaz. `profile-reference.json` öncekiR1’in18dosyasını, model/packingkaynaklarını ve makbuzunu sabitler; ölçüm yalnız bilgi için yeniden kullanılır. cost.json`reused_from`ve`profile_steps_this_run:0`alanlarını taşır, eğitim iznini veya duruşunu belirlemez. Gerçek epoch süreleri epochs.json’da, koşunun GPUtepe değeri sonuçta oluşur.

4081TRAIN/477doğrulama veID sözlüğü aynıkalır. Veri yeniden kullanma denetimi eski configile yeni configarasında yalnız kullanıcı tarafından istenen dört değişikliğe izin verir: wall_seconds=null,training_seconds_limit=null,max_epochs=null,profile_steps=0. Model, tohum, optimizer, batch, adaylar, etiketler, belge ayrımı ve9/3kuralları değişmez.

R1kaynak/config/makbuz/durumları`revisions/r1-before-time-limit-removal`altında korundu. P21veeski koşular değiştirilmedi. Hazırlıkta yalnız AST,saf sayaç/veri/IOvehash kontrolleri çalıştırılır. Kullanıcı kökBASLAT.cmdile başlatır; ajan eğitimi başlatmaz veya izlemez. Başarıyla bitince modele özel A2veDEVregresyonu tamamlanır; otomatik terfi yok.
