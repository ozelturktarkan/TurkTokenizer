# P157 — Yalın kök türünü ekli adaya aktarma pilotu

R1 paketi hazır; düzeltilmiş deney henüz çalıştırılmadı. Proje kökündeki `BASLAT.cmd` bu paketi başlatır. P21 ve geçmiş deney dosyaları korunur. Önceki kök başlatıcı `previous-root-BASLAT-P153.cmd` olarak saklandı.

27 Kasım 2026 R1 düzeltmesi: ilk kullanıcı koşusu yaklaşık 15 saniyede, eğitimden önce veri denetiminde durdu. P21 önbelleği, örtüşme nedeniyle hariç tutulan 14 kaydı `inner_group=-1` ile saklıyor; ilk yükleyici bunları belge grubuyla yanlış karşılaştırıyordu. R1 bu kayıtların mevcut engel listesinde olduğunu doğrulayıp hem fit hem tanı örnek havuzundan çıkarır; beklenmeyen grup uyuşmazlığında yine durur. Dışlanan kayıtlar split-audit içinde listelenir. Model, etiket, belge planı, bütçe ve A2 tarifi değişmedi. Başarısız koşu runs/20261127T043049306993Z altında, ilk kaynaklar/makbuz ve özetler revisions/r0-before-excluded-row-fix altında korunur. R1 deney koşusu henüz başlatılmadı; BASLAT.cmd yeniden çalıştırılabilir, --force gerekmez.

## Yeni görev ve etiket sınırı

Bu, P153 sinir ağı eğitimini tekrarlamak değildir. Yeni ve açıkça sürümlenmiş yardımcı görev: mevcut P21 TRAIN referansındaki **yalın** `[kök,NOUN,[],NOUN]` / `[kök,PROPN,[],PROPN]` çiftinden kök türünü öğrenmek. Eğitim etiketi eski `gold_key` içindeki root POS'tur; karşı aday da donmuş aday listesinde bulunmalıdır. `EXACT_WORD`, kaynak ham sözcük eşliği, `quality_status=ORIGINAL` ve kaynak gold/original_gold/p12_gold eşitliği aranır. Hiçbir referans değiştirilmez. Bu filtre kaynak geçmişini doğrular; dilsel doğruluk garantisi vermez. P156'daki 739 PROPN referansı temiz altın veri değildir.

P154–P156 ajan inceleme hükümleri eğitim etiketine dönüştürülmez. İncelenen örnekler yalnız tanı listesi oluşturur; **onların belgelerinin tamamı yeni başlık eğitiminden çıkarılır**. Böylece Fatih/Doğan gibi incelenen yalın adlar da kontrol olarak kalır. Doğal TRAIN havuzundaki diğer kayıtlar kendi eski etiketleriyle kullanılır; açık ajan taslakları insan altını diye sunulmaz.

## Küçük model ve aktarım

Tek CPU lojistik başlık; en fazla 512 PROPN + 512 NOUN, belge/sınıf başına 16 ve belge/kök/sınıf başına 4 kayıt. Sabit tohum 157; puana veya DEV sonucuna göre örnek madenciliği yok. İki sınıf eşit, her sınıf içindeki belgeler eşit toplam ağırlık alır. En az sekiz pozitif eğitim belgesi gerekir; yetersiz destek varsa eğitim büyütülmez. En fazla 64 L-BFGS-B iterasyonu, L2=0.02; arama veya tekrar yok.

Özellikler: kök yazımı ve 2–4 harf parçaları, hedefin harf biçimi/başlangıç konumu, iki sol/sağ komşu sözcük ve harf biçimi. Hedefin ekli yüzey yazımı, adayın POS etiketi, son türü ve ek etiketleri başlığa girdi değildir. Yalın görevdeki son tür farkını kestirme olarak öğrenemez. Yeni başlık tam zinciri öğreniyor iddiası yoktur; kök türü kanıtı, **tam zincir eşliği korunarak** taşınır. Tam cümle yerine sabit yerel pencere bu ucuz pilotun bilinçli sınırıdır.

Üretilecek A3 yalnız mevcut ve boş olmayan olay zincirinde kök, **bütün sıralı ek/geçiş listesi** ve son tür eşitse NOUN–PROPN çiftini etkiler. Eski genel kazanan bu çiftin içinde ve çift dışındaki adayların kesin olarak üstünde olmalıdır. Kök türü puan farkına en fazla ±1 eklenir (`tanh(logit/2)`). Çiftin tepe puanı sabit tutulur; dış adaylar, yerel puan ve aday anahtarları korunur. Başka kök/yol kazanan Denizli/Kuralı zorla çift içine alınmaz. Sınır dışı birim aynen P21 puanlarıyla paydada kalır.

## Belge ve içerik ayrımı

Yeni başlığın fit havuzu eski inner_group=0'dır; P155/P156 tanı belgeleri bütünüyle çıkarılır. Eski inner_group=1 ve ayrılan tanı belgeleri yalnız yardımcı değerlendirmedir. Selanikli'nin 3.93 belgesindeki yalın Selanik örnekleri de eğitim dışıdır. Mevcut A2 CALIB fit/threshold belgeleri ve DEV bu iki rolden ayrıca ayrıdır.

Beş rolün tam P21 gözlenen bağlam imzaları karşılaştırılır; ortak içerik tüm rollerden çıkarılır. Eski dış/cross-inner engel listeleri de uygulanır. Yakın anlamlı yeniden yazımları kapsayan bağımsız içerik denetimi yapıldığı iddia edilmez. P21 eski TRAIN'i daha önce gördü; ayrım yalnız yeni başlık içindir. Bütün ölçümler yeniden kullanılan geliştirme/regresyon sonuçlarıdır. Kapalı TEST ve 84 metin açılmaz.

## Ölçüm ve A2

1. Yalın görev: ayrı belgelerde en fazla 128'er sınıf örneği; görülen/görülmeyen kök ve sınıf bazında sayılar. Sınıf dengeli alt kümeden doğal kapsam/başarı oranı çıkarılmaz.
2. Ekli aktarım: Selanikli, P155 karşı örnekleri, P156 şüpheli referansları; her biri ayrı açıklamalı. Şüpheli referansa yaklaşmak temiz kazanç sayılmaz. Görülen kökün eğitim belge desteği kaydedilir.
3. Sabit modelin sıfır aktarım/kök bileşeni/bağlam bileşeni/tam katkı karşılaştırmaları. Aynı ağırlıkların parçaları kapatılır; bu ayrı eğitilmiş modellerin karşılaştırması değildir. Bunlar puan/seçim tanısıdır, kendi A2'leri veya kabul iddiaları yoktur. En iyi kol sonradan seçilmez.
4. Asıl tam katkılı A3 için mevcut 24 fit/17 threshold CALIB belge düzeninde **yeni modele bağlı A2**. Eski sabit fit/eşik tarifi, gevşetme yok. Bütün mevcut DEV birimleri üzerinden P21/P157 seçim, doğru kabul, yanlış kabul, belirsiz kabul, eski doğru kabul kaybı ve A3 aynıyken A2 kaynaklı kayıp raporu.

Mevcut full-frequencies yalnız eski A2 tarifinde kullanılır; yeni başlığa/aktarıma verilmez. A2 CALIB/DEV ile ayrı TRAIN kaynaklıdır; TRAIN tanılarına bağımsız A2 başarısı yakıştırılmaz. Eşik bulunamazsa kabul yoktur. Risk puanı kalibre olasılık veya nüfus doğruluğu garantisi değildir.

## Çalıştırma ve dosyalar

Yerel P145 Python/numpy ortamı ve mevcut scipy kullanılır. Torch/GPU başlatılmaz; indirme/API yok. Toplam süre üst sınırı **900 saniye**; A2 ve DEV dahil, süre aşımında tek işçi durur, kayıtlar korunur. Tahmini süreye yeni ölçüm yapılmadı; önceki P153 toplam yaklaşık 314 saniyeydi, bu pilotun süresi kendi sonucundan okunmalıdır. Tamamlanmış aynı paket ikinci kez çalıştırılmaz; açık `--force` yeni koşu açar.

`GUNLUK.log`, `status.json`, `result.json`, `SONUC.md` hazırdır. Çalışırken ayrıntılı `runs/<UTC>/run.log`, `steps.jsonl`, `split-audit.json`, örnek listeleri, `fit.json`, `model.json`, `admission-model.json`, `transfer-probes.json`, `heldout-bare-diagnostic.json`, `score-only-ablations.json`, `comparison.json`, `calibration-support.json`, `checks.json` ve `receipt.json` üretilir. Kayıtlarda UTC kullanılır. Eski koşular silinmez. `LATEST_RUN.txt` ve `LATEST_COMPLETE.txt` ilgili koşuyu gösterir.

Hazırlıkta yalnız AST, saf özellik/yol/raporlama sözleşmeleri, dosya şemaları ve kaynak/P21 hash doğrulamaları çalıştırılır. Deneyin veri seçimi, model eğitimi, A2 fit, tahmin ve canlı runtime kontrolleri kullanıcı koşusundadır. `run.py --check` deney başlatmaz. Sonuç otomatik olarak kararlı seçime geçirilmez.
