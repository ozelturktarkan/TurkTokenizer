# A3 özelliklerini native ortama taşırken uyumluluk notları

P71 v1 yalnız ağırlık toplar; bu not sonraki özellik çıkarımı deneyi içindir.

Yerel Python 3.11.9 ile unicodedata.unidata_version değeri **14.0.0** olarak okundu. P21'in r5.lexicon.lower işlevi önce NFC uygular, ardından I/İ dönüşümlerini ve lower işlemini yapar. Yeni yürütücüde Unicode sürümü veya işlem sırası sessizce değişmemeli.

- Python len(str) kod noktası sayar; UTF-8 bayt uzunluğu aynı değildir.
- Ham metin, büyük/küçük harf denetimi ve yalnız özellikte kullanılan normalize biçim ayrı korunmalı.
- Özellik dizgilerindeki Python True/False yazımı aynen korunmalı; başka dilin varsayılan bool biçimi kullanılmamalı.
- JSON yol anahtarındaki diziler, olay sırası, kök/POS alanları ve ayraçlar aynı anlam ve sırayla işlenmeli.
- CRC32 tam değerleri, yerel/bağlam ayrımı, mod sonrası tekrarların kaldırılması ve sıralama P21 ile aynı olmalı.
- BOS/EOS, komşu uzaklıkları ve geniş bağlamı durduran noktalama koşulları korunmalı.
- Önce özellik dizilerini tamsayı düzeyinde karşılaştır; ardından P71 toplamlarını ve bütün A3/A2 kararını denetle.

Başvuru kodları C:/TurkTokenizer/path_ranker_p21.py ve upstream/base/src/r5/lexicon.py. Bunlar değiştirilmeyecek donmuş kaynaklardır.

Yeni bir akış ölçümü tüm değerlendirme verisini tek süreçte tutmak yerine belge akışı kullanırsa, P68 referansı da aynı düzenle yeniden ölçülmeli. Doğrulayıcıya taşınan model hesapları veya tablolar RAM hesabından gizlenmemeli; girdi/altın referans maliyeti ve çalışan motor maliyeti açıkça belirtilmeli. Eski P69/P70 RSS sayılarıyla kapsam farkı açıklanmadan doğrudan kıyas yapılmamalı.

