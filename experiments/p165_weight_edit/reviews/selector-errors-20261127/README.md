# P165 kayıtlarında tek hata türü incelemesi

Yeni deney açılmadı. İnceleme, `20261127T183205843593Z` koşusunun **düzenlenmemiş 4. epoch** çıktılarından yapıldı. Model çıkarımı, eğitim, ağırlık değişikliği, eşik araması veya yeni BASLAT yok. Önceki koşu ve hazırlık dosyaları değiştirilmedi.

## Sonuç

Odak: **aynı kök ve boş ek zincirinde, bağlamın desteklediği yalın sıfat okuması yerine isim seçilmesi** (`ADJ → NOUN`). En büyük üç tekil karışıklık grubundaki 365 kayıt bağlamlarıyla ön incelemeden geçirildi. İncelenen gruplar içinde en büyük açık seçici hatası kümesi bu ayrımda: **71 kayıt, 63 cümle, 18 belge, 33 farklı kök**.

Bu sayılar ajan değerlendirmesidir; bağımsız insan doğrulaması veya yeni bir altın veri kümesi değildir. Belirsiz örnekler açık hata toplamına katılmadı. Diğer bütün karışıklıklar tek tek incelenmediği için tüm derlemin gerçek hata sıralamasının kesinleştiği iddia edilmez.

| Kayıtlı referans → mikro model | Ham uyuşmazlık | Açık seçici hatası adayı | Şüpheli referans | Belirsiz / etiketleme ayrımı |
|---|---:|---:|---:|---:|
| Eksiz ADJ → NOUN, aynı kök | 145 | 71 | 8 | 66 |
| NOUN+ACC → NOUN+POSS3, aynı kök | 139 | 44 | 90 | 5 |
| Eksiz NOUN → ADJ, aynı kök | 81 | 46 | 18 | 17 |

23.119 birimden doğru referans adayı mevcut olan 2.153 uyuşmazlık tarandı. Referansı bilinmeyen 279 birim ve kaynak yolu adaylarda bulunmayan 1.203 birim seçici hatası sayılmadı. Sıralama kök türü, **tam sıralı ek zinciri**, son tür ve aynı/farklı kök koşulundan oluşur; kök sözcükleri bu teknik tür içinde birlikte sayılır. Sözcük türünü cümle göreviyle otomatik eşitleyen bir kural kullanılmadı.

## Açık örnekler ve karşı örnekler

| Cümleden bölüm | Ajan incelemesinin desteklediği okuma | Mevcut mikro model |
|---|---|---|
| manyetik biletler | manyetik / ADJ / boş zincir | manyetik / NOUN / boş zincir |
| genç yöneticiler | genç / ADJ / boş zincir | genç / NOUN / boş zincir |
| derin bir kaba | derin / ADJ / boş zincir | derin / NOUN / boş zincir |
| en güzel gündoğumları | güzel / ADJ / boş zincir | güzel / NOUN / boş zincir |
| Sevgili kızım | sevgili / ADJ / boş zincir | sevgili / NOUN / boş zincir |

Tek sözcüğe daima ADJ seçtirmek uygun değildir. Aynı kayıtlar içindeki “bir güzel gördüm” kişi bildiren adlaşmış okumayı; “İkinci sevgili, Süleyman Bey'di” ise kişi adını destekliyor. Bu iki kayıt kaynakta ADJ diye işaretlendiği için NOUN seçimi ham ölçümde hata görünüyordu. Adlaşmayı temsil etme geleneği ayrıca açıklanabilir; bu kayıtlar otomatik eğitim etiketi yapılmadı. “Benden iki yaş büyük” örneğinde de yaş miktarı ismini ıslak anlamındaki sıfatla karıştıran kaynak etiketi şüpheli.

İkinci büyük ham grubun önemli kısmı referans sorunu: “uygulanma şansı”, “şelalenin suyu”, “madde metni” gibi tamlamalarda kaynak ACC etiketi desteklenmiyor. “Bir değerler sistemi oluşturmuş” ve “polis kaskı giydi” örnekleri de nesne görevinin tek başına belirtme eki gerektirmediğini gösteren karşı örneklerdir. Bazı şüpheli kayıtlarda hem referans hem model çözümü sorunlu; örneğin “göz alıcı” için iki yol da alıç ağacı köküne dayanıyor. Şüpheli referans sayısı modelin o kadar doğru tahmini olduğu anlamına gelmez.

## Mevcut P21 ile ilişkisi

71 odak örneğinin **59'unda P21 zaten kaynakla eşleşiyor**; bunlar mikro modelin koruması gereken davranışlar. Kalan **12 örnekte P21 de kaynakla eşleşmiyor**; 11'inde NOUN, birinde PROPN seçmiş. Bunlar yeni kazanım adaylarıdır ve ayrıca insan doğrulaması gerektirir. Altı manyetik örneği iki belgeden gelir; tek sözcükteki tekrar genel genelleme başarısı sayılmaz.

24 ağırlık düzenlemesi bu 71 odak örneğinin hiçbirini düzeltmemiş. Bu inceleme müdahalenin başarı iddiasını değiştirmez. Bir ismin önünde duran her sözcüğü sıfat yapma veya büyük harfi otomatik özel ad sayma gibi yeni kurallar eklenmedi.

## Kayıtlar

- `summary.json`: sayımlar, kapsam, kaynak özetleri ve sınırlar.
- `cases.json`: 365 kaydın tam cümlesi, değişmeden tutulan kaynak yolu, P21/orijinal/düzenlenmiş model yolları ve ajan gerekçesi.
- `focus-cases.json`: 71 açık ADJ→NOUN hata adayı.
- `baseline-error-candidates.json`: P21'in de kaynakla eşleşmediği 12 odak örneği.
- `micro-regression-guards.json`: P21'in doğru tuttuğu 59 odak örneği.
- `counterexamples.json`: güzel ve sevgili için farklı bağlamlardaki okumalar.
- `review_records.py`: yalnız mevcut kayıtları okuyan ve bu incelemeyi yeniden üreten betik; model veya eğitim çağrısı içermez.

Bütün inceleme kayıtları `eligible_for_training=false` taşır. Kaynak etiketler değiştirilmedi, kapalı TEST açılmadı. P165'in 17 çıktı özeti ve P21'in 166 kilitli dosyası doğrulandı. Bir sonraki çalışma için elde somut bir hata tanımı var; bu kayıt yeni eğitim veya deney başlatma talimatı değildir.
