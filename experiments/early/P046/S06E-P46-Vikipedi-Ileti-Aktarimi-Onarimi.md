# P46 — Vikipedi ileti aktarımı onarımı

**Haziran 2020 iletisindeki eksik giriş paragrafı ve üç liste maddesi özgün kaynaktan geri alındı. Aynı eski çıkarıcıyı kullanan seçili Mart ve Aralık iletileri de denetlendi; onların ham metinleri değişmedi.** Onarılan Haziran kaydının aktarım engeli yeni hash için kaldırıldı. Bu işlem insan kaynak kabulü veya morfolojik doğruluk sonucu değildir.

## Onarılan neden

P38 çıkarıcısı yalnız `p/dd` öğelerini ve en az sekiz sözcüklü blokları alıyordu. Bu nedenle Haziran iletisindeki kısa giriş paragrafı ve `li` liste maddeleri kaybolmuştu. P44’te mevcut blokları imzaya kadar birleştirmek bu eksikliği giderememişti; P45’te yanlış “tam ileti” açıklaması geri çekilip kabul engeli konmuştu.

P46, seçili iletinin kaynak HTML’sindeki `c-*` başlangıç ve bitiş işaretlerini kullanır. Bu iki sınır arasındaki her metin düğümünün tam bir kez aktarıldığını denetler. Kısa paragraf, liste maddesi veya tekrarlanan sözler sözcük sayısıyla elenmez. Başlık/paragraf/liste sırası ve kod bloklarının boşlukları korunur; HTML satır düzeni boşlukları mevcut düz metin kuralıyla işlenir. Kullanıcı adının yanına kaynakta olmayan parantez eklenmez, prime ve tırnak işaretleri normalleştirilmez.

Eksik, yinelenmiş, ters veya başka iletiyle çakışan sınır işaretleri; ileti sınırını aşan kısmi metin blokları ve ayrıca incelenmesi gereken görsel/tablo gibi içerikler sessizce atlanmaz. Çıkarım hata vererek durur. Bu koruma kaynak aktarımına aittir; tokenizer’ın A1 adayları veya ham metin bölümleme kuralları değişmedi.

## Kontrol edilen üç kayıt

| Kaynak | Sonuç | Boşluk temelli sözcük sayısı |
|---|---|---:|
| Mart 2020 — Vikipedi alan adına sürüm denetimi | Kaynak ileti sınırları içinde eksik metin bulunmadı; ham hash aynı. |124 → 124|
| Aralık 2020 — Kanun / Yasa tartışması | Kaynak ileti sınırları içinde eksik metin bulunmadı; ham hash aynı. |96 → 96|
| Haziran 2020 — AutoWikiBrowser yetkisi önerisi | Kısa giriş ve üç liste maddesi, imzadan önce özgün yerlerine geri alındı. |270 → 316|

Eklenen 46 sözcük kaynakta zaten vardı; yapay metin veya editör düzeltmesi üretilmedi. Haziran’ın önceki beş paragrafı aynı sözcüklerle aynı sırada korunuyor. İleti dışındaki sonraki yazarın yanıtı eklenmedi. Kullanım dayanağı, kaynak ailesi ve alıntı/inceleme gereklilikleri aynıdır.

`source-review-decisions.jsonl.gz` ileti sınırlarını, DOM yollarını, metin düğümü kapsamını, kaynak hash’ini ve inceleme notlarını içerir. `source-changes.jsonl.gz` önceki/yeni hash, blok konumu ve eklenen parçaları tutar. İki değişmeyen iletinin kaynak blok konumları yeni tam sayfa izdüşümüne bağlandı; ham karakter ofsetleri değişmedi.

## Örtüşme denetimi

Yalnız onarılan alıntı değil, üç yakalanmış sayfanın bütün arayüz dışı metin düğümleri de yeni yöntemle çıkarıldı. Böylece eski filtre yüzünden tam-kaynak taramasına hiç girmemiş kısa paragraflar ve liste içeriği de geçmiş kullanım taramasına dahil edildi. Özgün HTML baytlarının aynı olması, eski metin izdüşümünün eksiksiz olduğunu kanıtlamaz.

628 adayın simetrik alıntı taramasında 96 geçmiş eşleşmesi ve 213 havuz çifti bulundu; önceki çift tanıkları değişmedi. Üç genişletilmiş tam sayfa metninde ayrıca 71 geçmiş eşleşmesi var. Bu eşleşmeler önceden gerekçelendirilmiş sonlu ortak ifade kayıtlarıyla açıklanıyor; yeni ifade istisnası eklenmedi ve çözümsüz örtüşme kalmadı. Bu, “hiç benzerlik yok” veya indeks dışı önceki kullanım yok demek değildir.

Referans indeksi, eşik ve veri kapsamı aynı kaldı; kapalı TEST açılmadı. Kaynakta görüntü olarak bulunan içerik tahminle yazıya çevrilmedi. Üç seçili iletide bu tür içerik gereksinimi yok; diğer aylardaki yedeklerin yeni çıkarıcıyla incelendiği iddia edilmiyor.

## Paket ve sınırlar

Çalışma paketinin 81 kimliği ve sırası aynı; yalnız bir ham metnin hash’i değişti. Diğer 80 ham metin ve havuzdaki diğer 627 ham metin aynı kaldı. İki incelemeci için P46 ZIP paketleri, bütün metinlerin okuyucusu, yalnız onarılan metni gösteren `degisen-metin.html`, UTF-8 TXT ve eski/yeni hash eşlemesi hazır. Eski metnin ofsetleri yeni Haziran metnine taşınamaz; denetleyici eski metinle yapılan değişikliği reddeder.

P45’teki Pardus tipografisi, Ubuntu anlatımı, imza biçimi ve cümle kurgusu notları korunur. P45’in Haziran için açtığı belirli aktarım engeli kapandı; P43’ten gelen dokuz kalite engeli duruyor. Havuz 572 ön aday ve 56 engelli kayıt içeriyor. Yayıncı başına panelde en fazla üç, bütün kümede aile başına bir ve sabit örnekleme sırası korunuyor.

Kapasite hâlâ 81/84: sohbet alanı 9/12, diğer altı alanın her biri 12/12. Kaynak edinimi bu tur yapılmadı. “Bir hata bulamadım gibi” mesajı, 81 belge için verilmiş kaynak kabulü, kişisel körlük beyanı veya morfolojik gold sayılmadı. Tarkan Özel ilk incelemeci ve Kurucu Mimar, Batuhan Saygın ikinci incelemeci olarak kaldı; kişisel alanlar doldurulmadı.

26 kontrol geçti: mevcut 14 kaynak teslimi kontrolü ve 12 yeni çıkarım/bütünlük kontrolü. Üç kaynak HTML’sinden yeniden üretim, bütün 628 adayın kaynak dilimleri, ofsetler, odak aralıkları, HTML metin eşitliği, UTF-8 ve ZIP içerikleri doğrulandı. Tarayıcı görsel denetimi veya yeni model başarımı ölçüldüğü iddiası yok.

P21, A1/A3, A2 eşikleri, bütün ID’ler, sözlük ve BPE sabittir. Sıradaki iş üç uygun sohbet kaynağı açığını kapatmak ve gerçek kaynak/kullanım/maruziyet kararlarını tamamlamaktır. Ardından nihai ham küme kilidi, bağımsız morfoloji incelemeleri, gold kilidi ve tek sabit P21 ölçümü gelir.
