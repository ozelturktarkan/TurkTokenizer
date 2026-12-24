# P309 · “Grup İlkesi Nesne Düzenleyicisi” adının on kullanımı

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Cümleler ve gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Sayılar](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**On kaynak etiketinin tamamını korumayı öneriyorum.** Dört sözcüklü adın sonundaki **-si** her kullanımda kalıyor. Hâl eki bu bölümden sonra geliyor ve bütün araç adının cümledeki görevini gösteriyor.

| Son sözcük | Sayı | Öbekteki görev | P21’in sunduğu yol sayısı |
|---|---:|---|---:|
| Düzenleyicisi | 1 | Yalın, “açılır”ın öznesi | 10 |
| Düzenleyicisi’ni | 6 | Belirtme, yapılan işin nesnesi | 0 |
| Düzenleyicisi’nde | 2 | Bulunma, ayarların veya dalların bulunduğu ortam | 0 |
| Düzenleyicisi’nin | 1 | İlgi, “yapılandırılmış olduğu” yan cümlesinin öznesi | 0 |

On adres tek teknik belgeye ait. İki “açın” yönergesi aynı metni tekrarladığı için dokuz farklı cümle var. P308’de üç yükleme ilişkin inceleme ayrı kayıtta kaldı.

## Ek sınırını gösteren ardışık cümleler

> Grup İlkesi Nesne Düzenleyicisi’ni açın.  
> Grup İlkesi Nesne Düzenleyicisi’nde, iki Yönetim Şablonu dalı vardır.

[Desen kayıtları](DESENLER.md) arasındaki fark sonda. İlkinde araç açılıyor, ikincisinde aynı aracın içinde nelerin bulunduğu anlatılıyor.

- **düzenle + yici** fiilden araç adı oluşturuyor.
- **-si** tamlamadaki üçüncü tekil iyelik biçimi. Yalın “Düzenleyicisi açılır” örneğinde de var.
- **-ni, -nde, -nin** sırasıyla belirtme, bulunma ve ilgi ekleri. Kaynak etiketinde adın çekimini gösteriyorlar.

“Düzenleyicisi’nin yapılandırılmış olduğu bir ağda” örneğinde adın ilgi eki “olduğu” üzerindeki iyelikle ilişkili. “Ağda” ise bulunma eki taşıyor.

## P21’in aday kapsamı

Yalın biçimdeki on adaydan biri kaynağın `düzenle/VERB + V_AGENT + POSS_3_SING` yoluyla tam eşleşiyor. İki kesmesiz [Desen kayıtları](DESENLER.md) örneğinde bu yolun belirtme ekli karşılığı da var. “Geçiş tablosu düzenleyicisini açın” bunlardan biri.

Kesmeli üç yazılışın her birinde önbellek (yerel kayıt) iki ilk çözümleme kaydetmiş. Seçiciye ulaşabilecek son yol sayısı üçünde de sıfır. **Dokuz konumda NO_NATIVE_PATH** doğrulandı. Bu adreslere A3 seçim hatası yazılmadı.

[Kesme kuralı](../early/P021/surface_candidates_p21.py) özel ad kökü arıyor ve kök ile kesme arasındaki ekleri sayı ve iyelikle sınırlıyor. “Düzenleyici” ve “Düzenleyicisi” yüzeyleri için doğrudan sözlük kökü yok. Kaynaktaki fiilden türetim bu koşullara uymuyor. İlk iki çözümlemenin ayrıntıları saklanmadığı için her birinin hangi adımda elendiğini belirleyemedim.

[Desen kayıtları](DESENLER.md) karşılaştırması ayrımı gösteriyor. P21 burada “Sihirbaz” özel ad kökü üzerinden iyeliği, kesmeyi ve belirtmeyi birlikte taşıyan bir yol sunuyor. Gelecekteki aday tasarımı için kesme öncesindeki türetimi, doğrudan sözlük kökünü ve tamlama ekini ayrı ayrı kaydettim.

## Kapsam ve devam

Belgede “Düzenleyicisi” ailesinin 42 konumundan 39’u kesmeli ve sıfır adaylı. Üç kesmesiz konumda kaynak anahtarı mevcut. Bu sayılar on hedefi de içeriyor ve tek belgedeki geliştirme verisine dayanıyor.

Arşivde 25.964 adres ve 259 kart var. P309’daki 245 adresten 144’ü yeni. Yorumlar ajan taslağıdır. Eğitim verisi, P21 ve kilit değişmedi. Deney başlatılmadı. Kapalı TEST açılmadı.

P310 için [Desen kayıtları](DESENLER.md) satırını iki “Düzenleyicisi’nde” örneğiyle karşılaştırmayı öneriyorum. 2.1.10/3 adresindeki kısa yazılışta **-si** görünmüyor ve P15’in seçili etiketi yok. Özgün metni korudum ve bu satırı on hedefe eklemedim.
