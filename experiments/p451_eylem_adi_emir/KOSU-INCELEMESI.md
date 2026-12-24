# P451 · Dört K08 dalı ve olumsuzluğun kapsamı

Koşu raporu (yerel kayıt) · 132 karşılaştırma (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**Dört dalın 32 hedefi ve ayrı nesne örneği T06, beklenen görev ve dayanaklarla eşleşti.** Son koşulda 33/33 konumda arşivde tercih edilen hedef yolu desteklendi. 16 ayrı tasarım da beklentiyle uyuştu. Bu sonuçlar daha önce incelenmiş TRAIN kayıtları ve tasarımlar içindir. Altı “tanımlama” için arşiv beklentisi ajan önerisidir.

## Kararı hangi kanıt değiştirdi?

| Koşul | Tam uyum | Farklı görev | Erteleme | Tasarımlar |
|---|---:|---:|---:|---:|
| Cümle sonunda emir varsayımı | 26/33 | 2 | 5 | 9/16 |
| Yerel öbek | 31/33 | 0 | 2 | 15/16 |
| Paralel görev de var | 32/33 | 0 | 1 | 16/16 |
| Önceki açıklama da var | 33/33 | 0 | 0 | 16/16 |

- **K08.1 · 2/2.** T02’de “ad alanlarını tanımlama” ile sonraki “güven oluşturma” öbeklerinde “sertifika” ve “hiyerarşi” ortak. T03’te “Kimin üye olmadığını tanımlama” önceki açıklamadaki “tanımlanır” ile eşleşti. Olumsuzluk “olmadığını” üzerinde kaldı. Açıklamadaki “üye olmayanlar” da bu bağı destekledi. Aynı metin D08’de açıklama olmadan verilince karar ertelendi. Bu iki örnek [P405](../p405_tanimlama_desen_kontrolu_archive/SONUC.md) ve [P415](../p415_tanimlama_ikinci_inceleme_archive/SONUC.md) arasında ortak, sayımda birer kez yer alıyor.
- **K08.2 · 3/3.** T01, T04 ve T05 sırasıyla “becerisi”, “bilgileriniz” ve “bilgilerini” ile bağlandı.
- **K08.3 · 26/26.** Ana gruptaki emirlerin tamamı aynı belgedeki cümle sonu çoğul hitaplardır. D01 ve D15’te “sakın” tekil yasak okumasını destekledi. D02’de “Bu dosyayı silme.” tek başına verilince adaylar korundu.
- **K08.4 · 1/1.** T33’te “kimsenin” ve “için” arasında “görmemesi” için olumsuzluk, eylem adı ve üçüncü tekil iyelik aynı anahtarda bulundu. Cümle sınırları ve adaylar [P450 M10](../p450_maksizin_eylem/KOSU-INCELEMESI.md) ile aynı.
- **Ayrı nesne · 1/1.** T06’da “bir tanımlama yapıyor” için “yapıyor” destek fiili bulundu. Dört adayın ikisi nesne okumasını destekliyor. Dört aday da korundu. T06, K08.1 sayısına eklenmedi.

## 33 eşleşmede kaç yol kaldı?

**20 konumda tek aday vardı ve bu sayı değişmedi.** Bunlar 19 çoğul emir ve “görmemesi”. Kalan 13 konumda birden çok yol var. Yedi çoğul emir konumunda “kullanmayın”, “kaldırmayın”, “eklemeyin” ve “kapatmayın” için kök veya türetim rekabeti sürüyor.

Önerilen süzme yalnız T01–T05’te aday sayısını azalttı. Dört konumda dört yoldan ikiye, büyük harfli T05’te altıdan üçe indi. Bu beş konumda kaynakta kayıtlı olumsuz emir yolu dışarıda kaldı. T06’da kaynak yolu da korundu. Altı konumun tamamında hem “tanımla + ma” hem “tanım + la + ma” kaldı. Kök seçimi henüz açık. Kaynak ve üretim verileri değiştirilmedi.

## Ana sayımın dışındaki 20 iz

İzlerdeki (yerel kayıt) 20 ek konum P435 ile yazım ve karakter başlangıcına göre karşılaştırıldı. Mevcut 19 kaynak yolunun tamamı korundu. 16 karar ertelendi, dört K08.2 bağı kuruldu. Bu ek konumlar 33 hedefin sonucuna katılmadı.

| Konum | Gözlem | Açık kalan konu |
|---|---|---|
| T17 · 2.1.1565/1 | “Farenizi sıkmayın veya sıkı bir şekilde kavramayın.” | Hedef “kavramayın” eşleşti. “Sıkmayın” için tek emir adayı vardı. Cümle sonunda olmadığı için bağ ertelendi. |
| T18 · 2.1.1760/2 ve /20 | “sınama iletisi”, “sınama sırasına” | İki bağda hem “sına + ma” hem başın kaynak yolu desteklendi. |
| T21 · 2.1.2943/3 | “engelleme düzeyi” | “engelle + me” ve “engel + le + me” birlikte kaldı. |
| T28 · 2.1.4916/2 | “koruma yazılımını” | Başın kaynak anahtarı desteklendi. “Koruma” ad kökü beş P21 adayında baştan yoktu. Kalan “koru + ma” yolu ayrı bir çözümleme. Bu eksik seçiciye yüklenmedi. |

## Kural durumu ve sonraki öneri

[P438 ölçütüyle](../p438_dal_denetimi_archive/YONTEM.md) dört dal da doğrudan kanıt aldı. K08.1 seçilmiş belge bağlamına dayanıyor. K08.2’de ad ve eylem adı rekabeti, K08.3’te cümle içi emirler, K08.4’te tek doğal örneğin ötesine aktarım açık kalıyor. Önceki sayımdan (yerel kayıt) sonra 62 dalın 14’ünde kısmi kanıt var. Doğrudan sınama bekleyen 48 dalın 13’ü yalnız sözdizimi, 35’i anlam veya gönderge kanıtı da gerektiriyor. Tam doğrulanmış dal yok.

**P452 önerisi** K19.2 ve K19.3 için altı “tanımlama”, iki “sınama”, bir “engelleme” ve bir “koruma” konumunu birlikte inceleyelim. Doğrudan fiil tabanı ile addan türetilmiş fiili aynı dış ek altında karşılaştıralım. Yedi konumdaki çift okumayı koruyalım. “Koruma” ad kökü eksikliğini ve “sıkmayın … kavramayın” emir zincirini ayrı izleyelim.

[Koşu makbuzu](runs/20261218T205334757193Z/receipt.json), 985 kaynak, 15 paket dosyası, altı çıktı, 36 yapısal sınama kaydı ve 132 karşılaştırma doğrulandı. Deney tekrarlanmadı. P21 değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
