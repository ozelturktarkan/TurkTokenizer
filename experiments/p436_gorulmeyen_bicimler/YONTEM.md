# P436 · Bir sözcüğün daha önce görülmesi nasıl tanımlandı?

## Bölüm ve ölçüm

P21’in kayıtlı iç modeline ait bölüm planı ve P435 konum dosyası kullanılır. group 0 doğal öğrenme belgeleridir. group 1 daha önce geliştirmede kullanılan fit, threshold ve assessment rollerini içerir. group -1 örtüşme dışlamasıdır. Yeni bölüm veya yeni model oluşturulmaz. Kapalı TEST ve dış değerlendirme dosyaları okunmaz.

Cümleler ham sözcüklerden tekrar hizalanır. Belge, P21 içerik imzası ve eski ham dizi imzası her rol çifti için karşılaştırılır. Çözülmemiş bir kesişim denetimi durdurur. Boşluk hariç birimlerin Türkçe küçük harfle birleşik imzası ayrıca denetlenir. Öğrenme veya ek öğretim metni ile böyle örtüşen iç konumlar ayrıca işaretlenir. İçerik imzaları benzer cümleleri veya anlam yakınlığını elemez.

## Beş ayrı gözlem

1. Yüzey ilk önce doğal öğrenme kaynağında ham biçimiyle, sonra Türkçe küçük harfle aranır. P21’in birimlerine ayrılmış bağlamın tamamında ve ek öğretim cümlelerinde de geçmiyorsa yeni sayılır. NFC ile Türkçe I ve İ dönüşümü P21’in lower işlevindendir. Kesme biçimleri ve şapkalı harfler birleştirilmez. Ham ve küçük harfli yüzey ayrımı için exact, folded, unit, authored ve new sırası kullanılır.
2. Kök ve morfolojik yolun kaynakta görülmesi için P21’in iç referans tablosu kullanılır. Kök yazımı, kök ile başlangıç türü, tüm kanonik anahtar ve kök yazımı çıkarılmış desen ayrı tutulur. Desen başlangıç türünü, sıralı biçimbirim ve geçişleri ve son türü içerir. Olay bulunmayan yalın yollar da bir desendir. Bir desenin görülmesi aday üretimini garanti etmez.
3. Doğal sıralayıcı örnekleri ve P17’den gelen ek öğretim örnekleri yalnız kayıtlı üstveriden okunur. Olumlu hedefler ile rakipler dahil tüm adaylar ayrı kümelerdir. Doğal örneklerdeki yerel yüzey ve komşularla ek öğretim cümlelerinin görünürlüğü de P21’in bağlam penceresine göre denetlenir. Özellik vektörleri, ağırlık veya puan üretilmez. Bir yüzeyin kaynakta bulunması hedef olarak kullanıldığını göstermez.
4. Sözlük karşılaştırması P21'in sabit çözümleyicisindeki replay_lexemes madde başlarına, bağlı gövdeler dahil, Türkçe küçük harf ve P21'in tür eşlemesiyle bakar. Sözlük yazımı, fiilin çekilmiş gövdesi ve BPE parçası farklı birimlerdir. Bu işlemde çözümleyiciye sözcük verilmez. Eğitim bölümünde hiç görünmeyen kök sözlükte bulunabilir.
5. Tam morfolojik yolun adaylar arasında oluşu ile kayıtlı iç öneri ayrı tutulur. Kök eşleşmesi, önerilen yoldaki kökün yazımını karşılaştırır ve referans yolun kendisi adaylarda yokken de gerçekleşebilir. Seçici uyuşmazlığı için referansın aday kümesinde bulunması gerekir. A2 kabulü ölçülmez.

## Paydalar

Bütün iç kaynak sözcükleri raporlanır. Yol karşılaştırmaları P435’in karşılaştırılabilir sözcükleriyle sınırlıdır. Tekrarsız konum aynı içerik ve birim sırasında bir kez sayılır. Beş kök ve yol kümesi sırasıyla kökün görülmemesi, türün görülmemesi, aynı yolun görülmesi, başka kökte aynı desenin görülmesi veya desenin de yeni olmasıdır. Sözlük ve ek denetim satırları bunlarla örtüşebilir. P434 bağları ile önceki kontrollerde iç bölüme denk gelen adresler yalnız kesişim olarak izlenir. İkinci kez sayılmaz.

P21 aday sözlüğünün veya önceki geliştirme sürecinin hiçbir zaman bu kayıtları görmediği iddia edilmez. Bu bir veri hazırlığı ve geçmiş öneri denetimidir. Eğitim, yeniden puanlama, kalibrasyon, etiket değişimi ve kapalı TEST yoktur.
