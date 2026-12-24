# P24 — P21'i sabitleme ve A2/A3 geliştirmesine geçiş

P21, kullanıcının yön değişikliğiyle **S06E-P21-Stable-v1.0.0** olarak seçildi. A1 üzerinde yeni aday, istisna veya sözlük ekleyerek optimizasyon yapma döngüsü kapandı. Geliştirme artık aynı adaylar üzerinde daha iyi seçim ve güvenilir kabul/ret kararına odaklanıyor.

Mevcut sonuçlar tek başına aşırı öğrenmeyi kanıtlamıyor. Ancak aynı değerlendirmelerle birçok tasarım kararı verdik; bunların sonraki deneylerde bağımsız genelleme kanıtı sayılmaması gerekiyor. P22/P23'ün ortak ölçümde P21'i iyileştirmemesi de P21'i sabit karşılaştırma tabanı olarak seçmek için somut bir gerekçe. %90+ uzun vadeli hedef olarak kaldı; kabul kotası veya BPE'yi zorla azaltma şartı kaldırıldı.

## Sabitlenen davranış

`releases/p21-stable/lock.json` 166 ayrı dosyayı SHA-256 ile sabitler. A1 sözleşmesi 157 ortak dosyanın kimliğini içerir; diğer 9 dosya referans seçici/kapı ve giriş noktalarıdır. Aday üretimi, kök ve işlevli ek temsili, bütün 345.127 ID, sözlük, morfotaktik kurallar, BPE verisi, ham metin bölme ve sınır koruması korunmuştur.

Yeni genel giriş `turktokenizer.load_selected()` bu kilidi doğrular ve P21'i yükler. Kilitli bir dosya değiştiğinde sessizce farklı davranışla çalışmaz. P21 çıktısının yalnız sürüm/seçim üst bilgisi yenilenir; ID dizisi, metin aralıkları ve kararlar aynıdır. Eski model manifestlerindeki deneysel durumlar tarihsel kayıt olarak korunur; güncel kullanıcı seçimi ayrı `releases/selected.json` dosyasındadır.

Bu seçim, P21'in geçmişte bütün kalite koşullarını geçtiği anlamına gelmez. Eski P6, P21, P22 ve P23 girişleri ve makbuzları korunmuştur. Root README.md eski makbuz kapsamında olduğundan güncel kullanım README-STABLE.md dosyasına yazılmıştır. Yerel sürüm seçildi; paket deposuna veya uzak sunucuya yayın yapılmadı.

## A2/A3 için yapılan geliştirme

`a23/runtime.py` çalışan bir bileşen arayüzüdür. Varsayılan bileşenleri gerçek P21 modellerini kullanır ve P21 ile aynı çıktıyı verir.

| Katman | Geliştirilebilecek alan | Sabit sınır |
|---|---|---|
| A3 seçici | Mevcut adayların bağlama göre puanlanması | Yalnız değişmez kanonik anahtarlar ve ham bağlam alınır; aday veya fiziksel kök/ek ID'si üretilemez |
| A2 güven kapısı | Seçilmiş yolun kabulü, kalibrasyon ve ret eşiği | Seçilen yolu değiştiremez; aynı A3 model kimliğine ve A1 sözleşmesine bağlıdır |
| A1 ve kodlama | Bu çalışma yönünde sabit | Adaylar, temsil, sözlük, ID, BPE ve sınır korumaları değişmez |

Yeni A3 ile eski kapının yanlışlıkla kullanılması reddedilir. A2 kararın kopyasını alır; kapı içindeki bir değişiklik yayımlanacak yolu değiştirmez. Geçersiz puan boyutları, NaN/sonsuz puanlar ve hatalı güven çıktıları reddedilir. Öğrenilmiş kapı, arama/kodlama uygunluğu ile mevcut özel ad ve sınır korumalarını aşamaz. Bu sözleşmeler yazılım bütünlüğünü sağlar; seçilen adayın dilbilimsel doğruluğunu garanti etmez.

## Doğrulama ve başlangıç ölçümü

Kararlı giriş ve A23 başlangıç bileşenleri, 1.985 DEV cümlesindeki 23.119 birim ve 23.478 kaynak sözcükte P21'in kayıtlı kararlarıyla karşılaştırıldı. Aynı ID, aralık, aday önerisi ve kabul/ret kararları elde edildi.

| Aynı kaynak referansında ölçüm | P21 kararlı |
|---|---:|
| Doğru tam kaynak sözcük kabulü | 19.293 / 23.478 — %82,17 |
| Kabul edilen referans uyuşmazlığı | 174 |
| Kabulü belirsiz referans | 3 |
| Tam sözcük olarak BPE'ye giden | 3.898 |
| Ayrı aralıklara bölünen kaynak sözcük | 110 |

Son satırdaki 110 kaydın 2'sinde bazı MORPH alt aralıkları vardır; bunlar tam sözcük başarısı sayılmadı. BPE ve bölünmüş kaynak sözcük sayıları ayrı kategorilerdir. Referans yarı otomatik ve daha önce birçok kez incelenmiş geliştirme verisidir; bu tablo bağımsız insan doğrulaması değildir.

Sekiz katman sözleşmesi testi geçti. Ayrıca 80 biçimde gerçek A1 motoru ile sabit önbellek adayları karşılaştırıldı; 76 ek ham metin kayıpsız işlendi; bütün 345.127 ID ve 256 byte değeri doğrulandı. Reddedilen birimlerden MORPH ID sızıntısı sıfır. Tam korpus tekrarı sabit P21 aday önbelleğini kullanır; her biçimde yeni A1 araması yapıldığı iddia edilmez.

İlk doğrulamada tarihsel Windows yol ayırıcılarından kaynaklanan üç yinelenen dosya kaydı vardı. Aynı dosyalar tek göreli yol altında birleştirildi; son kilitle sekiz test ve tam karşılaştırma yeniden çalıştırıldı. İlk kayıtlar da results_architecture_p24 altında saklandı. A1 veya model içeriği değiştirilmedi.

## Bundan sonraki deney sırası

1. **A2'yi tek başına ölç:** P21 A3 ve adayları sabit tut. Yanlış kabul oranı ile doğru morfoloji kapsamını birlikte göster; eşit riskte karşılaştırmayı ve olasılık kalibrasyonunu incele. Puan farkını doğrudan doğruluk olasılığı sayma. Eşik seçimi ve değerlendirme belgelerini ayır.
2. **A3'ü sabit adaylarla geliştir:** Bağlam puanlamasını geniş TRAIN dağılımıyla eğit. Yalnız hata kuyruğu veya kabul edilmiş örneklerden öğrenme. Doğru adayın bulunduğu ve bulunmadığı durumları ayrı raporla; A1 boşluğunu yeni aday ekleyerek kapatma. Her yeni A3'ün gerçek tahminleriyle kendi A2'sini yeniden eğit/kalibre et.
3. **Deneylerin karşılaştırmasını sabitle:** Eğitim tarifi, veri özetleri, ölçüt ve deney sayısını sonuçlardan önce kaydet. Eski DEV/iç kümeleri regresyon verisi olarak kullan. Yeni bağımsız değerlendirme için belge ve içerik örtüşmesini denetle; son değerlendirme tasarımında kullanılmamış olsun. Kapalı TEST eşik veya özellik seçimi için açılmasın.
4. **Yeni çifti bütün hat üzerinde değerlendir:** A3 seçimi, A2 kabul riski, doğru kapsam, kayıpsız geri çözme, ID/sınır bütünlüğü ve çalışma maliyetini birlikte raporla. %90'a ulaşmak için eşiği zorlayarak kararlı sürüm seçimini değiştirme.

P23'ün etiket düzeltmeleri ve P22'nin yeni özellikleri bu geçişe eklenmedi. Ayrı bir veri politikası değişikliği yapılacaksa etkisi model değişiminden ayrılarak ölçülmeli. Bu turda yeni bir model eğitilmedi; sonuç, sabit ve doğrulanmış P21 ile A2/A3 geliştirmesinin çalışan başlangıcıdır.
