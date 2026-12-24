# P442 · İyelik kişisi ve öbek sınırının karşılaştırması

18 Aralık 2026 · Koşu raporu (yerel kayıt) · On öbeğin yol sayıları (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**Beş kaynak çifti beş koşulda da korundu.** “Benim elimi”, “senin ismini”, “senin ışığını” ve “senin başına” tek kaynak çiftiyle kaldı. “Senin yaşında” için iki yoldan biri kaynakla aynı. Beş kontrolün tamamında sözcükler bitişik. Araya sözcük giren doğru bağlantıları ne ölçüde koruduğumuzu bu kontrollerden öğrenemiyoruz.

## Koşu raporundaki kişi sütunu nasıl okunmalı?

İzlerde (yerel kayıt) on baş için son türü ad olan toplam 43 yol var. Sayım birimi her konumdaki kanonik yoldur. Bir yoldaki birden fazla eki ayrı örnek saymadık.

| Kayıtlı özelliklere göre sayım | Kalan yol |
|---|---:|
| Son türü ad olan bütün yollar | 43 |
| Bunların içinde elle yazılmış hâl beklentisine uyanlar | 40 |
| İlk 43 yol içinde iyelik kişisi zamirle uyuşanlar | 18 |
| Kişisi uyuşanlar içinde fiilimsi içermeyenler | 12 |
| Bu 12 yol içinde hâl beklentisine de uyanlar | 12 |

Koşu raporunda “yalnız kişi uyumu” denilen sütun [kodda](cozum.py) fiilimsi içeren yolları da dışlıyor. Bu ayrım yalnız “senin bütün yanlışlarını” örneğinin sayısını değiştirdi. Yirmi yolun tamamı belirtme hâlinde. Sekiz yol ikinci tekil iyelik taşıyor. Bunların altısında geniş zaman sıfat-fiili var. Geriye çoğul, ikinci tekil iyelik ve belirtme taşıyan iki yol kalıyor. Biri ad, öteki adlaşmış sıfat. Fiilimsi elemesini bütün tamlamalara yaymak, “senin çizdiğin” gibi bir bağı kaçırabilir.

Hâl beklentisi tek başına “atımı”, “adımı” ve “elimi” için üçer yolu ikişer yola indirdi. Üçünde de iyeliksiz bir belirtme okuması kalıyor. Kişi ve fiilimsi denetiminden sonra hâl bilgisi ek aday elemedi. Hâl beklentilerini önceden yazılmış ajan notlarından (yerel kayıt) aldık. Bu, otomatik fiil istemi ölçümü sağlamıyor.

## Beş uyuşmazlık için karar taslağı

| Öbek | Bağlamın desteklediği yol | Açık kalan nokta |
|---|---|---|
| benim atımı | at + 1. tekil iyelik + belirtme | “O … aldığı gibi ben de onun malını alacağım” paralelliği nesne okumasını destekliyor. Kaynaktaki “atım + 3. tekil iyelik” ile kök, kişi ve hâl farklı. |
| benim adımı | ad + 1. tekil iyelik + belirtme | “Listeden bir ismi silip … yazdı” anlam ve nesne bakımından destek sağlıyor. Yakın paralellik işareti bu örnekte otomatik kaydedildi. Kaynak “adım + 3. tekil iyelik”. |
| senin bütün yanlışlarını | yanlış + çoğul + 2. tekil iyelik + belirtme | Kaynaktaki ad yolunda yalnız iyelik kişisi değişebilir. Adlaşmış sıfat hâlâ olası. |
| senin yaşam filminden | film + 2. tekil iyelik + ayrılma | “Senin” bütün “yaşam filmi” öbeğini kapsıyorsa ikinci kişi uyumlu. İç tamlamanın kapsamı ayrıca doğrulanmalı. |
| Senin iç talimatına | talimat + 2. tekil iyelik + yönelme | “İç” için ad, sıfat ve emir yolları var. Öbek sınırını gözeten üç koşul da kararı erteledi. |

İlk iki kaydı kök ve çekim düzeltmesi için öncelikli inceleme adayı olarak ayırdım. Son üçünde kök ve öteki ekler korunarak yalnızca iyelik kişisi değiştirilebiliyor. Beş öneri (yerel kayıt) uygulanmadı. Kaynakla uyuşmayan tek yolun kalması da tek başına doğruluk kanıtı sağlamıyor.

## P441’e göre değişim ve P443 önerisi

Öbek sınırını aramayan kişi kolu on örneğin tümünde P441’in uyum ve ek koluyla aynı çiftleri verdi. Sekiz konumda tek, ikisinde iki çift kaldı. Tek kalan sekiz çiftin dördü kaynakla aynı, dördü farklı. Bitişik koşul üç bağı erteliyor. Niteleyiciye izin verince “bütün”, iç ada da izin verince “yaşam” aralığı geçilebiliyor. “İç” belirsiz kalıyor. Beş uyuşmazlığın hiçbiri bu deneyle kendiliğinden doğrulanmış sayılmıyor.

**P443’te [P441’den kalan](../p441_ad_zamir_ayrimi/KOSU-INCELEMESI.md) üç doğal ve üç tasarlanmış “sen / se” örneğini ortak baş aramasıyla sınayalım.** “Senin kendisini çizdiğin portre” ve “senin kendi iç niyetin” için daha uzaktaki “çizdiğin” ve “niyetin” yollarını inceleyelim. “Senin şu muhteşem kız beni heyecanlandırabilir” bağlamında “beni”nin nesne olasılığı varken sistemin yeni bir baş uydurup uydurmadığını izleyelim. “Senin suç duyurusu”, “Senin Zina’sı” ve “Senin Nadya’sı” tasarımlarında uyumlu bir baş bulunmaması da geçerli bir sonuçtur.

Karşılaştırmaya bitişik beş kontrolün yanında aralıklı olumlu öbekler ekleyelim. Örneğin “Senin evini gördüm”, “Senin yeni evini gördüm” ve “Senin ev adresini gördüm” ile bitişiklik, niteleyici ve iç adı ayrı sınayabiliriz. Yeni tasarımlarda önce P21 adayının bulunup bulunmadığına bakalım. Yanlış yakın bağı ertelemeyi, doğru uzak başı bulmayı ve doğru bir bağlantıyı kaybetmeyi ayrı sayalım.

[Koşu makbuzu](runs/20261218T165856715747Z/receipt.json) ile 671 kaynak, 15 paket dosyası, beş çıktı ve 30 sınama doğrulandı. Bu inceleme eski TRAIN izlerine dayanıyor. Deneyi tekrarlamadım. P21, üretim kararları ve etiketler korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
