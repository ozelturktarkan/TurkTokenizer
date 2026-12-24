# P306 · “Konuşma Tanıma” ve “Tanımla” adlarının çekimi

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Dokuz kaynak etiketinin tamamı bağlama uyuyor. P21 dokuzunda da aramayı sıfır adayla tamamlamış.** Bu adresleri aday kapsamı incelemesine ayırdım. A3’e seçim hatası yazmadım.

| Öbek | Sayı | Son sözcüğün kaynak çözümlemesi | Cümledeki görev |
|---|---:|---|---|
| Konuşma Tanıma’yı | 5 | tanı + ma + yı | Tıklanan, açılan veya kullanılan özellik |
| Konuşma Tanıma’da | 1 | tanı + ma + da | Mikrofonun kullanılacağı ortam |
| Konuşma Tanıma’nın | 1 | tanı + ma + nın | Komutları tanıyan özne |
| Tanımla’yı | 2 | Tanımla + yı | Tıklanan düğme |

Dokuz farklı cümle aynı teknik belgeden geliyor. Yedi belirtme, bir bulunma ve bir ilgi eki var. İlk yedi konumda ek iki sözcüklü adı kapsıyor. Son ikisinde yalnız “Tanımla”yı kapsıyor. İnceleme kaydında (yerel kayıt) adın, kesmenin ve ekin konumları ayrı tutuldu.

## Aynı ekin bağlandığı farklı adlar

> Konuşma Tanıma’yı tıklatıp açın.

“Tıklatıp” ve “açın” aynı özelliğe yöneliyor. Diğer dört belirtme örneğinde özellik “kullanarak”, “kullanabilirim” ve iki kez “kullanma” ile bağlantılı. “Konuşma Tanıma’yı kullanma komutları” içinde iki eylem adı yan yana geliyor. İlki özellik adının parçası, ikincisi bu özelliğin kullanımını anlatıyor.

> Adı değiştirmek için Ad kutusuna yeni bir ad yazın ve Tanımla’yı tıklatın.

Burada “yazın” ve “tıklatın” talimat veriyor. “Tanımla” tıklanan öğenin etiketi. İki örneğin arasındaki [Desen kayıtları](DESENLER.md) aynı yapıyı destekliyor. [Desen kayıtları](DESENLER.md) örneğinde emir bu kez tanımla- fiilinin kendisinde.

## P21’de iki ayrı engel

| Aile | Sabit kaynaklarda gözlenen koşul |
|---|---|
| **Tanıma** | [Kesme kuralı](../early/P021/surface_candidates_p21.py) özel ad kökü arıyor ve kesmeden önce kökten sonra yalnız sayı veya iyelik eklerine izin veriyor. Kaynaktaki `tanı/VERB + VN_MA` yolu fiilden ad türetiyor. “Tanıma” yüzeyli bağımsız kök kaydı da yok. |
| **Tanımla** | Sözlük dökümünde (yerel kayıt) “Tanımla” yüzeyinin tek kökü 59098, türü VERB. [Ad okuması kuralı](../early/P011/grammar_p11.py) ad ve sıfat köklerinden özel ad seçenekleri oluşturuyor. Bu fiile karşılık gelen PROPN kaydı yok. |

P21’in boşluk kayıtları (yerel kayıt) dokuzunda da `NO_NATIVE_PATH`, sıfır aday ve tamamlanmış arama bildiriyor. Kurtarma kaydı yok. Tablodaki açıklamalar kilitli kaynak kodu ve sözlük incelemesine dayanıyor. Yalnızca kesmeyi kaldırmanın etkisini ölçen bir deney yapılmadı.

## Yeniden eğitim için çıkarım

[Desen kayıtları](DESENLER.md) frekans dökümünde aynı `tanı/VERB + VN_MA + CASE_ACC` anahtarına sahip. Birincisinde P15 ayrıca `Prop` işareti taşıyor. Yazılış, adın sınırı ve söz dizimindeki görevi bu farkı geri getiriyor. Gelecekte eğitim verisi hazırlanırken bu bilgileri anahtarla birlikte saklamak yararlı olur.

Aynı belgede kesme işaretiyle birlikte `Inf2` ve `Prop` etiketi taşıyan 25 örnek var. Yedi “Tanıma” çıkarılınca kalan 18 örneğin 16’sında sıfır aday var. İki “Açma” örneğinde aday bulunuyor, ancak kaynak köküyle eşleşmiyor. Bu dağılım belge içi karşılaştırmadır.

## Kayıt ve devam

[D220–D229](DESENLER.md) ile arşiv 25.412 adrese ve 229 karta ulaştı. İncelenen 264 adresin 233’ü yeni. Dokuz hedef iç eğitimde yer alıyor. İç değerlendirme, CALIB ve DEV hizalamalarında bu kesmeli hedefler yok. Bağlam yorumları ajan taslağıdır. Etiketler, P21 ve kilit korunmuştur. Deney başlatılmadı ve kapalı TEST açılmadı.

P307 için [Desen kayıtları](DESENLER.md) kaydını öneriyorum. İki “Aç’ı tıklatın” cümlesi aynı metni tekrarlıyor. Dört adres, üç farklı cümle var.
