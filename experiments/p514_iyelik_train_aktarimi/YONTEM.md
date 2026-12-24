# P514 · Ölçüm yöntemi

## Girdiler ve ayrım

P510’un 807 adresi, 538 yazımın bütün tekrarlarını silmeden, tam cümle kimliği ve sözcük sırasıyla dışarıda tutulur. Bu adreslerden hiçbiri kişi ipucu almaz. P513’ün üç ertelemesi, 231 kişi çifti ve 69 doğru önerisi eski hâliyle korunur. Koruma grubu ile kişi çiftleri örtüşebilir.

1. P508’den 66.417 yazımın önbelleği okunur. Yalnız araması tamamlanmış aday kümeleri kullanılır. P15 TRAIN’in 27.512 cümlesinde karar işlevleri yalnız ham sözcükleri, hedef sırasını ve aday anahtarlarını alır.
2. P510–P513 kişi kuralları değiştirilmeden sırayla çağrılır. Yakınlık, önceki karar, ham ek ipucu ve birleşik karar kaydedilir. P513, önceki bir kararı değiştiremez. Ek ipucu yalnız uygun ertelemelere üçüncü tekil önerebilir.
3. Sıkıştırılmış iz ve aday çiftleri kapatılıp özetleri kaydedilir. Ardından P435’teki kaynak yolları ve kayıtlı önerilerle karşılaştırılır. Cümle sırası ve ham sözcükler iki dosya arasında doğrulanır. P435’in 300.059 karşılaştırılabilir konumunun 807’si dışarıda kalır. 32.385 eski önerinin 89’u ve 28.946 doğru önerinin 69’u bu adreslerdedir.

## Kişi çiftinin tanımı

Yalnız bir `POSS_` olayı bulunan iki özgün anahtarda `POSS_2_SING` ve `POSS_3_SING` yer değiştirebilir. Kök, tür, diğer olaylar, sıraları, her ara çıktı ve son tür aynı olmalıdır. Yüklemdeki `AGR_2_SING` ve çokluk eki bu ölçüme girmez.

Kuralın hedefi son türü ad olan ve iyeliği tek dış hâlin izlediği zincirdir. Aynı yazımda birden çok uygun çift varsa tümü birlikte değerlendirilir. Bir konum bir kez sayılır. Tam anahtarlar eşleştikten sonra önceki kurallara kök ve son iki olaydan oluşan ad görünümü verilir. Bu görünüm bir P21 adayı olarak eklenmez. Doğrudan ad, çoğul ad ve diğer zincirler ayrı satırlarda raporlanır. Özellikle türemiş adlar ve fiilimsilerdeki aktarım ayrıca yorumlanmalıdır.

Ana karşılaştırma için özgün kaynak anahtarı uygun çiftin üyesi olmalıdır. İyelik kişisinin tek başına örtüşmesi bu koşulu karşılamaz. Eksik kaynak yolu, zinciri kapsam dışı çift, başka yoldaki çift, çift yokluğu ve uygun olmayan sınır veya etiket ayrı sayılır. Ana küme dışındaki ikinci tekilden üçüncüye işaretler ayrıca incelenir. Bir ipucu tam çözümleme ya da model seçimi sayılmaz.

## Paydalar ve tekrarlar

İki kaynak kişisi için ayrı ayrı doğru yön, yanlış yön ve erteleme toplamı örnek sayısına eşittir. Kapsam, kişi önerilenlerin tümüne oranıdır. Yanlış yön hem tüm uygun örneklere hem de yalnız öneri verilenlere bölünür. Payda sıfırsa oran verilmez. P512’deki riskler, ek bağlamla gelenler ve engellenmiş ipuçları ayrılır.

İlk ölçüm 807 adres dışındaki bütün uygun konumları içerir. İkinci ölçüm P508’deki gibi 807 ile ortak cümle imzasını veya Türkçe küçük harfe çevrilmiş cümleyi, aynı hedef ve iki yanda üçer sözcükten oluşan pencereyi ve işaretlenmiş çapraz iç grupları çıkarır. Kalanlarda cümle imzası ve yuva ya da normalleştirilmiş cümle ve sıra tekrarlanırsa ilk kayıt tutulur. Bu süzgeç belge bağımsızlığı sağlamaz.

Çalışma mevcut TRAIN üzerindeki iç geliştirme denetimidir. Kaynak etiketleri kesin insan doğruluğu anlamına gelmez. P21, eski öneriler, üretim, sözlük ve etiketler değişmez. Model puanlama, eğitim, kalibrasyon, ağ erişimi, DEV ve kapalı TEST kullanımı yoktur.
