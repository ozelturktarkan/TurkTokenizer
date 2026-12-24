# P75 — Yerel ham metin planı ve korunmuş aralıklar

**P19 ham planı Rust'ta yürütülerek bütün karşılaştırmalar geçti. Tam tokenizer için <10 MiB hedefi hâlâ açık.**

A3/A2, codec ve P20 sınır hesabına P19 ham metin planı, korunmuş aralıklar ve varsayılan segmentasyon eklendi. Kod blokları, satır içi kod, URL, uzun boşluksuz diziler, e-posta, sayı/sıra sayısı, kesme, büyük harfli birleşik sözcükler, noktalama ve Unicode boşlukları aynı kurallarla ele alınıyor.

P74'ün main dışındaki 15 Rust modülü bayt düzeyinde korunur. A1, model katsayıları/eşiği, ID, sözlük, BPE ve ham sınır sözleşmeleri değişmedi.

## Eşitlik kontrolleri

- **1.112.064 Unicode skaleri:** sözcük karakteri, regex w/d üyeliği, isdigit/islower/isupper ve URL öneki için Unicode duyarsız harf eşleşmeleri. Python 3.11 / Unicode 14.0.0 ile eşit.
- **112.462 ham plan:** 64.785 kısa dizi/uç durum, 27.654 Unicode özellik sınırı bağlamı, 20.000 sabit tohumlu rastgele girdi ve 23 uzun/yoğun plan. Korunmuş aralıklar, birim türleri, ham karakter ofsetleri, grup/indeksler, grup sözcükleri ve P20 kararları eşit.
- **112.471 doğrudan segmentasyon kontrolü**: yukarıdakilere ek olarak 9 özel kısaltma kümesi girdisi. P19'un varsayılan kısaltma kümesi değişmedi.
- 6 ayrı korunmuş aralık kontrolü ve 7 geçersiz girdi/tip/Unicode hata kontrolü geçti. Uzunlukları farklı ters tırnaklarda aramanın bir dizinin içinden başlaması, eş konumdaki aralıkların neden sıralaması ve bitişik bölgelerin birleştirilmemesi korundu.
- En uzun stres girdisi 16,392 karakter; en büyük UTF-8 stres girdisi 65,536 bayt. Yoğun sözcük/noktalama, uzun kod bloğu ve uzun boşluksuz diziler dahil.
- **12 gerçek pilot metni** geçti.
- Ek birleşik bellek kontrolü: model/codec tek bir birleştirilmiş pilot metninde çalıştıktan sonra 23 yoğun plan aynı native süreçte **3 tur / 69 kez** işlendi. Hem birleşik metnin tam sonucu hem plan/sınır/segmentasyon değerleri referansa eşit; bu ek koşunun tepe RSS'i **9.336 MiB**. Ek protokol, gerekçe ve girdiler supplement-warm-stress-v1.json içinde sabit. Bu kontrol, A3/A2 kodu da çalışmışken yoğun planların oluşturduğu belleği gözlemek için eklendi.
- **2.084 mevcut geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. Native plandaki **146,346 birim**, **81,218 grup sözcüğü** ve **18 korunmuş bölge** kaynakla eşit.
- Native plan, yalnız karşılaştırılan yan çıktı değil, sonraki aday üretimi/puanlama/kodlamanın kullandığı plan oldu.
- **193.977 adayın 581.931 puanı**, bütün A3 kararları, **3.263.952 A2 ara özelliği** ve **61.584 logit** bit düzeyinde aynı. Tam sonuç/aday/puan/karar izleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansıyla eşleşti.
- Kapalı TEST açılmadı. Bu, mevcut regresyonda davranış eşitliğidir; yeni bağımsız morfolojik doğruluk ölçümü değildir.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Birleşik native süreç yükleme RSS | 7.758 |
| Tam regresyon sonunda native RSS | 9.207 |
| Tam regresyon native tepe RSS | 9.219 |
| Son native özel bellek | 5.605 |
| Bütün P75 test süreçlerinde en yüksek tepe RSS | 9.605 |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | 91.051 |

Bütün **4 MiB A3 ağırlıkları**, A2 katsayıları, frekans/codec dosya erişimi, BPE, P19 ham planı ve P20 sınır hesabı aynı native süreçte. Büyük tablolar P71/P73/P74'ten salt okunur paylaşılır; yeniden kopyalanmadı.

P19 grup sözcükleri native bellekte ikinci bir metin kopyası olarak tutulmaz; ham karakter konumları üzerinden yazılır. Geçerli P19 planlarının morfoloji birimleri tek boşluksuz grupta yer aldığından, P20 çıktısı bu sözleşmeye özel yoldan sıralı üretilir. İkinci bir birim vektörü ve BTreeMap kurulmaz. Eski genel P74 boundary modülü korunur; yeni çıkış yolunun eşitliği tüm plan testlerinde ayrıca doğrulandı.

Çalışma kümesi zorla boşaltılmadı; OS dosya önbelleği RSS'e dahil değildir. Ölçümler sonlu test gözlemleridir, her büyüklükte girdi için bellek üst sınırı değildir. Toplam makine RAM'i veya hız kazancı ölçülmedi.

## Kalan kapsam

**Bu ölçüm tam tokenizer belleği değildir.** Python'da A1 aday üretimi, fiziksel yol tercihinin JSON serileştirilmesi, sonuç nesneleri ve giriş/tip/metin köprüsü kalıyor. Doğrulayıcı ayrıca özgün Python referansını çalıştırıyor. Native P19 planı Python Context/Unit nesnelerine aktarılıyor; sonuç nesnesi hâlâ Python'da birleştiriliyor.

P75 bir doğrulama köprüsüdür; üretim yükleyicisi değildir. İkili protokolün çerçeve/batch sınırları bulunur. Kararlı seçili sürüm değiştirilmedi. Tam Python+native sistem için <10 MiB iddiası yoktur.

Bir sonraki büyük iş A1'in aynı davranışla bağımsız yürütülmesidir. Hazırlanan a1-remaining-inventory.json, 17 sınıf / 71 metot gövdesi / 1167 gövde satırını ve kaynak özetlerini listeler. Bu salt okunur kaynak haritasıdır; yardımcı fonksiyonlar ve veri okuma katmanları ayrıca ele alınmalı. A1 kuralları veya kapsamı genişletilmeyecek.

## Koruma ve yeniden üretim

protocol-v1.json kaynak/veri/test dosyalarını, paylaşılan tablo özetlerini, derleyiciyi, model/sözleşme kimliklerini sabitler. binary-v1.json yürütücüyü; build.json Unicode tablosu ve ham metin kaynağı kökenini kaydeder. Kaynaklar ve makbuzlar kapanışta doğrulandı.

P70 44, P71 15, P72 29, P73 36, P74 42, P69 42 ve C: üzerindeki 323 korunan kaynak/artifact dosyası değişmedi. Yeni kaynak/veri/derleme/geçici/sonuç dosyaları V: üzerinde. C: tarafında yalnız küçük devam notu bulunur. Bitmiş temel/pilot/regresyon koşularını tekrar çalıştırma.
