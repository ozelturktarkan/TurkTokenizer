# A3-B · Önerilen 52 bağlam sütunu

[Karşılaştırma planı](README.md) · [A3 sözleşmesi](../early/a23/runtime.py) · [P21 temel özellikleri](../early/P021/path_ranker_p21.py)

İki kolun temel matrisi ve hedefleri aynı. B, A’nın 1.048.576 sütunundan sonra dört ailede 52 ikili sütun kullanır. Bu sayı tasarlanan genişliktir. Öğrenmede gerçekten etkinleşen sütunlar ve karar değişiklikleri henüz ölçülmedi. P543 B’nin 20.672 sütunu bu kola taşınmaz.

Her çağrıda yalnız değişmez sözcük dizisi, hedef indisi ve o hedefin kanonik anahtarları görülür. Anahtarlar kök, başlangıç türü, olay dizisi ve bitiş türüne açılır. Aynı ailede en az iki farklı rakip okuma birlikte yoksa o aile sıfır verir. Rakip olmayan adaya ilgili aileden değer yazılmaz. Her rakip bir aday sınıfı ve bir bağlam sınıfı etkinleştirir. Sütun numarası, tablodaki başlangıç + aday sınıfı sırası × bağlam sınıfı sayısı + bağlam sırasıdır. Sıralar sıfırdan başlar. Bütün ek sütunlar bağlam puanına gider. Toplam puan yerel ve bağlam puanlarının toplamıdır.

| Aile | Ek blokta başlangıç | Aday sınıfları | Bağlam sınıfları | Sütun |
|---|---:|---:|---:|---:|
| Eylem adı ile iyelik | 0 | 3 | 5 | 15 |
| İyelik ile belirtme | 15 | 2 | 6 | 12 |
| -DIK ile ad ve sıfat | 27 | 2 | 5 | 10 |
| Edilgen gelecek zaman | 37 | 3 | 5 | 15 |

Türkçe küçük harfe dönüşümde P21'in `lower` yordamı geçerli. Ham yazım ve kimlikler korunur. Solda en çok 16 birim okunur. Nokta, soru, ünlem, üç nokta, virgül, iki nokta, noktalı virgül, uzun çizgi, parantez veya çift tırnak sınırında durulur. Sağda yalnız ilk birim görülür. Aşağıdaki bağlam seçeneklerinden ilk uyan kullanılır. Kesin sözdizimi iddiası taşımazlar.

## 1. Eylem adının sayısı ve iyeliği

Aynı kök, başlangıç türü ve VN_MA dahil aynı türetim. Bitiş NOUN. Aday sırasıyla NUMBER_PL + POSS_3_SING, NUMBER_PL + POSS_3_PLUR veya yalnız POSS_3_PLUR ile biter.

1. P559’daki dağıtım belirtisi. Eşgüdümlü tamlayan görünümüne “sırasıyla” ve iki sayılı öbek veya “ayrı ayrı”, “tek tek” eşlik eder. [P559 dağıtım işlevi](../p559_cogul_ve_yuklem/bag.py) yalnız soldaki ham sözcüklerle çağrılır.
2. Solda “onların” var.
3. Solda “ve” öncesi harflerden oluşan bir birim, sonrasında ilgi eki görünümü var.
4. Solda “onun” veya ilgi eki görünümü var.
5. Diğer.

İlgi eki görünümü en az üç harfli birimin ın, in, un veya ün ile bitmesidir. Bu yüzey ipucu tek başına tamlayan kararı vermez.

## 2. İyelik ve belirtme

Aynı kök, başlangıç türü ve son olay hariç aynı zincire sahip NOUN yollarında son olay sırasıyla POSS_3_SING veya CASE_ACC. Soldaki yakın pencere en çok dört birimdir.

1. Yakın solda “onun” veya “onların”.
2. Yakın solda ilgi eki görünümü.
3. Hemen solda “bu”, “şu” veya “o”.
4. Hemen solda “bir”.
5. Sağda cümle sonu ya da noktalama sınırı.
6. Diğer.

## 3. -DIK ile ad ve sıfat ayrımı

[P548 çift tanımı](../p548_dik_iki_yon/bag.py) esas alınır. VERB köklü iki yolda PART_DIK öncesindeki olaylar ve son iyelik olayı aynı olmalı. PART_DIK’in çıkışı ile bitiş türü birlikte NOUN veya birlikte ADJ olur. Aday sırası NOUN, ADJ.

1. Sağda “takdirde”, “halinde”, “hâlinde” veya “durumunda”.
2. Sağda “sürece”, “zaman”, “anda” veya “sırada”.
3. Sağda “için”, “gibi”, “kadar” veya “üzere”.
4. Sağda cümle sonu ya da noktalama sınırı.
5. Diğer.

## 4. Edilgen gelecek zaman

Aynı kök, başlangıç türü ve VOICE_PASS içeren aynı türetim öneki gerekir. Bir çekimli yol ve en az bir sıfat-fiil yolu birlikte bulunmalı. Sıra TAM_FUT + AGR_3_SING ile biten VERB, PART_FUT ile biten ADJ, PART_FUT ile biten NOUN.

1. Sağda birim yok veya nokta, soru, ünlem ya da üç nokta var.
2. Sağda virgül, iki nokta veya noktalı virgül var.
3. Sağda “ve”, “ama”, “fakat” ya da “ancak” var.
4. Sağda büyük harfle başlayan birim var.
5. Diğer.

## Uygulamadan önce

Sütunları eğitim, durdurma ve çalışma zamanı için tek işlev üretmeli. Aday sırası değiştiğinde puanlar aynı anahtara geri eşlenmeli. Birim başına en fazla dört ek değer olmalı. Eski özellikler yeniden yazılmamalı. Komşunun seçilmiş yolu, altın etiket, adres, belge, kontrol üyeliği, arama tamlığı ve eski model kararı özellik olamaz. Hedef anahtarı eksikse yeni yol üretme.

Dört ailenin öğrenme ve durdurma kapsamını, farklı kök ile belge sayılarını ve sıfır kalan sütunlarını eğitimden önce raporla. Hiçbir aile etkinleşmiyorsa B çalışmasını aynı modelin kopyası olarak başlatma. B yalnız bu dört aileyi birlikte karşılaştırır. Tek bir ailenin nedensel katkısı için ayrıca kontrollü çalışma gerekir.
