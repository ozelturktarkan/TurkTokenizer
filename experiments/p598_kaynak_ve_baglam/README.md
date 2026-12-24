# P598 · Kaynak etiketi ve bağlamın desteklediği okuma

[BASLAT.cmd](BASLAT.cmd) proje içindeki Python 3.11 ortamıyla tek yerel CPU koşusu başlatır. Taban P597 geniş kolunun 20261224T100942000651Z kaydıdır. Eğitim, kalibrasyon, model seçimi, kapalı TEST ve yayın işlemi yapılmaz.

## Deney kapsamı

| İnceleme grubu | Konum | Aday | Fiziksel yol | Referans yolu |
|---|---:|---:|---:|---:|
| Önceki kaynak şüpheleri | 41 | 209 | 214 | 41 |
| Önceki açık konumlar | 6 | 53 | 53 | 6 |
| Çoklu referans yolları | 5 | 21 | 26 | 10 |
| Toplam | 52 | 283 | 293 | 57 |

50 cümlede 41 DEV ve 11 P225 konumu incelenir. 44 farklı yazımda 231 konum bazlı farklı dizi vardır. Aynı diziyi paylaşan ayrı adayların her biri kendi çözümleme anahtarıyla korunur. Diğer 98 yanlış kabulde kaynak adayı A1 havuzunda yoktur. Bu kayıtlar ayrı izlenir ve başlangıçtaki 150 yanlış kabul sayısında kalır.

## Ortak yöntem

1. P597 geniş seçimleri ve P578 adayları doğrulanır. 2.497 cümledeki 23.708 kabul biriminin tüm 73.014 adayı üzerinden bağlam işaretleri toplanır. Kural hedef listesi, değerlendirme etiketi, eski inceleme notu veya konum kimliği almaz. Komşu sözcüklerde başlangıç kararları kullanılır.
2. Dar kol bitişik tamlayanı, iyelik kişisini, niteleyiciyi, ad başını, soru parçacığını ve çekimli fiil işaretlerini inceler. Geniş kol iki niteleyiciye kadar uzanan iyelik bağını, adlaşma ve nesne olasılıklarını, paralel yüklemleri, ikilemeleri ve bazı birleşik eylem örüntülerini de inceler.
3. Aday puanları olasılık değildir. 0 kanıt eksikliği, 1 zayıf ipucu, 2 yapısal destek, 3 açık zamir ve iyelik uyumudur. Her adayın en güçlü işareti kullanılır. Aynı puandaki birden çok birinci aday için eşitlik kaydedilir. Önceki müdahaleler korunur.
4. **Öneri ve karar ayrıdır.** İki kol ancak kişi uyuşmazlığı saptanırsa, tek bir aday öne çıkarsa ve o adayın tek bir özgün dizisi varsa gölge seçimini değiştirebilir. Dar kol açık zamir tamlayan ister. Geniş kol ayrıca doğrudan ilgi ekli tekil özel adın ardından ikinci tekil yerine üçüncü tekil iyeliği sınar. Kök, tür, adın sayısı ve diğer ekler aynı kalır. Ad veya fiil türünü değiştirecek okumalar inceleme önerisi olarak gösterilir.
5. Kararlar kapatıldıktan sonra etiketler ve geçmiş notlar açılır. Her kolda hangi yorumun desteklendiği, son kararın kaynağa uyup uymadığı ve token dizisi ayrı ölçülür. Kaynak etiketiyle uyuşma dilbilgisel kesinlik sağlamaz. Mevcut, kaynak, üçüncü yorum, eşit destek ve kanıt yetersizliği sınıfları karşılaştırma içindir. Kaynak şüpheleri değiştirilmez ve doğru sayılmaz.

## Koruma ve ölçüm

- 28.450 konumda 22.259/22.409 doğru kabul ile 21.680/21.781 doğru token dizisi başlangıç alınır. 47 hedefte tekil referans, beş hedefte olası yollarla uyum ölçülür. Bu beş konum tekil dizi paydasına eklenmez.
- Dört P597 kazanımı, sekiz P596 koruması, iki P594 kazanımı, 27 engelleme, 489 tarihsel eşleşme ve hedef dışındaki 752 aynı yazımın 708 doğrusu ayrıca izlenir. Listeler örtüşür. Kayıplar, farklı yanlışlar ve hedef dışındaki değişimler ayrıca raporlanır.
- P21 kimlikleri, A1, A2, A3, BPE, sözlük, sınırlar ve etiketler sabittir. Her kolun ID dizisi ham metne geri çözülür. DEV ve P225 daha önce kullanılmış geliştirme verileridir.

## Dosyalar

[Durum](status.json) ile [sonuç](SONUC.md) deney klasöründe güncellenir. Koşu klasöründe run.log ile ayrıntılı kayıtlar bulunur. Aynı başlatıcı yeniden açıldığında önce kapalı izler veya sonuç makbuzu doğrulanır.

- inceleme_52.tsv, baglam_52.tsv ve üç alt grup tablosu kaynak ile bağlamı karşılaştırır.
- adaylar_283.tsv, yollar_293.tsv ve referans_yollari_57.tsv adayların işaretlerini, ortak dizilerini ve P21 temsilcilerini gösterir.
- p597_4.tsv, ayni_yazim_752.tsv, kayiplar.tsv, dizi_kayiplari.tsv ve diğer koruma listeleri önceki kararların durumunu gösterir.
- kararlar.tsv.gz, olcumler.tsv, sonuclar.json ve receipt.json tüm paneli ve dosya özetlerini içerir.
