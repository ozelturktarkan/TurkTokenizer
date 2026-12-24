# P465 sonrası · 36 dal için dokuz çalışma paketi

P465’in 36 karşılaştırma konumu bu 36 daldan ayrı sayılır. Bu plan deney başlatmaz. P466 ve sonraki numaralar öneridir. Her koşunun ardından bekleyen dalları güncelle.

| Öneri | Ortak inceleme | Dallar |
|---|---|---|
| P466 | Arayüzde ad sınırı ve komut | K07.1 · K07.2 · K07.3 · K07.4 |
| P467 | Kişi, konuşan ve sahip | K05.5 · K09.1 · K09.2 · K09.5 |
| P468 | Zaman bağı ve ad öbeği | K12.1 · K12.2 · K14.1 · K14.2 |
| P469 | Ayrılma, zaman ve koşul | K13.1 · K13.2 · K13.3 · K13.4 |
| P470 | Koşul ve birleşik yüklem | K09.3 · K10.1 · K10.2 · K13.5 |
| P471 | Derece, karşılaştırma ve kapsam | K01.2 · K01.3 · K15.4 · K18.3 |
| P472 | Yüklem ve niteleme | K16.1 · K16.3 · K16.4 · K15.1 |
| P473 | Geçmiş olay ve çatı | K09.4 · K17.1 · K17.2 · K17.3 |
| P474 | Gönderge ve parça ilişkisi | K02.1 · K02.2 · K06.1 · K06.2 |

## Ortak ölçüm

Her pakette adayları bir kez oku. Her dalın hedefini, olumlu örneğini, karşı örneğini ve beklenen işaretlerini önceden kaydet. Tek bir örneğin dört dalı birden doğruladığını varsayma. Aynı konumun tekrarını ayrıca bildir.

Her dal için ayrı ayrı aday varlığı, öneri, doğru bağ, yanlış bağ, erteleme ve önceki kontrollerde kayıp say. İlişki dallarında aday seçimi puanlama. Yalnız tasarlanmış örnek varsa bunu ayrıca belirt. Anlam veya gönderge kanıtı eksikse ilgili dal açık kalır. Bir dalın örnek eksiği diğer üç dalın sonucunu engellemez.

P416 aile kartları aday arama havuzudur. Dal hedefi başına konum sayısı değildir. Üç yazım ve 52 eski aday eksikliği ayrı kalır. P438 ölçütlerini uygula. Eğitim veya kapalı TEST bu planın parçası değildir.

Makinece okunabilir plan (yerel kayıt) · Önceki 62 dal (yerel kayıt)

## P466 · Arayüzde ad sınırı ve komut

Etiket ve araç adının sınırı, sağdaki hâl ve yönetici yüklem. Tıklanan etiket ile doğrudan emri, ilgi yönü ile bulunma görevini ayır. P406–P412 ve P453–P454 kayıtlarıyla başla.

- **K07.1 · Seçilen etiket** — Etiket aralığını işaretle. Tıklama eyleminin nesnesini doğrudan emirden ayır.
- **K07.2 · İşlem ortamı** — Önce aday varlığını ayır. Araç içinde yürütülen işlemi fiziksel yer yorumuyla karşılaştır.
- **K07.3 · Araca bağlı tamlayan** — “Ekran Okuyucusu’nun” gibi bir adın bitişini tespit et ve sonraki başa ilgi yönünü bağla.
- **K07.4 · Doğrudan yönerge** — Yönerge yükleminin muhatabını, tıklanacak düğmeyi ve alıntılanan komutu ayır.

## P467 · Kişi, konuşan ve sahip

Özne, açık tamlayan, kişi ve kip ekleri. Ben ve benim ile sen ve senin karşıtlığını koru. Örtük sahibi açık zamirle aynı güven düzeyinde puanlama.

- **K05.5 · İkinci kişi iyeliği** — Açık ikinci tekil sahibi ve örtük muhatabı ayır. Üçüncü kişi ve ilgi okumasını karşılaştır.
- **K09.1 · Birinci tekil istek** — Konuşan eyleyiciyi istek yüklemine bağla. Ad yüklemi rakibini koru.
- **K09.2 · Ad yüklemi** — Özne ile ek fiili aynı tümcede eşleştir. Birinci tekil iyelikle karşılaştır.
- **K09.5 · Birinci tekil iyelik** — Konuşanı sahip olarak bağla. “Benim” ile “ben” ayrımını kişi ve yüklem düzeyinde denetle.

## P468 · Zaman bağı ve ad öbeği

Yakındaki yüklem, eylem çerçevesi ve ad başı. Ad ve sıfat köklerini, sıralı eylemi ve ölçülen adı ayrı sınayarak P340 ile P357–P359 kayıtlarını kontrol et.

- **K12.1 · Geniş zamanlı zarf-fiil** — Eylemin gerektirdiği tamamlayıcılarla zaman bağını kur. “Sorunları giderken” yazım kontrolünü ayır.
- **K12.2 · Ad veya sıfatla durum** — Durum yüklemi ve zaman bağını doğrula. Eylem köklü zarf-fiille karşılaştır.
- **K14.1 · Eylem zinciri** — İki eylemin öznesini ve ardışık veya birleşik hareket anlamını doğrula.
- **K14.2 · Ad öbeği başı** — Ölçü veya niteleyicinin hangi ad başına bağlandığını bul. Eylem zincirini karşı örnek olarak tut.

## P469 · Ayrılma, zaman ve koşul

Önce kapsamı, ayrılma tümleci ve yan cümlenin yüklemi. P413 kayıtlarında zaman, yapılmayan iş ve ön koşulu birbirine aktarma. K13.5 için çapraz kontrol ayır.

- **K13.1 · Eylem adı ve ayrılma** — Zaman dayanağını ve önce sözcüğünün kapsamını aynı öbekte doğrula. Bağımsız zarf-fiille karşılaştır.
- **K13.2 · Ayrılma tümleci** — Ayrılma isteyen yüklemi ve eylem adının kaynak görevini birlikte denetle.
- **K13.3 · Yapılmadan gerçekleşen iş** — Atlanan iş ile yapılan işi bağla. Zaman ve ön koşul okumalarını ayır.
- **K13.4 · Olumsuz ön koşul** — Koşula bağlı sonucu ve gerekli eylemi bul. Olumsuzluğun kapsamını denetle.

## P470 · Koşul ve birleşik yüklem

Yan cümle, mastar, yardımcı fiil ve olumsuzluk kapsamı. Koşul, zorunluluk ve kaçınılmazlık anlamını ayrı ölç. K10.1 yalnız ilişki bildirir.

- **K09.3 · Koşullu eylem** — Koşul yan cümlesinin yüklemini ve sonucunu ayır. Bağlayıcı kullanımları ayrıca izle.
- **K10.1 · Zorunluluk ilişkisi** — Mastarı, eyleyiciyi ve zorunluluk anlamını birlikte kaydet. Yalnız ilişki çıktısını değerlendir.
- **K10.2 · Birleşik yüklemin fiili** — Bütün yüklemi bağımsız ad ve fiil birleşiminden ayır. Tek tek yüzey ezberleme.
- **K13.5 · Kaçınılmazlık kalıbı** — İkinci yüklemin olumsuzluğunu ve kaçınılmazlık anlamını birlikte incele.

## P471 · Derece, karşılaştırma ve kapsam

Niteleyicinin başı, karşılaştırılan ögeler ve eşgüdüm sınırı. K01.3 ile K18.3 yalnız ilişkidir. Eşitlik ekini tarz zarfından, iki yerel dereceyi ortak kapsamdan ayır.

- **K01.2 · Derece zarfı** — Derece alan sıfatı, eylemi ve birleşik yüklemi ayrı işaretle. “Çok taciz ediyorlar” örneğini kontrol olarak tut.
- **K01.3 · Karşılaştırma bağı** — “Çekmekten çok” bağlamında iki seçeneği bul ve karşılaştırma olmayan ayrılma örnekleriyle sınırını ölç.
- **K15.4 · Eşitlik hâli** — Karşılaştırma ölçüsünü ve ilişkinin görevini doğrula. Türemiş zarf ve sıfatla karşılaştır.
- **K18.3 · Dar kapsam** — “Hiç hareketsiz ve öyle korkutucu biçimde” örneğinde iki derece ifadesinin kapsamlarını ayrı kaydet.

## P472 · Yüklem ve niteleme

Bağımsız yüklem, adlaşmış yan cümle ve nitelenen baş. K16.2 önceki kontrol olarak kalsın. Yoksunluk anlamını yalnız sıfat türünden çıkarma.

- **K16.1 · Gelecek zaman yüklemi** — Bağımsız yargı sınırını ve gelecek zaman anlamını birlikte doğrula.
- **K16.3 · Adlaşmış gelecek içerik** — İçerik isteyen adı ve yan cümlenin sahibini belirle. Bir adı niteleyen okumayla karşılaştır.
- **K16.4 · Diğer sıfat-fiil** — Sıfat-fiili ve nitelediği başı belirle. Adlaşmış bir fiilimsi ile ayrımı denetle.
- **K15.1 · Yoksunluk sıfatı** — Yoksunluk anlamını ve niteliğin taşıyıcısını ayır. Aynı fiziksel yolun farklı yorumlarını koru.

## P473 · Geçmiş olay ve çatı

Yerel yüklem, eyleyici ve etkilenen katılımcı. Geçmiş zaman tek başına çatı kanıtı vermez. Ettirgen, edilgen ve dönüşlü adayların varlığını ayrı ölç.

- **K09.4 · Geçmiş eylem** — Olayın zamanını ve yerel yüklemi birlikte doğrula. Ad ve ek fiil rakiplerini karşılaştır.
- **K17.1 · Ettirgen** — “Koltuğu kıpırdattı” gibi örneklerde ettireni ve etkilenen varlığı belirle.
- **K17.2 · Edilgen** — Etkilenen katılımcının öne çıkışını ve edilgen çerçeveyi incele. Aday eksikliğini ayır.
- **K17.3 · Dönüşlü** — Öznenin etkilenmesini ve ek sınırını denetle. Dönüşlü yol adaylarda yoksa seçiciden bekleme.

## P474 · Gönderge ve parça ilişkisi

Metin içi gönderge, öbek sınırı ve nesneyi yöneten fiil. Kişi ve tür adını, bütünün parçası ile ayrı nesneyi iki alt grupta incele. Belge dışından gönderge taşıma.

- **K02.1 · Özel ad** — Aynı metindeki göndergeyi unvan ve çok sözcüklü ad sınırıyla doğrula. Araç adını ayrı tut.
- **K02.2 · Tür adı** — Cümle başındaki ortak adı gerçek kişi veya kurum göndergesinden ayır.
- **K06.1 · Bağlamdan tamamlanan iyelik** — Örtük bütünün kimliğini ve parça ilişkisini metin boyunca izle.
- **K06.2 · Parçanın belirtme hâli** — Ayrı parçayı yöneten fiili ve belirtme görevini bul. Özne olan parçayı koru.
