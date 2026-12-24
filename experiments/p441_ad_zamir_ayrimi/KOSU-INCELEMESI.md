# P441 · Ad ve zamir ayrımının sonuçları

18 Aralık 2026 · Koşu raporu (yerel kayıt) · 23 bağlantının uçları (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

**Kişi uyumu ve ek kanıtını bir sonraki incelemede kullanalım.** Bu yöntem 23 bağda etkin kalan ad rakiplerini 56’dan altıya indirdi ve önceden korunan beş kaynak çiftini tuttu. Dokuz bağda karar ertelendi. Tek aday kalan dört bağda kaynakla uyuşmazlık var. Bu aşamada tek adayı otomatik kabul etmek güvenli bir sonuç vermiyor.

## Üç yöntemin karşılaştırması

| Ölçü | P440 | Kişi uyumu | Uyum ve ek | Geniş erteleme |
|---|---:|---:|---:|---:|
| 23 bağda etkin ad rakibi | 56 | 25 | 6 | 0 |
| Bütün çiftleri ertelenen TRAIN bağı | 0 | 0 | 9 | 12 |
| Odakta kaynakla aynı tek çift | 0 | 4 | 4 | 4 |
| Odakta kaynaktan farklı tek çift | 5 | 9 | 4 | 4 |
| Dokuz uyumsuz tasarımda etkin riskli adres | 9 | 9 | 3 | 0 |
| Dokuz uyumsuz tasarımda ertelenen adres | 0 | 0 | 6 | 9 |

Kişi uyumu 11 bağda aynı başı destekleyen zamir çifti buldu. Ek kanıtı, aynı kökten gelen ad okumasını dokuz başka bağda bekletti. Geniş erteleme üç TRAIN bağında ve üç tasarımda daha bütün çiftleri bekletti. Doğru tek çift sayısı artmadı. Bu yüzden geniş ertelemenin sıfır riskli adres sonucunu başarı olarak saymıyoruz.

## İki ucu ayrı kontrol edince

Aynı bağlantıdaki sol ve sağ sözcüklere ait kaynak yolları ayrı ayrı, ardından aynı çift içinde sayıldı. Buradaki “var” ifadesi, o yolun ilgili adreste en az bir etkin çift içinde yer aldığını gösterir. P21 adayları değişmedi. Sağ etiketi bulunmayan “senin neyine” bu tablonun dışında kaldı.

| 22 etiketli bağ | P440 | Kişi uyumu | Uyum ve ek | Geniş erteleme |
|---|---:|---:|---:|---:|
| Sol kaynak yolu var | 10 | 10 | 10 | 10 |
| Sağ kaynak yolu var | 19 | 14 | 7 | 5 |
| İkisi birlikte var | 5 | 5 | 5 | 5 |
| Bağ açıkken sağ kaynak yolu kayboldu | 0 | 5 | 5 | 5 |

Uyum ve ek seçeneğinde, P440’ın tuttuğu 19 sağ kaynak yolunun 12’si artık etkin çiftlerde görünmüyor. Yedisi bağın tamamen ertelenmesinden kaynaklanıyor. **Beşinde bağlantı açık kalırken sağdaki kaynak yolu bekletildi.** Bunlarda kaynak zamir ve kaynak baş zaten aynı çifti oluşturmuyordu. Bu nedenle kayıp, yalnız çiftlerin sayıldığı ilk tabloda görünmüyor.

### Beş uyuşmazlık

| Baş adresi | Bağlam | Sağ kaynak yolu | Etkin kalan sağ okuma |
|---|---|---|---|
| 1.5.661/2 | O benim atımı aldığı gibi… | atım + üçüncü tekil iyelik | at + birinci tekil iyelik + belirtme |
| 3.28.110/7 | bir ismi silip benim adımı yazdı | adım + üçüncü tekil iyelik | ad + birinci tekil iyelik + belirtme |
| 3.50.74/2 | Senin iç talimatına kimse karışmaz | talimat + üçüncü tekil iyelik + yönelme | talimat + ikinci tekil iyelik + yönelme |
| 3.138.43/7 | senin yaşam filminden çıkarılacak… | film + üçüncü tekil iyelik + ayrılma | film + ikinci tekil iyelik + ayrılma |
| 1.1.270/10 | senin bütün yanlışlarını | yanlış + çoğul + üçüncü tekil iyelik + belirtme | İkinci tekil iyelikli iki yol. Biri ad, diğeri adlaşmış sıfat köklü. |

İlk iki örnekte “aldığı” ve “yazdı” yüklemlerinin nesne ilişkisi, özellikle “bir ismi silip” paralelliği, birinci tekil iyelik ve belirtme okumasını destekliyor. Diğer üçünde “senin” ikinci kişi lehine kanıt veriyor. “Yaşam filmi” gibi iç tamlamalarda hangi öbeğin sahibinin işaretlendiği ayrıca incelenmeli. Bunlar ajan yorumudur. Kaynağın hatalı olduğu varsayılmadı ve etiketler değiştirilmedi.

## Korunan ve açık kalan örnekler

- “Benim elimi”, “senin ismini”, “senin ışığını” ve “senin başına” için kaynakla aynı tek çift kaldı. “Senin yaşında” için doğru çift iki adaydan biri.
- “Senin kendisini çizdiğin portre”, “Senin şu muhteşem kız beni heyecanlandırabilir” ve “senin kendi iç niyetin” örneklerinde “se” köklü ikişer rakip sürüyor. P424 bağlantı kaydında (yerel kayıt) “çizdiğin” ve “niyetin” yönündeki daha uzak bağlar engellenmiş. “Beni” ise kaynakta belirtme hâlinde bir zamir. Yakın rakibi bekletmek doğru başı bulmaya yetmiyor.
- Dokuz tasarımın (yerel kayıt) “Benim” ve “Bizim” ile başlayan altısı ertelendi. “Senin suç duyurusu”, “Senin Zina’sı” ve “Senin Nadya’sı” için “se” adının iki farklı çözümlemesi kaldı. “Senin” ile “se” ayrı köklere dayandığından aynı kök koşulu bunları ayıramadı.
- 45 olumlu beklentinin 43’ü korundu. G33 “Senin evini gördüm” beş çiftten beklenen tek çifte indi. “Evin kapısı” ve “Benim → bulunmamı” daha önceki bağ kararlarında takılı kaldı.

## Kapsam ve P442 önerisi

18.376 TRAIN bağlantısının 3.532’si açıktı. Her yöntemde önceki 2.779 kaynak çifti, P439 ve P440’ın 11 kazanımı ile P419’un 22 baş tercihi korundu. 23 adres dışında çift değişimi yok. Odakta başlangıçta 17 adresin kaynak çifti zaten yoktu. “Senin neyine” etiketsiz kaldı. İncelenen 23 örnekte kaynak sol ucu hep zamir gösterdiğinden, gerçek ad kullanımlarını yanlış erteleme riski bu gruptan ölçülemiyor.

**P442’de beş uyuşmazlığı, korunan beş kaynak çiftiyle birlikte inceleyelim.** İyelik kişisini, nesne hâlini ve öbek sınırını ayrı doğrulayalım. Eski kaynağı koruyarak olası etiket düzeltme önerilerini ayrı kaydedelim. “Se” ile “sen” ayrımı ve uzaktaki başlar için üç doğal, üç tasarlanmış örneği açık tutalım.

[Denetim](kosu_denetimi.py) 646 kaynak, 13 paket dosyası, altı çıktı ve 28 sözleşme kontrolünü doğruladı. Uç sayımları mevcut koşu dosyalarından çıkarıldı. Deney tekrarlanmadı. Sonuçlar geliştirme verisine ait. P21, etiketler ve üretim kararları korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
