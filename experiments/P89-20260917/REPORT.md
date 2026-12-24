# P89 — İmkansız ek geçişlerini erken eleme

P88 üzerinde mevcut surface::prefix koşulunun gerekli bir alt koşulu kullanıldı. Sabit ek hedef içinde hiç bulunmuyorsa normal prefix eşleşmesi mümkün değildir. Boş ekler, TAM_IMP/COP_PRESENT kök varyantları ve VERB+a/e daralmasının dört ünlü ihtimali korunur. Ayrıntılı gerekçe ve hata kapsamı PROOF.md dosyasında.

Kurallar, adaylar, geçerli çocukların sırası, ziyaret edilen durumlar, arama bütçeleri, search_complete, puanlar, f32, ID ve wire korunur. Yapılmayan apply çağrılarını sayan iş sayaçları azalır; bunlar anlamsal sonuç eşitliği diye sunulmaz. Replay aynıdır. Seçili P21 değiştirilmedi.

## Doğrulama

Eski apply denetimi 2.084 metinde toplam 156,314,168 erken elenen geçişin gerçekten None olduğunu doğruladı. Eski dal Some veya hata döndürse deney duracaktı. Oracle ve üretim kolunun her birinde 86 ham analiz, 288 farklı bütçe analizi, 86 aday grubu ve 32 tam altın analiz sabit P82 özetleriyle aynı. Ham analiz özeti visited_nodes ve search_complete içerir; iş sayaçları içermez.

Üretim kolunda ayrıca 2.084 fiziksel ID/P85 wire/P84 geri açma/UTF-8 eşitliği; 484 tam aday-puan-kabul denetimi; 48 smoke ve 56 cache denetimi geçti. Rust testleri tüm donmuş satırlar ve sentetik kökler üzerinde gerçek surface::prefix kabulünün filtreden geçtiğini ve statik MID hata biçimlerini kontrol eder. Sayılar unit-r1-console.log içindedir. İlk test, devre dışı VOICE_CAUS_STACK gösterim satırını yürütülebilir sanarak başarısız oldu; MID biçim kontrolü gerçek by_class satırlarına sınırlandı. Üretim kodu değişmedi; ilk log ve kaynak results/test-correction.json ile korunur. Model yeniden eğitilmedi; eski sınıflandırıcının olasılıkları 1e-5 toleransı içinde. Bağımsız kalite iddiası yok, TEST kullanılmadı.

## Aynı oturumda karşılaştırma

Üç süreç/kol, ilk + üç sıcak geçiş. Sıcak sütun dokuz örneğin ortancası; OS dosya önbelleği temizlenmedi. Ortak Python/NumPy başlangıcı dışarıda.

| Kol | Sıcak uçtan uca ms | İlk kodlama sn | Yükleme + ilk sn | RSS MiB |
|---|---:|---:|---:|---:|
| baseline | 100.874 | 2.681 | 3.184 | 40.81 |
| fast | 125.024 | 1.341 | 1.850 | 38.72 |
| bpe | 8.102 | 0.004 | 0.145 | 40.67 |

RSS native kollarda yalnız Rust motoru, BPE'de NumPy modelini de içeren host sürecidir; tek başına adil toplam RAM kıyası değildir. Eşlenmiş dosya sayfaları RSS içinde; sistem toplam fiziksel RAM farkı ölçülmedi. Tüm host/native/private kayıtlar ham JSON'da.

84 metin, üç süreç/kol: P88 ilk 29.292 sn / tekrar 28.383 sn; P89 ilk 9.412 sn / tekrar 8.698 sn. Tekrar da 4 MiB / 1024 giriş sınırı nedeniyle aday önbellek kayıpları içerir. Her geçiş 15.940 ana konum, 77.913 wire baytı üretir.

İlk kodlama P88/P89 hız oranı 1.999×; panel tekrar oranı 3.263×. Sıcak P89/P88 süre oranı 1.239; bu değer 1 üstündeyse sıcak yolda gerileme vardır ve toplam iyileşme diye saklanmaz. Sıcak uçtan uca P89/BPE süre oranı 15.430. Daha az konum, daha az byte veya daha iyi kalite demek değildir; genel BPE üstünlüğü kanıtlanmadı.

## Tekrarlama ve devam

`src/engine` ve `src/main.rs`; `scripts/build.py` Rust 1.95.0 opt-level3, panic abort, codegen-units1 ile fast ve suffix_oracle kollarını derler. `scripts/run.py` ilk seri akışı, `scripts/resume.py` test kapsam düzeltmesinden sonraki tamamlanan akışı gösterir. Sonuçlara yazarken mevcut dosyanın üzerine yazmayı reddeder. `pre-validation-freeze.json` kaynakları ölçüm öncesinde sabitler. Eski P88 makbuzunun bütün dosyaları yeniden doğrulandı.

Sonraki P90 önce aynı derleme seçenekleriyle P88 yeniden derleme kontrolünü yapmalı; sıcak farkın derleme/yerleşim kaynaklı olup olmadığını ayırmalı. Ardından sıcak çalışmadaki özellik çıkarma, codec uygunluğu ve JSON maliyetini profillemeli; bağlamdan bağımsız aday bilgisinin hazırlanmasını araştırmalı. Aday/puan/kapı kararı korunur. Ara rapor kullanıcıya sunulmaz; sürekli deney talimatı yürürlükte.
