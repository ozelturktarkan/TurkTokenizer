# P461 · Beş “veya” bağlantısında paylaşılan baş

**K18.2 için kısmi kanıt var.** Sağdaki addan hemen sonra eylem arandığında beş bağlantıdan üçü bulundu. Araya yönelmeyle biten bir hedef öbeği girebildiğinde önceki üçü korundu ve iki “ekleyin” bağlantısı da bulundu. Ek kazanç aynı yönergenin iki geçişinden geliyor. Üç ayrı kalıbın üçü de önceki TRAIN incelemesiyle uyumlu.

[Koşu sonucu](SONUC.md) · Beş bağlantı (yerel kayıt) · İzler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Kontroller (yerel kayıt)

## Ögeyi bağlamak ve çözümlemeyi seçmek

| Koşul | Öneri | Beklentiyle uyum | Uyuşmazlık | Erteleme | Uyumlu kalıp | Üç kaynak yolu birlikte |
|---|---:|---:|---:|---:|---:|---:|
| Ortak hâl | 5 | 5 | 0 | 0 | 3/3 | Ölçülmedi |
| Bitişik eylem | 3 | 3 | 0 | 2 | 2/3 | 1/5 |
| Ortak kural | 5 | 5 | 0 | 0 | 3/3 | 3/5 |

İlk satır iki adın adresiyle sağ kaynak yolundaki dış hâli karşılaştırır. Sonraki iki satırda eylemin adresi de gerekir. Ortak kuralın koşullu kümelerinde sağ adın ve eylemin kaynak yolları beşer kez, sol adınki üç kez bulundu. **Hiçbir bağlantıda üç sözcüğün birden tek adayı kalmadı.** Fiziksel adaylar her aşamada korundu.

| Bağlaç | İki ögenin ortak görevi | Eylem | Sol × sağ × eylem aday sayısı |
|---|---|---|---|
| 2.1.2596/10 ve 2.1.5605/10 | “günlükleri” ve “bir veri kaynağını” belirtili nesne | açın | 1 × 2 × 1 |
| 2.1.2596/18 ve 2.1.5605/18 | “günlüklerden” ve “veri kaynağından” kaynak | ekleyin | 1 × 2 × 1 |
| 2.1.5662/18 | “günlük dosyalarını” ve “günlük verilerini” belirtili nesne | görüntüleyebilirsiniz | 4 × 4 × 1 |

- **Açın.** İki “günlükleri” için kaynakta çoğul ve üçüncü tekil kişi iyeliği var. Kural, [P317](../p317_gunlukleri_archive/SONUC.md) ve [P349](../p349_yonetici_gunluk_archive/SONUC.md) kayıtlarındaki çoğul ve belirtme önerisini destekliyor. Aynı cümledeki “günlüklerden” iyeliksiz çoğulu destekliyor. İyelikli karşılığı “günlüklerinden” olurdu. Bu iki tekrar bağımsız kanıt sayılmadı. Kaynak yolu P21 adaylarında duruyor.
- **Ekleyin.** “Sayaçları” nesne, “Performans İzleyicisi görünümüne” hedef. Kural, aradaki üç sözcüğün sonunda yönelme bulunduğu için iki kaynağı da “ekleyin”e bağladı. Her iki komutta “kaynağını” ve “kaynağından” için ikinci ve üçüncü tekil kişi iyeliği ayrı adaylar olarak kaldı.
- **Görüntüleyebilirsiniz.** İki adda da dış hâl belirtme. Her birinde çoğuldan sonra ikinci tekil, üçüncü tekil veya üçüncü çoğul kişi iyeliği ile ayrı bir çoğul eki olmadan üçüncü çoğul kişi iyeliği mümkün. Bağlantı adın sayısını ve sahibin kişisini tek başına belirlemiyor.

## Diğer bağlaçlar ve koruma

84 cümlede 20 “veya” ve 18 “ve” var. Beş hedefin dışında 2.1.5619/7’de “dosyalarını açabilir ve geçmiş verilerini görüntülerken” ayrı eylemlerde kaldı. 2.1.2597/8’de “birden çok günlük görüntülenirken” önceki sayılan ad kaydını korudu. Kaynaktaki sıfatla fark sürüyor. Bu konum bağlaç sayısına girmiyor.

Kalan **32 bağlaçta ek öneri yok**. Bunların tümüne doğru ret diyemeyiz.

| Durdurma gerekçesi | Sayı | İzlerden görülen |
|---|---:|---|
| Ayrı eylem adayı | 20 | Sol komşunun kaynakta son türü 14 fiil, 5 ad ve 1 sıfat. Bir fiil adayının bulunması cümlede o yolun kullanıldığını göstermiyor. |
| Solda uygun hâl yok | 9 | Kural yalnız belirtme ve ayrılmayı arıyor. |
| Sağ öge bulunamadı | 1 | 2.1.5643/14’te “kümesinden” ile “Veri Toplayıcılarını tek tek seçip” farklı yapılar. |
| Ortak hâl adayı var, eylem koşulu sağlanmadı | 2 | Birinde ettirgen fiil, diğerinde ortak ilgeç incelenmeli. |

2.1.5522/4’te “kapatma” için kaynaktaki ad anahtarı fiziksel adaylarda yok. Bu farkı seçici hatası veya yeni bir düzeltme saymadım. [P460](../p460_gunluk_anlam/KOSU-INCELEMESI.md) kayıtlarındaki 11 ana ve sekiz karşılaştırma konumu, iki dış baş, üç ana ve 22 ek öneri ile altı sayı üçlüsü korundu. Önceki dört “kaynak” başı ve iki “dosya / veri” başı yeniden sayılmadı.

## P462 için iki ayrı beklenti

1. **2.1.5387/7 · “sesin hızını, şiddetini veya aralığını değiştirebilirsiniz”**. [P312](../p312_ekran_okuyucusu_archive/SONUC.md) cümlesinde üç ad da üçüncü tekil iyelik ve belirtme taşıyor. [Eylem listesi](bag.py) “değiştir” kökünü arıyor. Yedi adayın da kökü “değiş”. Kaynak yolundaki ettirgenlik eki geçişliliği açıklıyor. “Değiş + ettirgenlik” ile yalın “değiş”i karşılaştırıp son iki nesnenin ortak eylemini sınayalım. Virgülden önceki “hızını”nın listeye katılmasını ayrıca ölçelim.
2. **2.1.2928/11 · “Küme hizmeti hataları ve uyarıları için”**. [P319](../p319_uyarilari_archive/SONUC.md) ve [P320](../p320_hatalari_archive/SONUC.md) ile kaynak uyuşuyor. Her iki ad çoğul ve üçüncü tekil iyelik taşıyor. Dış belirtme eki yok. İki adın “için” ilgecini paylaşmasını ayrı bir ilişki olarak sınayalım. “İçin”in emir adayı ve ilerideki “sistem günlüğünü denetlemek” öbeği yanlış bağ kurma denetimi sağlar.

Önceki beş bağlantı, ayrı eylem kontrolü ve sayılan ad kaydı karşılaştırmada kalsın. Diğer 30 bağlaçtaki değişiklikler ayrıca gösterilsin. P462 başlatılmadı.

## Dal durumu ve kayıt denetimi

[P438 ölçütleri](../p438_dal_denetimi_archive/YONTEM.md) uyarınca K18.2 kısmen çözülmüş gruba geçti. Kural iki ögenin sınırını ve ortak başı doğal örneklerde doğrudan çıkardı. Örnekler ve eylem listesi geliştirme sırasında görüldü. Bağımsız ilişki etiketi yok. **62 dalın 25’i kısmen çözülmüş, 37’si doğrudan sınama bekliyor.** Bu 37 dalın 10’unda yalnız sözdizimi, 19’unda hem sözdizimi hem anlam veya gönderge, sekizinde yalnız anlam veya gönderge gerekiyor. Tam doğrulanmış dal yok.

Kullanıcının tamamladığı [koşunun makbuzu](runs/20261220T130752901738Z/receipt.json), 1.295 kaynak, 16 paket dosyası ve altı çıktı doğrulandı. Koşu kaydında 55 yapay sınama geçti. 1.220 sözcüğün önceki izleri ve P21 aday sıraları aynı. İnceleme ajan taslağıdır. Deney tekrarlanmadı. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

62 dal (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)
