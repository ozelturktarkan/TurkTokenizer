# P31 — Paketleme hazırlığı ve ürün yol haritası

**Paketlemeye başlayabiliriz. İlk kurulabilir beta için kalan ana iş, P21'in davranışını koruyarak taşınabilir bir çalışma zamanı ve doğrulanmış kurulum üretmek. %90 morfolojik kabul, paket çıkarmanın önkoşulu değildir.** P31'de yeni model eğitilmedi; paketleme hazırlığı ölçüldü.

## Mimari doyuma ulaştı mı?

Mevcut sonuçlar mimarinin ulaşabileceği son noktayı göstermiyor. A1 ve A3 kullanıcı kararıyla donuk; P28–P30, roles kanıtını A2'ye eklemenin dar bir ailesini sınadı. P30, P29'a göre iç içe doğrulamada 4 doğru kabul ve 2 uyuşmaz kabul ekledi; Brier yalnız 2/4 grupta iyileşti ve farkın betimsel aralığı sıfırı içerdi. Aynı veride küçük eklemelerin getirisi artık güvenilir bir ilerleme oluşturmuyor.

Bu nedenle öneri, aynı CALIB/DEV üzerinde A2 özellik/eşik denemelerine ara vermek ve P21'i ilk paket adayı olarak kullanmak. Yeni bağımsız veri belirli bir eksikliği gösterirse sonraki mimari çalışma o eksikliğe dayanmalı. P28/P30 ayrı deney kayıtları olarak kalır; ilk pakette otomatik olarak seçilmez.

Kararlı P21'in mevcut, tekrar kullanılmış DEV sayımı: 23.478 kaynak sözcükte 19.293 doğru tam morfolojik kabul, 174 uyuşmaz kabul, 3 belirsiz kabul, 3.898 tam sözcük BPE ve ayrıca 110 bölünmüş kaynak sözcük. Doğru tam morfolojik kabul kapsamı %82,17. Bu sayımı modelin bütün Türkçedeki doğruluğu veya hatasızlığı diye sunmamalıyız. A2'nin reddettiği bir kelimeyi kayıpsız BPE ile kodlaması geçerli ürün davranışıdır.

## Bu tur yapılan somut kontrol

- P21 kilidindeki 166 dosya ve seçili sürümün üç kaydı, ayrı bir yerel klasöre byte düzeyinde aynı kopyalandı: **169 dosya / 102.351.372 byte / 97,61 MiB**. Bu boyut NumPy'ı ve dağıtım bildirimlerini içermez; sıkıştırılmış wheel boyutu değildir.
- Orijinal ve taşınmış çalışma zamanı ayrı Python süreçlerinde çalıştı. On beş ham metnin bütün çıktı JSON'ları ve **345.127 ID'nin bütün sözlük girdileri** aynı özetleri verdi. Boş metin, boşluklar, Türkçe, kod, URL, yabancı yazı ve 256 byte dönüşümü denetlendi.
- Taşınmış süreçte orijinal araştırma dosyalarına erişim engellendi; tek açık istisna NumPy'ın mevcut `.deps-s06` dizininden sağlanmasıydı. Orijinal araştırma dosyasına yasaklı erişim ve ağ bağlantısı girişimi oluşmadı. Korpus veya eğitim dizisi açılmadı.
- Bağımlılık verilmeden çalıştırılan yalıtılmış kopya `No module named 'numpy'` hatası verdi. NumPy 1.26.4 açıkça sağlanınca geçti. Bu deneyde SciPy yüklenmedi; bundan bütün olası yolların SciPy gerektirmediği sonucu çıkarılmadı.
- Çalışma sırasında 97 yerel modülün 26'sı `training_controls` ağacından yüklendi; bu 26'ya paket `__init__` modülleri dahildir. Kilit ayrıca 40 eğitim denetim dosyasını kapsıyor. Bunların bir bölümü yalnız yardımcı işlev veya kaynak doğrulaması için tutuluyor.
- A2 modelinin üç kayıtlı artifact yolu Windows ters eğik çizgisi içeriyor. POSIX yol ayrıştırması bunları tek bileşen olarak görüyor. Linux'ta gerçek çalıştırma yapılmadı; bu yollar taşınabilirlik işi olarak kaydedildi.
- Proje kökünde `pyproject.toml`, `setup.py`, `setup.cfg` ve kök `LICENSE` yok. Kaynak/lisans bildirimleri alt klasörlerde mevcut; yalnız çalışma kilidinden kopyalanan deneme klasörü bu bildirimleri içermiyor. Bu nedenle **deneme klasörü dağıtılacak ürün değildir**.
- P21 kilidi ve P21/P24/P28/P29/P30 makbuzları yeniden doğrulandı. Eski kaynaklar, modeller ve seçili sürüm değiştirilmedi.

Kanıtlar `results_architecture_p31/readiness.json`, `payload-manifest.json` ve üç süreç raporunda. Süre ölçümleri dosya erişim denetimi açıkken tek süreçte alınmıştır; hız hedefi veya gerçek kullanım benchmark'ı olarak kullanılmaz. Temiz sanal ortama wheel kurulumu henüz yapılmadı.

## Yol haritası ve bitiş ölçütleri

| Aşama | Somut çıktı | Bitiş ölçütü |
|---|---|---|
| **P31 — Hazırlık** | Bağımlılık, dosya, platform ve kaynak envanteri | Tamamlandı; aynı makinede taşıma ve çıktı/ID eşitliği doğrulandı. |
| **P32 — İlk kurulabilir beta** | P21 davranışını koruyan Python paketi, API ve komut satırı girişi; yerel wheel | Araştırma klasörü veya `.deps-*` yolu olmadan temiz ortamda kurulur; başka çalışma dizininden açılır; `encode`, `decode`, `analyze_sentence` çalışır. |
| **P33 — Yayın adayı doğrulaması** | Kurulu paketin regresyonu, destek matrisi, kullanım belgesi, performans ve kaynak raporu | Mevcut DEV ve ham metin regresyonunda P21 çıktıları birebir; bozuk model/kilit reddi; ID/byte/sınır koruması; iddia edilen her platformda gerçek kurulum testi. |
| **Bağımsız kalite hattı** | Tasarımda kullanılmamış, belge/içerik örtüşmesi denetlenmiş ve insan tarafından gözden geçirilmiş değerlendirme | P21 tek sabit aday olarak değerlendirilir; kabul kapsamı, kabul uyuşmazlığı, BPE ve belirsiz etiketler alan bazında birlikte raporlanır. |
| **Model kullanım hattı** | Gerçek bir eğitim hattı adaptörü ve sınırlı downstream karşılaştırma | Aynı veri ve hesap bütçesinde token sayısı, hız, bellek, toplam model maliyeti ve görev kalitesi ölçülür. |

P32 ve P33 ilk yerel beta/yayın adayı için iki mühendislik aşamasıdır. Mevcut kanıta dayanarak yeni bir morfoloji araştırmasını bu işlerin önüne koymak gerekmiyor. Bağımsız veri hazırlığı ve insan etiketi ayrı bir takvim kalemidir; buna süre sözü verilmedi.

İlk destek hedefi mevcut doğrulanan **Windows + Python 3.11** olmalı. Linux ve başka Python sürümleri yalnız gerçek testleri geçtikten sonra destek listesine eklenmeli. NumPy 1.26.4 mevcut yeniden üretim dayanağıdır; geniş sürüm aralığı ancak kurulum/çıktı testleriyle açılmalı. Hazır bir wheel üretme ve kurma düzeni için `pyproject.toml`, build backend, paket verileri ve bağımlılık bildirimi birlikte hazırlanacak; bu yapı [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/) akışıyla uyumludur.

## P32'nin sınırları

1. Eski P21 kaynakları, modelleri ve kilidi yerinde korunacak. Dağıtım kodu yeni dosyalarda kurulacak; taşınabilir yol/bağımlılık düzenlemesi yeni paket kimliği ve manifestiyle izlenecek. Sırf paketlemeyi kolaylaştırmak için eski kilit yeniden üretilmeyecek.
2. A1 adayları, fiziksel kök/ek yolu, bütün A3 puanları ve seçimleri, A2 eşik/katsayıları, BPE ve ID sırası korunacak. Paket eşitliği bu davranışların gerçek çıktısıyla doğrulanacak.
3. Eğitim yardımcıları çalışma zamanı modüllerinden ayrılacak. Kaynak bütünlüğü için gerekli tarihsel dosyaların ilk pakette saklanması kabul edilebilir; ilk hedef kurulumun bağımsızlığı ve davranış eşitliği. Büyük bir temizlik/refaktör döngüsü paketlemeyi geciktirmemeli.
4. İlk API mevcut `load_selected`, `encode`, `decode`, `analyze_sentence` sözleşmelerini açıklayacak. Ham aralıkların birimi, korunmuş alanlar, MORPH/BPE rota nedenleri ve güven skorunun hedefi belgelenmeli. Skorun doğrulanmış gerçek olasılık olduğu iddia edilmemeli.
5. Paket yalnız gerekli çalışma varlıklarını ve gerekli bildirimleri taşımalı. Yerel lisans envanterinde farklı kaynak kayıtları var; hangi sözlük, tablo, veri türevi ve modelin dağıtıma girdiği ayrı eşlenecek. Kayıtlar tamamlanmadan bütün pakete keyfî bir lisans atanmayacak. Bu envanter, türetilmiş modeller için hukuki sonuca varmış değildir.
6. Yerel paket üretimiyle dışarı yayımlama ayrı adımlardır. P31'de wheel üretilmedi, dışarı yükleme veya yayın yapılmadı.

## Kalite ve performans hattı

Bağımsız kümede sıradan Türkçe metinlerin yanında sohbet, teknik metin, özel ad/marka, yabancı sözcük, kod/URL ve bileşik sözcükler ayrı izlenmeli. Referans hedefi yalnız lemma/UPOS değil, yayımlanan fiziksel kök/ek ve işlevsel yol olmalı; gerçekten birden fazla geçerli analiz varsa etiket belirsizliği kaydedilmeli. Önce küçük bir etiketleme pilotu ve anlaşmazlık denetimi yapılmalı; örnek sayısı hata sıklığı ve belirsizliğe göre belirlenmeli. Kaynaklar ve değerlendirme tarifi sonuçlara bakmadan dondurulmalı. Yeni kümenin ilk sonuçlarıyla model ayarlanırsa o küme artık geliştirme verisidir; yeni bağımsız test iddiası korunmaz. Kapalı TEST bu hazırlık için açılmayacak.

Performans ayrı ölçülmeli: gözlem kancaları kapalı soğuk açılış, sıcak sürekli kullanım, kısa/uzun metin, en kötü aday araması, süreç belleği ve saniyedeki karakter/token. Mevcut sözlük 345.127 ID içeriyor; model eğitimindeki embedding/çıkış katmanı maliyetini de bu sayı etkiler. ID azaltma bu paketleme işine dahil değildir. Morfolojik analizde iyileşme, dil modelinin otomatik olarak daha iyi olacağının kanıtı değildir; bu son hedef sınırlı ve eşit koşullu downstream deney gerektirir.

**Önerilen sonraki adım P32: P21'i bağımsız kurulabilen yerel beta paketine dönüştürmek.** Yeni A2 varyantı bu aşamanın hedefi olmayacak. Bağımsız değerlendirme hazırlığı da aynı sabit aday üzerinde ilerleyebilir.
