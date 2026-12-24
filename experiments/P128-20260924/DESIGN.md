# P128 — Koşullu, somut adaya bağlı YÖNT

Kısıt optimizasyonu / biçimsel dilbilgisi uzmanı, morfoloji uzmanı ve muhalif incelemesiyle hazırlanmış ilk Rust çekirdeği. Yeni dil anlama başarısı iddiası değildir.

## Matematik sözleşmesi

Her sözcük i için donmuş aday havuzu C_i ve seçilmiş aday c_i∈C_i vardır.
Bir tam plan P, bu seçimler ile kenarları birlikte içerir.
Her kenar e=(i,c_i,j,c_j,ilişki,cümlecik,kural) biçimindedir.
Aynı sözcük plan boyunca yalnız tek adaya bağlanır.
Gen kısıtı bir adaydan, iyelik kısıtı başka adaydan alınarak birleşik aday yaratılamaz.

F_G0(x,C)={P : bütün raw içerik kapsanmış ve G0 kısıtları birlikte sağlanmış}.
Q(P)=(yüklem_indeksi,yüklem_kökü,özne_indeksi,nesne_indeksi,açık_tamlayan_çifti).
Koşullu cevap yalnız aday araması ve plan taraması tam, F boş değil ve
|{Q(P):P∈F_G0(x,C)}|=1 olduğunda verilir.

Bu önerme gerçek yorumun C içinde olduğu veya G0'ın cümleye uygun olduğu garantisini vermez.
Tam morfolojik çözüm birliği, anlamın doğruluğu ve gerçek dünyada olayın olması farklı iddialardır.
Tanık plan yanıtla ayrı alanlardadır. Her tanık fiziksel raw codepoint span'ını, canonical key'i ve kaynak puanı taşır.
Aday puanları korunur fakat düşük puanlı alternatifler atılmaz.

## G0 kapsamı

Tek olumlu etkin basit geçmiş fiil; açık Nom özne + Acc nesne.
İsteğe bağlı tek Gen tamlayan, seçilen nominal başta uyumlu POSS gerektirir.
Kişi eşitliği; 1/2 kişide sayı eşitliği. 3. kişide sayı zorlanmaz.
Bu daraltmalar genel Türkçe grameri değildir; örneğin yalın nesne ve gizli özne Türkçede geçerli olsa da burada çözümlenmez.
Gizli iyelik sahibi çözülemez; sözdizimsel özneye otomatik semantik Agent adı verilmez.
Çerçeve listesi eski ajan yazımı, eksik, negatif kısıt olarak baseline'a uygulanmayan listedir.

Bütün token dışı raw aralıkları yeniden kontrol edilir. Kelimeler arasında boşluk gerekir; yalnız tek sonda nokta izinlidir.
Böylece desteklenmeyen yan cümle veya alıntı sessizce kesilip çözülemez.
Desteksiz adaylar görünür biçimde ayrıca listelenir; gramer içindeki oybirliği bunları yanlış ilan etmez.

## Algoritma ve maliyet

Başlangıç yöntemi exact DFS; skor, top-k, beam, mesafe budaması yok.
Üst sınır yaklaşık ∏|C_i| aday ataması; logaritmik çözüm iddiası yok.
Kaynak veya node bütçesi eksikse INCOMPLETE; bulunan en iyi plan kesin sonuç değildir.
Sıfır plan NO_G0_PLAN; doğal cümlenin dilbilgisel olarak yanlışlığı değildir.
Gelecekte hızlandırma ancak aynı plan/yanıt kümesini koruyan doğrulanmış yapı üzerinden yapılabilir.

## Entegrasyon ve denetim

P119 rlib doğrudan bağlanır; P21 seçimi, model f32 ağırlıkları, IDs ve kararlı dosyalar değişmez.
Üretim motoru Rust'tır; Python yalnız mevcut controller ve mühendislik ölçüm sürücüsüdür.
Yan katman hatası baseline analizini aynen döndürür.
Sentetik fixture API'sinde native yüzey–aday kökeni çağıranın varsayımıdır; native analyze bunu P119'dan türetir.
Bağımsız oracle rolleri önce, aday kombinasyonlarını sonra tarar.
Kaynak incelemede bulunan raw kapsama ve tanık/cevap karışması açıkları deney öncesi kapatıldı.

Küçük modellere değer önerisi sonraki aşamada gösterilmeli: bu bağlı ilişkileri tüketen bir mekanizma, aynı bilgiye sahip BPE kontrolü, eşit hesap bütçesi ve tasarımda kullanılmamış anlam ayrımları.
Eski P127 yardımcı etiket deneyindeki olumsuz sonuç değişmez.
