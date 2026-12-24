# P9 — A1 adaylarını ve temsilini tamamlayıp seçiciyle güven kapısını yeniden eğitme

Amaç yaklaşık %90 ve üzeri doğru morfolojik kapsamdır. BPE oranını bir kotaya uydurarak veya güven eşiğini DEV sonuçlarına bakarak değiştirerek bu sonuca ulaşılmış sayılmaz.

## Uygulanan A1 değişiklikleri

- **Aday kimliği:** Eski arama, aynı lemma/son tür/ekler/özellikler altında farklı kök türlerini tekilleştiriyordu. P9 gerçek sözcük kimliğini ve kayıt yolunu korur; aynı işlevsel yolun tekrarları seçicide tek olasılık kütlesi alır. Örneğin `tabaktaki` için hem isim kökü hem sıfır türetimli sıfat kökü korunur.
- **Kapalı sınıflar:** `onlara` gibi çoğul zamirlerde gereksiz ikinci n beklentisi kaldırılır. `benim`, `benimle`, `bununla`, `birine`, `hepsine`, `kendi` gibi sınırlı zamir paradigmaları açık geçiş ve sözcük listeleriyle desteklenir. Boş iyelik/sayı kayıtları her isme açılamaz.
- **Ettirgenlik:** Sözlükte hem tabanı hem türevi bulunan 16 gözden geçirilmiş fiile `Ir/Ar/It` gerçekleşme lisansı verilir. Sözlükselleşmiş `geçir-` yolu da korunur; `geç+ettirgen` yolu ayrıca yarışır. Her fiile serbest bir ettirgen ek listesi eklenmez.
- **Fiilden yapan/araç adı:** `(y)IcI` için eksik isim sonucu yeni `V_AGENT` kimliğiyle eklenir. Önceki sıfat ve zarf kimlikleri değiştirilmez.
- **Bileşik çekimi:** Açık `Roots` metadata’sıyla doğrulanabilen 858 bileşiğe bağlı gövde alternatifi eklenir. `cezaevleri`, `cezaevlerine`, `cezaevim` desteklenir; tek başına `cezaev` veya iyeliksiz `cezaevler` bu yoldan kabul edilmez. Bileşik sözcük tek sözcüksel kök kimliğidir; iç bileşenleri ayrıca kök ID’leri diye yayımlanmaz. Çok sözcüklü bileşik tespiti bu değişikliğin kapsamı değildir.
- **Yüzey sahipliği:** `plan+la+yor → plan+lı+yor` gibi gerçekleşmelerde değişen harf, gerçekleşme izinin gösterdiği kök veya eke ait kalır. Birden fazla dolu morfemi aşan açıklanamayan sınır değişikliği reddedilir. Ara türemiş gövde, şimdiki zaman daralmasından önce aramadan düşürülmez.
- **ID uzantısı:** Eski 224.294 ID bütünüyle korunur. Yalnız sözlük paradigmaları, çalıştırılabilir ek kayıtları ve TRAIN gerçekleşme izlerinden çıkarılan yeni yüzeylere sona eklenen sabit ID’ler verilir. DEV/CALIB yüzeyleriyle sözlük doldurulmaz; çalışma sırasında yeni ID yaratılmaz.

## Referans eşlemesindeki açık düzeltmeler

Soru ekinin `mı/mi/mu/mü` biçimleri ortak `mi` lemmasına bağlanır. Zamirdeki `Reflex`, fiil çatısı yerine zamir alt türüdür. `değil` üzerindeki olumsuzluk kökseldir; `Pres` ek-fiil yoluna eşlenir. `Since`, `TIME_SINCE` olur. Fiilden `Agt`, yeni `V_AGENT` olur. `NotState` mevcut olumsuzluk, geniş zaman sıfat-fiili ve adlaştırma zincirine açılır. Kaynak etiket metni ve grupları saklanır; bilinmeyen etiketler silinmez.

Bu değişikliklerin kazanç gibi görünmesini engellemek için P8 ve P9 **aynı düzeltilmiş referansla** karşılaştırılır. Eski P8 eşlemesindeki sayılar da ayrıca raporlanır. Farklı sözcükselleşmeler veya şüpheli özel ad etiketleri otomatik eşdeğer yapılmaz.

## Eğitim ve değerlendirme sırası

1. P8’deki sabit 512 TRAIN cümlesi ve önceden alınmış kaynak dil bilgisi koduyla A1 geliştirmesi; olumlu ve olumsuz sözleşme testleri.
2. Aday sağlayıcı kodu ve veri bölmeleri dondurulur; tüm TRAIN, DEV ve CALIB yüzeylerinin etiketten bağımsız adayları yeniden üretilir.
3. Yeni gerçek adaylarda A3 seçicisi sıfırdan eğitilir. Doğru aday eksikse eğitim kaybına yapay pozitif eklenmez. P8 ile aynı özellik ailesi, düzenlileştirme ve 100 iterasyon bütçesi kullanılır.
4. Yeni seçicinin gerçek CALIB kararlarında A2 güven modeli yeniden eğitilir. P8’le aynı ayrık belge grupları risk öğrenimi ve eşik seçimi için kullanılır.
5. Aynı deney noktası: eşik bölümünde gözlenen en az %99 yol uyumuyla en geniş kapsam, en az 300 kabul ve 5 belge. Bu bir evrensel doğruluk garantisi değildir. DEV sonuçlarına bakarak eşik ayarlanmaz.
6. Ortak DEV üzerinde aday erişimi, seçim, ID’ye aktarılabilirlik, kabul edilen uyuşmazlık, doğru MORPH kapsamı ve BPE oranı ayrı raporlanır. Canlı kayıt/ID/karakter sınırı ve BPE yalıtımı doğrulanır.

Veri, P8’le aynı TrMor2018 bölmeleridir. Kapalı bölümde eğitim, değerlendirme veya ayar yapılmaz. Kaynak yarı otomatik etiketlidir; ham karakter sınırları ve bizim ek kayıt ID’lerimiz için insan denetimli altın veri değildir. Bu nedenle kayıpsız geri çözüm, tek başına doğru morfolojik bölümleme kanıtı sayılmaz.

P6 seçili giriş ve P8 deney paketi korunur. P9 ayrı deneysel girişten kullanılacaktır; sonuçlar incelenmeden varsayılan sürüm değiştirilmez.

Yerel kaynaklar: `upstream/base/data/TurkishMorphotactics.java` (zamirler 1177–1452, fiilden yapan adı 1972–1977, ettirgen temsil ayrımı 1800–1805), `upstream/base/data/lexicon-combined.dict`, mevcut kayıt sözlüğü `registry/s05-v0.3.1.json`. Kaynaklar P8 paketindeki lisanslarıyla korunur; yeni dil kaynakları indirilmedi.
