# P444 · Rakip tamlayanın katkısı ve açık kalan okumalar

18 Aralık 2026 · Koşu raporu (yerel kayıt) · 33 soruda bütün başlar (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**Son koşul, ölçülen tamlayan okumalarında 26 olumlu sorunun tümünde yalnız beklenen baş konumunu ve en az bir beklenen yolu korudu. Yedi olumsuz soruda yeni baş önermedi.** P443’ten devralınan 17 soru için ölçülen çift kümeleri aynen kaldı. Beklenen aday eksikliği ve hizalama sorunu yoktu.

Bu sonuçlar önceden seçilmiş TRAIN örneklerine ve ajan tasarımlarına ait. İlk sözcük için açık bir kişi zamiri varsa [ölçüm](olcum.py) o okumayı öne alıyor. 33 sorunun tamamında tek doğru morfolojik çözümleme bulunduğu sonucunu çıkaramayız.

## Beş koşulun katkısı

| Koşul | Fazladan baş görülen soru | Fazladan konum | Ölçülen aday çifti | Sekiz eski çiftten etkin |
|---|---:|---:|---:|---:|
| Kişi | 8 | 12 | 61 | 8 |
| Kişi ve rakip tamlayan | 6 | 6 | 52 | 8 |
| Kişi ve öbek | 1 | 1 | 45 | 6 |
| Birlikte | 1 | 1 | 43 | 6 |
| Birlikte ve ilgeç | 0 | 0 | 41 | 6 |

Bütün koşullar 26 olumlu soruda beklenen yollardan en az birini korudu. Kişi uyumuna rakip tamlayan eklenince fazladan konum sayısı 12’den altıya indi. Öbek koşulu kişiye eklendiğinde tek fazladan konum kaldı. Bu iki seçeneğin sonuçlarını birbirine eklemiyoruz.

- **D1 ve D3.** “Senin değil onun evini gördüm” ve ters sıralı örnekte “evini” ikinci tamlayana bağlandı.
- **D2, D4 ve D5.** “Senin arkadaşın” ilk öbekte korunurken “onun evini” ile “Ali’nin evini” ikinci öbekte kaldı. D4’te iki “evini” kendi fiziksel konumlarında ayrıldı.
- **D6.** Öbek koşuluna rakip tamlayan denetimini eklemek yalnız “Senin arkadaşının evini gördüm” örneğinin adaylarını değiştirdi. İlk bağın “arkadaş + 2. tekil iyelik + ilgi” yolunu ikinci bağda da kullanan birleşim korundu. İlkinde ikinci, ikincisinde üçüncü kişi iyeliği kullanan tutarsız birleşim elendi. İki sağ aday bu tutarsız ara anahtara bağlıydı. Baş konumunun sayısı değişmedi.
- **G39 ve D7.** Son ilgeç denetimi yalnız G39’u değiştirdi. “Senin için kitabı getirdim”de “senin → için” yönündeki iki “iç” okumasını bekletti. “Senin için rahat ama benim içim değil” tasarımında her iki iyelik bağlantısı korundu. Ad ve adlaşmış sıfat hâlâ yarışıyor.

## Ana tablo dışında kalan adaylar

Kaydedilmiş izler (yerel kayıt) üzerinden aynı 33 tamlayan konumu iki şekilde sayıldı. Yeni deney çalıştırılmadı.

| Son koşul | Ölçümdeki tamlayan okuması | Aynı konumun bütün okumaları |
|---|---:|---:|
| Aday çifti | 41 | 114 |
| 26 olumlu soruda tek çift kaldı | 15 | 3 |
| Olumlu soruda ek baş konumu var | 0 | 2 |
| Yedi olumsuz soruda bir baş var | 0 | 3 |

Ek 73 çiftin bir kısmı aynı başa giden farklı yollardır. Bunlar 73 ayrı yanlış anlamına gelmez. Bütün okumalar hesaba katıldığında beş soruda fazladan baş oluşuyor.

| Örnek | Kalan ek baş | Yorum |
|---|---|---|
| G07, T08, T33 | duyurusu, Zina’sı, Nadya’sı | Her birinde “se” adının iki ilgi yolu sürüyor. Bunlar eski sekiz çiftin kalan altısı. |
| A1 · Senin yeni evini gördüm | yeni | “Se” adından “yen + 3. tekil iyelik” yoluna iki çift gidiyor. Zamirli “evini” bağı korunuyor. |
| A5 · Senin beni çizdiğin portre | beni | “Se” adından “ben + 3. tekil iyelik” yoluna iki çift gidiyor. Zamirli “çizdiğin” bağı korunuyor. |

N2’de “Senin şu muhteşem kız beni heyecanlandırabilir” içindeki “beni”ye giden iki eski çift öbek koşuluyla elendi. A5’te “beni” bitişik olduğu için aynı koruma yok. A1 ve A5 eski sekiz çiftin dışında tutuldu.

Ayrıca sorularda tamlayan olarak işaretlenmemiş konumlardan üç çift çıkıyor. K4’te “benim → başıma” bir çift. G39’da “için → kitabı” iki çift. Özellikle bu son iki yol, ilgeç denetiminin şu anda yalnız hedef sözcüğü denetlediğini gösteriyor. İlgeç adayı tamlayan konumuna geçtiğinde açılan bağı ayrıca ölçmek gerekiyor. N3’te “niyetin” için ikinci kişi önerisi ile P435’in ilgi hâli etiketi arasındaki fark sürüyor.

## Karar ve sıradaki çalışma

Öbek sınırı ile zincirde aynı ara anahtarı koruma denetimini geliştirme bileşeni olarak tutalım. Tek bir ilgeç karşılaştırmasından genel kabul kuralı çıkarmayalım. G07, T08, T33, A1, A5 ve G39 açık kontrol olarak kalsın.

P444 yerel bağ için yeni kanıt sağladı. K18.1’in yan cümle sınırı dahil bütün koşullarını genel olarak doğrulamadı. [P438 ölçütüyle](KALAN.md) doğrudan sınama bekleyen 58 ve kısmi kanıtı bulunan dört dalın sayısını değiştirmedim.

**P445 önerisi** K15.3 ile K16.2’nin ortak “nitelik bir ada bağlı” koşulunu birlikte sınamak. [P348](../p348_dusmanca_alcakca_archive/SONUC.md) “düşmanca” ile “alçakça cevap verdim” karşıtlığını, [P361](../p361_olusacak_archive/SONUC.md) bitişik ve uzak “oluşacak” başlarını, [P362](../p362_artacak_archive/SONUC.md) ise çekimli “artacak” örneklerini sağlıyor. Adı bulmayı, eylemi niteleyen zarfı korumayı ve yüklemden yanlış ad bağı çıkarmamayı ayrı sayalım.

[Koşu makbuzu](runs/20261218T173212437616Z/receipt.json), 727 kaynak, 19 paket dosyası, beş çıktı, 26 yapısal sınama ve 165 tablo satırı denetlendi. P21, önceki kararlar ve etiketler korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
