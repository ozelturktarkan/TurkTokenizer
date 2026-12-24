# P596 · İyelik ipucu ve sağdaki yüklem

[BASLAT.cmd](BASLAT.cmd) iki kolu yerel Python ortamında tek koşuda karşılaştırır. [Durum](status.json) ve [rapor](SONUC.md) deney klasöründe güncellenir. Ayrıntılı sonuç ve run.log, runs altındaki koşu klasöründe saklanır. Karar izleri kapandıktan sonra kesinti olursa başlatıcı doğrulanmış kayıt üzerinden ölçüme devam eder. Tamamlanmış koşunun makbuzu varsa sonuçları doğrular.

## Karşılaştırma tabanı

P594 geniş kolunda 22.409 etiketli kabulün 22.255’i, ölçülebilir 21.781 dizinin 21.680’i kaynakla eşleşti. 154 yanlış kabul kaldı. Bu deney P594 geniş kararlarından başlar. P595 dar ve genişteki kayıplar karşılaştırma için saklanır. Sekiz konum da başlangıçta doğru olduğundan P595 kaybını önlemek P594’e göre ek kazanım oluşturmaz.

| P595 grubu | Örnekler | Konum | Aday |
|---|---|---:|---:|
| İki kolda ortak kayıp | normlarına, liderleri, sözleri, torunları, ücretleri, Kökleri | 6 | 71 |
| Geniş kolda komşu ipucu | arabaları | 1 | 16 |
| Geniş kolda iki adlaşmanın ortak dizisi | istediklerini | 1 | 16 |
| Toplam | Yedi DEV ve bir P225 | 8 | 103 |

Konum bazında 71 farklı token dizisi var. Bütün 103 adayın kökü, sözcük türü, ekleri, ayrı çoğul eki, iyeliği ve fiziksel yolu karşılaştırılır.

## Deney kolları

1. Her kabulde P595’in önerisi başlangıç bağlamından hesaplanır. Bir değişiklik önerildiyse P594 kuralı da aynı aday ve komşularla çalışır. İki işlev aynı adayı ve diziyi önerirse bu seçim korunur. Kural etiket, konum adresi, denetim listesi veya arşivlenmiş P595 yanıtı kullanmaz.
2. Yalnız P595’in önerdiği iyelik değişimlerinde ek bağlam aranır. İki kol da solda kabul edilmiş ilgi ekli tamlayan ve hemen sağda kabul edilmiş çekimli fiil arar. BPE komşusunun ipucu, ek fiil ve fiilimsi tek başına bu koşulu karşılamaz. Dış hâl eki olmayan başta üçüncü kişi yüklem uyumu aranır.
3. Dar kol yeni değişimlerde zamir tamlayan ve adaya özgü tek dizi ister. Geniş kol ad ve özel ad tamlayanları da sınar. P595’in iki adlaşma yolu denetimini korur. Ortak dizide açık tamlayan, iki tarafta karşılıklı adlaşma çiftleri ve yalnızca iyelik değişimi gerekir. Kanıt eksikse öneri kayıtta kalır ve seçim korunur.
4. Bitişik yüklem bağın olası bir işaretidir. Uzak yüklemleri, ek fiilleri ve araya sözcük giren gerçek bağlantıları kaçırabilir. Tek başına dilbilgisel doğruluğu garanti etmez.

## Bağımsız tutulan kontroller

- Ana panelde önceki müdahaleler kilitlidir. “İhlalleriyle” ve “oranları” P593 başlangıç aday ve komşularından ayrıca kilitsiz yeniden seçilir. Beklenen P594 anahtarı ve sıralı token dizisi yalnız karşılaştırmada kullanılır. İki sonuç ikinci kez puanlanmaz.
- P594’ün 16 yapay bağlamında 140 aday değerlendirmesi yapılır. P595 geniş kolunun düzelttiği “onların ihlalleriyle”, “bankaların oranları”, “klavyelerin tuşlarına” ve “onun ettiklerini” için hem beklenen rol hem de önceki anahtar ve dizinin birebir korunması ölçülür. Bu örnekler yapaydır ve panel puanına eklenmez.
- 2.497 cümle, 28.450 konum, 23.708 kabul birimi ve 73.014 aday denetlenir. DEV’de P578’in tekil referans yolu, P225’te kayıtlı tam dizi kullanılır. 41 doğal aynı yazım, altı açık konum, 27 engelleme, 489 tarihsel eşleşme, geçmiş kazanım ve kayıp listeleri ayrıca izlenir. Bu listeler örtüşebilir.
- 98 A1 eksiği, dokuz çoklu yol ve 41 olası kaynak hatası toplamdan çıkarılmaz. DEV ve P225 geliştirme verileridir. Etiket, model, P21, BPE ve yayın değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanımı yoktur.

## Çıktılar

- inceleme_8.tsv ve adaylar_103.tsv iki eski seçimi, önerileri ve son kararları gösterir.
- karar_kaniti.tsv, ilk önerinin gerekçesini ve değişikliğe izin verilip verilmediğini incelemek içindir. P595’in ilk aday puanları adaylar_103.tsv tablosunda yer alır.
- p594_2.tsv kilitli korumayı, yeniden_secim_2.tsv kilitsiz yeniden üretimi içerir.
- karsit_4.tsv, karsit_16.tsv ve karsit_adaylar_140.tsv yapay kontrolleri gösterir.
- acik_6.tsv, ayni_yazim.tsv, degisimler.tsv, kayiplar.tsv ve dizi_kayiplari.tsv ayrı inceleme tablolarıdır.
- kararlar.tsv.gz panelin tamamını, olcumler.tsv karşılaştırma paydalarını, sonuclar.json özeti ve receipt.json dosya özetlerini içerir.
