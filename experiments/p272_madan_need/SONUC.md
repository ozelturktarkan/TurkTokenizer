# P272 · Gerek görmemek, yapmamak anlamına gelir mi?

15 Aralık 2026 · [İnceleme kartları ve tam anahtarlar](INCELEME.md) · Beş öneri (yerel kayıt) · [Özet](summary.json) · [Makbuz](receipt.json)

**“Bir işi yapmaya gerek duymamak” tek başına o işin yapılmadığını göstermez.** Beş TRAIN konumunda da olumsuz zarf-fiil öneriyorum. Dördünde “duy + madan”, birinde “gör + meden” yolu var. Her cümlede olumsuzluğun kapsamını, gerekli görülmeyen işin durumunu ve ana yüklemin ne bildirdiğini ayrı kaydettim.

## Üç soru, beş cümle

| Konum | Ne gerekli görülmüyor? | Ana yüklem ne bildiriyor? | Hangi sonuç açık kalıyor? |
|---|---|---|---|
| R025 · gerek duymadan | Sınırlı kullanıcının sürücü yüklemesi için yükseltilmiş izinler | Metin, bunu sağlayan ilkeyle ilgili yordamları tanıtıyor. | Kullanıcı sürücüyü yükledi mi, izin kullandı mı? |
| R026 · gerek duymadan | Aygıt yüklemek için yükseltilmiş haklar | “Yükleyebilirler” bir olanak bildiriyor. | Yükleme yapıldı mı, kullanıcılar bu haklara sahip mi? |
| R027 · ihtiyaç duymadan | Ajansın haberde ara başlık kullanması | Yazar, sözlerin haberin sonunda gizlendiğini öne sürüyor. | Ara başlığın kullanılmadığı seziliyor. Haberin tamamı hakkında kesin bilgi yok. |
| R028 · gerek duymadan | Başka bir bölgeye gitmek | “Yapıp kaçtı” olayları geçmişte gerçekleşmiş olarak aktarıyor. | O sırada bölge değiştirilmediği seziliyor. Sonraki hareketlerin kapsamı bilinmiyor. |
| R066 · gerek görmeden | Beyaz Diş’in önceden uyarması | “Yapacaktı ki” yaklaşan bir eylemi, “çakılıp kaldı” kesintiyi bildiriyor. | Uyarının atlandığı seziliyor. Hamlenin yarıda kalması ayrı bir bilgi. |

### Bir eylemin gerekliliği ve gerçekleşmesi

R066’da “uyarmaya bile gerek görmeden” sözünü iki parçaya ayırabiliriz. **Uyarmaya** değerlendirilen işi gösteriyor. **Gerek görmeden** o işin gerekli sayılmadığını anlatıyor. Uyarının atlandığı yorumu bağlamda güçlü. Hamlenin tamamlanmadığını ise cümlenin devamından öğreniyoruz.

R026’da yükleme olanağını görüyoruz. R027’de yazar bir eylemin gerçekleştiğini aktarıyor. R066’da hareket yarıda kalıyor. Üç cümlede aynı zarf-fiil yolunu önerebilmemiz, ana eylemin sonucunun değişebildiğini gösteriyor.

### Aynı belgedeki iki anlatım

R025 ve R026, 2.1 belgesindeki farklı cümleler. İlkinde “yükseltilmiş izinlere” ile “sürücüleri yüklemesini sağlayan ilke”, ikincisinde “yükseltilmiş haklara” ile “aygıtları yükleyebilirler” birlikte okunuyor. Aynı “gerek duymadan” öbeği farklı yapılara bağlanıyor. İki konumu ayrı kaydettim ve aynı belgedeki yakın anlatımları tek karşılaştırma grubunda tuttum.

### Aynı sözcük, farklı görev

R067’de **zarar görmeden** zarara uğramamayı anlatıyor. Burada gereklilik değerlendirmesi yok. R074’te **gerek kalmadan** koşulların başka bir eylemi gerektirmediğini bildiriyor. R066’da ise anlatıcı, uyarıyı gerekli görmeyen özneyi açıkça belirtiyor. R067 ve R074 yalnız karşılaştırma için kullanıldı. İkisine de yeni hedef atanmadı.

## Sonraki incelemelerde kullanılabilecek ölçüt

Önce “duymak” ve “görmek” fiillerinin hangi sözcüklerle birlikte anlam kazandığını belirle. Sonra kimin neyi gerekli gördüğünü, söz konusu işin yapılıp yapılmadığını ve ana yüklemin kipini ayrı kaydet. **Bir eylemin atlandığı yorumunu yalnız “-madan / -meden” ekinden çıkarma.** Bu ölçüt bir ajan taslağı. Modelde otomatik kural olarak uygulanmadı.

## Aday ve kayıt denetimi

Her konum için önce karşı yorumu (yerel kayıt) yazdım. Önceki etiketler biliniyordu. İnceleme verisi (yerel kayıt) P266’daki ilk notları, maddelerin kaynak sözcük aralıklarını ve iki karşılaştırma konumunu içeriyor. Beş cümle dört belgeden geliyor.

P15 kaynak listeleri ve P21 eğitim aralıklarında kayıtlı `VN_MA + CASE_ABL` yolu ile önerilen `CONV_MADAN` yolu mevcut. İki yolda da kök, tür, kök kimliği ve yüzey aynı. R066’da P15’in “görme” sıfatıyla başlayan üçüncü seçeneği P21’de yok. “Uyarmaya gerek görmek” yorumu için gereken iki fiil yolu mevcut olduğundan yeni aday üretilmedi.

[P271’deki](../p271_cignemeden_shared/SONUC.md) 27 öneriyle birlikte ilk 50 konumun **32’si için ajan önerisi var, 18’i açık**. Açık konumların 15’i anlam ayrımıyla ilgili. B05’in kökü, B06’nın öznesi ve R023’ün tabanı da açık kaldı. Sayılar doğruluk ölçümü sağlamıyor. Kaynak etiketleri, eğitim maskesi, P21, A1 sözleşmesi ve A2/A3 korundu. Deney, eğitim veya puanlama başlatılmadı. Kapalı TEST açılmadı.

## P273 önerisi

R074, R076, R078 ve R079’da “gerek kalmadan” ile “zorunda kalmadan”ı karşılaştıralım. Gereksinimi ortadan kaldıran koşulu, zorunluluğu kimin taşıdığını ve ilgili eylemin yapılıp yapılmadığına ilişkin kanıtı ayrı inceleyelim.
