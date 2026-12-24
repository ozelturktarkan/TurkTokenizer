# P474 · Kişi, tür, bütün ve nesne

P465 planının son dört dalı bilinen TRAIN kayıtlarında incelenir. Girdiler (yerel kayıt) P435’ten gelen 51 cümlenin 748 birimini içerir. 44 cümlede 46 puanlanan konum var. Yedi cümle yalnız geçmiş bağlamı sağlar. 43 konum ranker_fit, iki konum fit ve bir konum threshold rolünde. Eşik seçimi yapılmaz. P286, P398 ve P473’ün kaynak kayıtlarıyla ajan taslakları ayrı tutulur.

| Dal | Ana konum | Ölçülen bağ |
|---|---:|---|
| K02.1 | 10 | Unvan ve ad çifti, aynı belgedeki soyadı tekrarı veya kesmeli ad ve komşusu |
| K02.2 | 10 | Ortak ad ile sağdaki ek, eylem veya ilgeç kanıtı |
| K06.1 | 7 | Örtük bütüne işaret eden sözcük ve ilişkiyi destekleyen ikinci adres |
| K06.2 | 9 | Belirtili nesneyi yöneten eylem, gerektiğinde eşgüdüm ya da zarf-fiil |

## Önceki metin ve tek cümle

Yerel koşulda yalnız o cümle görünür. Diğer koşulda aynı belgenin en çok dört önceki cümlesi, arada kayıt boşluğu yoksa kullanılabilir. İleri yönde ve belge dışına aktarım yoktur. Soyadı tekrarında unvanla desteklenen tek bir ön ad aranır. Önceki cümlede eşleşen iki farklı kişi varsa kural erteler. Örtük bütün için yalnız bir önceki cümleye bakılır.

İki ad ve beş parça örneği başka cümlede bir dayanak gerektirir. Bu yedi konum ana grubun içindedir. Tam eşleşme adres gerektirdiğinden yalnız tek cümleyi gören koşul bu yedi adresi üretemez. Fark, metin geçmişinin bu seçilmiş örneklerdeki katkısını gösterir. “Çelik kapılar” ile “Faruk Çelik” ve sonrasındaki “Çelik” ayrı konumlardır. “Yardım ister misin?” için tür adı dayanağı incelenir. P473’teki geçmiş zaman önerisi eski kayıtta kalır.

P398’den “bir kısmı ise” için ilk “bölümü” ve “bankacıların” birlikte aranır. “Bunun bir bölümü” ile “bankacıların bir bölümü” iki açık tamlayan kontrolüdür. “Başvuru” ve “posta” sözcükleri kişilerin dolaylı ipuçlarıdır. Bunların adresini bulmak kişilerin kimliğini veya “Bunun” zamirinin nihai göndergesini çözmez. Parçayı yöneten fiil aranırken “daralttığınızda” gibi bulunma ekli fiilimsiler korunur. “Gizleyerek vermeyi” için ana bağ “vermeyi”, ikincil bağ “gizleyerek” olur.

Sekiz karşı örnek üç araç adı, bir vakıf adı, bir yayın başlığı, tek başına bir meslek adı ve iki teknik tamlamadan oluşur. Bu seçili dört dalda öneri beklenmez. P416’nın üç yazım ve 52 aday eksikliği adresi tüm cümlelerde dışlanır.

## Sınırlar

Öneriler P21’in aynı adayları ve sözcük sınırlarıyla üretilir. P453 önbelleği kullanılır. Eksik yazımlar donmuş motorla sorgulanır. Beklentiler (yerel kayıt) ölçümde açılır. Kural, konum kimliğiyle karar vermez. Unvanlar, malzemeler, hava olayları, yüklemler ve dar anlam kümeleri elle seçilmiş geliştirme ipuçlarıdır. Bu sınırlı gruplardan genel başarı çıkarılamaz.

İlişki için dal, alt tür, birincil ve varsa ikincil adres birlikte aranır. “Mumcu’ya” gibi adaysız biçimlerde metinsel bağ, fiziksel yoldan ayrı ölçülür. Adayı olan her adresin doğru okuması doğrulanmış sayılmaz. Kaynak anahtarı, mevcut tercih yolu ve tek desteklenen yol ayrı gösterilir. Hedef dışı öneriler saklanır.

P473’ün 469 birimi ve 40 puanlanan konumu korunur. “Arttırdım” için nesne ve kalıplaşmış eylem, üç hazırlanma biçimi için kişi, durum değişimi ve edilgen rakip birlikte değerlendirilir. Ek ipucu önceki kararı düzeltmiş sayılmaz. P21, eğitim etiketleri, üretim ve kapalı TEST korunur. A1–A2–A3 eğitimi veya kalibrasyon yapılmaz.
