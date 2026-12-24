P132 — Soru / olay / rol pilot paketi
25 Kasım 2026 — Hazırlık ve CPU kontrolleri; henüz SLM çıkarımı veya eğitim yok.

Konum: V:\TurkTokenizer\Deneyler\P132-20261125
Değiştirilmemiş plan: ..\P132-PLAN-20261125\DENEY-PLANI.txt
Özet: HAZIRLIK-RAPORU.txt. Makbuz: preparation-receipt.json.
Hazır olma kaydı: controls\ready.json. Anlık durum: STATUS.json.

DÖRT KOŞUL
N: P131 N'nin eski yönergesi ve tam olay kanıtı.
R: N + yalnız ham sorudan/adaylarından ayrıştırılmış istenen rol.
T: R + soru–olay eşleyicisinin hesapladığı olay ID'si ve belirsizlik durumu.
D: aynı hesaplanan olay/rolden kaynak alanını okuyup seçenekle eşleyen CPU kontrolü.
D oracle değildir. Doğru cevap, referans olay, seçenek ve üretici kimliği eşleyicinin girişine girmez.
Seçenekler ancak D kaynak alanını seçtikten sonra kullanılır.

VERİ
16 DEV ailesi / 128 soru; 32 yeni değerlendirme ailesi / 256 soru; P131'in 512 regresyon sorusu.
Her yeni ailede dört farklı kişi, dört sahiplik/sıra varyantı, iki soru rolü.
İki bağlam deseni ve iki seçenek paneli dengeli; doğru harfler kategori bazında eşit.
data\public: yalnız soru/bağlam/seçenek ve ayrı kaynak kanıtı.
data\reference: ajan üretimi referans, aile ve etiketler. İnsan gold veya kapalı TEST değildir.
data\inputs: modelden bağımsız soru/olay/D izleri ve N/R/T tokenları.
data\REFERENCE-REVIEW.txt: yeni ailelerin okunabilir referans dökümü.
data\native-cache.sqlite: yalnız P132'ye ait önbellek. Eski önbellekler salt okunur.
Native/router başarısızlığı nedeniyle örnek eleme, veri yenileme veya gizli çekimser atma yok.

YORUM SINIRLARI
Dar tüketici soru grameri kim/kimin ve dört etkin geçmiş fiil içindir; genel Türkçe soru çözümlemesi değildir.
Karşılaştırma anahtarları mevcut kök+POS+türetim kimliği kümeleridir.
Mevcut G0 kapsamı türetimli/olumsuz/edilgen biçimleri dışlar; özgün anahtarlar ve dışlama nedenleri korunur.
Kaynak puanı, ilk aday ve representative_witness kullanılmaz. G0 rol kesinliği kök kesinliği değildir.
Tam ham yüzey eşleşmesi önceliklidir; çekim farkında tüm sözlüksel alternatifler tek eşleşmede birleşmelidir.
Bir alternatif başka olaya/eşleşmemeye izin verirse AMBIGUOUS; eksik satır varsa ANALYSIS_UNKNOWN.
D'de tek olası seçenek olsa bile başka sözlüksel yorumun eşlenmemesi mümkünse çekimserlik korunur.
NO_OVERT_OWNER yalnız G0 + tam tarama/aday üretimi + geçerli aralıklar ve tam çekirdek koşullarında kullanılır.
"açık sahip belirtilmemiş" metni N/R/T'de korunur. Özne sorusunda sahip yokluğu özneyi silmez.
Belirsizlik Belirtilmedi cevabı değildir. D'nin çekimserleri ana paydada kalır.
DEV görülmüş geliştirme verisidir. Yeni değerlendirme biçim/performans seçimi için kullanılmaz.
Eski 512 soru da görülmüş regresyondur; yeni bağımsız doğal dil başarısı iddiası yok.
32 sözleşme vakası yapay CPU vakalarıdır; model çıktısı veya insan doğrulaması değildir.

KOMUTLAR
BASLAT.cmd
  Yalnız durum gösterir ve pencereyi açık tutar; yönetici olmanız gerekmez.
BASLAT.cmd --status
  Yalnız durum.
BASLAT.cmd --check
  Veri hash'leri, 32 sözleşme, gerçek girdilerin CPU yeniden üretimi, dolgu,
  sahte arka uçlu çağrı planı, sentetik rapor hesabı ve başlatıcı kontrolleri.
  Model kütüphanelerinin yüklenmesi engellenir; gerçek GPU forward yapılmaz.
BASLAT.cmd --start-check
  Mühür ve o andaki GPU/disk/bellek kapasitesi. Model yüklemez.
  Anlık gözlem controls\runtime-preflight.json'a yazılır; mühürlü tests dosyaları değişmez.
BASLAT.cmd --prepare
  Hazır veri varsa yalnız doğrular. Veri veya mühür varsa sessiz yeniden üretmez.
BASLAT.cmd --infer
  Yalnız ileride kullanıcı açıkça çıkarım başlatmak istediğinde kullanılacak.
  Bu hazırlıkta ÇALIŞTIRILMADI. Tek seferlik, mevcut P131 N.pt ile sonlu çıkarım.
  768 ana soru x N/R/T = 2304; 16 DEV sentinel x 3 x baş/son = 96; toplam 2400.
  D'nin 768 ana kaydı veri hazırlığında CPU ile hesaplanır; raporda ayrı karşılaştırılır.
  Eğitim, optimizer, backward, yeni checkpoint ve otomatik tekrar yok.
BASLAT.cmd --train
  Desteklenmez; komut reddedilir.
DURDUR.cmd
  STOP dosyası bırakır. Aktif çıkarım mevcut çağrıdan sonra durur; kısmi kayıt korunur.
  Sonraki başlangıç STOP varken reddedilir. Kısmi sonuç üstüne yazma veya otomatik devam yok.

GELECEK ÇIKARIM SÖZLEŞMESİ
Her çağrı [1,512], sağ dolgu 151643, etkin tokenlara bool maske.
Maskeden position ID ve son etkin tokenın A/B/C/D logits'i; kırpma/dinamik pad/batching yok.
Aynı sabit soru sırası; BF16 taban/FP32 LoRA; SDPA; TF32 kapalı; CPU 4/inter-op 2.
N ağırlıkları aynı; requires_grad kapalı; giriş/maske/konum hash'leri her çıktıda.
Sentinellerde cevap, dört olasılık ve logits birebir aynı olmalı; aksi teknik başarısızlıktır.
Yalnız CPU sözleşmeleri şu anda denetlendi; gerçek GPU sayısal davranışı henüz sınanmadı.
Mevcut P21/native/Qwen/P131 kaynak hash'leri değişirse çalışma reddedilir.
Tek birincil ölçüm: yeni 256 soruda T-N, 32 aileyle 10000 eşlenmiş bootstrap.
R-N/T-R/D-T betimsel; 512 regresyon, önceki 20 soru ve 9 özne sorusu ayrı döküm.
T-N alt güven sınırı >0 ve üç kategoride hata artışı yoksa sınırlı sonraki doğrulama sinyali.
P21 kabul kuralları ve eski +5 puan kuralı bu pilotla değiştirilmez.
