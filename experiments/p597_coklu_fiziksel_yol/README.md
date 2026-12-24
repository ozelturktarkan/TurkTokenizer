# P597 · Çoklu fiziksel yollarda çözümleme ve token dizisi

[BASLAT.cmd](BASLAT.cmd) proje içindeki Python 3.11 ortamını kullanır. Koşu yerel CPU'dadır. P596 geniş kolu taban alınır. Yeni eğitim, kalibrasyon veya yayın yapılmaz. P21, A1, A2, A3, etiketler, BPE ve kapalı TEST değişmez.

## Kapsam

| Yazım | Konum | Morfolojik aday | Aday ve yol çifti | Referansın olası yolları |
|---|---:|---:|---:|---:|
| o | 5 | 20 | 25 | 10 |
| Bütün | 2 | 8 | 10 | 4 |
| Açık | 1 | 6 | 8 | 3 |
| Kırmızı | 1 | 5 | 6 | 2 |
| Toplam | 9 | 39 | 49 | 19 |

Dokuz DEV konumunun tümünde P596 geniş seçimi kaynak çözümlemesiyle uyuşmuyor. “Açık” için bir sıfat ve bir zarf okuması aynı ID dizisini paylaşır. Dolayısıyla konum bazında 48 farklı dizi vardır. Aynı yazımlardaki diğer 73 konum ayrıca raporlanır. Bunların 62'sinde doğru kabul korunmaya çalışılır.

## İki gölge kol

Her iki kol da 2.497 cümlede P596 genişin değişmeyen komşularını kullanır. Önceki müdahaleler sabittir. Öneri için aynı yalın kökte belirleyici–zamir veya sıfat–özel ad ayrımı ile rakipte en az iki fiziksel dizi aranır. Aday sayısının fazlalığı bir okumanın puanını artırmaz. Kural adres, doğru etiket veya hedef listesi almaz. Kararlar ve dizi özetleri kapandıktan sonra kaynaklar açılır.

- Dar kol zamir okumasında bitişik üçüncü tekil çekimli fiil, özel ad okumasında her iki yanda büyük harfli özel ad arar.
- Geniş kol ayrıca öbek başındaki zaman yan cümlesini ve belirtme adayı–yönelme–yüklem dizisini sınar. Özel ad için sıfat-fiilden sonraki yalın ad ve büyük harfli iyelikli baş dizisini de inceler.
- Geniş koldaki ek örüntüler tartışmalı olabilir. “O elması” için nesne okuması belirleyiciyi dışlamaz. “Açık piyasa İşlemleri” için terim kullanımı özel adı kesinleştirmez. Baş harf tek başına tür değiştirmez. Kaynakla uyuşmazlıklar puandan çıkarılmaz.

## Üç ayrı ölçüm

1. Kaynak morfolojisiyle aynı anahtar seçildi mi? Başlangıç 22.255/22.409 doğru kabul, 154 yanlış kabul.
2. Tekil token referansı olan konumda sıralı ID dizisi eşit mi? DEV için P578'in tekil yolu, P225 için kayıtlı tam dizi kullanılır. Başlangıç 21.680/21.781. Dokuz hedef bu paydaya katılmaz.
3. Seçilen dizi, birden fazla yolu olan referans anahtarının olası dizilerinden biri mi? Dokuz hedefte bu ölçüm ayrıca raporlanır. Üyelik, seçilen fiziksel yolun bağımsız doğrulaması sayılmaz.

Donmuş P21 aday sırasının özeti ve P578'in yol kümeleri doğrulanır. Gölge önerinin fiziksel temsilcisi için P21 Ranker.choose içindeki kodlanabilirlik ve parça sıralaması uygulanır. Aynı temsilci başka bir adaya da aitse değişiklik ertelenir. Her dizi ham yazıma, her kol tam metne geri çözülür. Gölge kararlar A2 kapısına uygulanmaz.

## Koruma ve inceleme

28.450 konumda morfolojik kazanç ve kayıplar, dizi kayıpları, hedef dışına taşan değişimler, iki hizasız birim ve önceki korumalar ayrı ölçülür. Sekiz eski kayıp, iki P594 kazanımı, 27 engelleme ve 489 tarihsel eşleşme ayrıca karşılaştırılır. Koruma grupları örtüşür. Korumayı geçemeyen kol da sonuçlarıyla raporlanır. DEV ve P225 daha önce incelenmiş geliştirme verileridir.

- status.json, SONUC.md ve runs altındaki run.log ilerlemeyi gösterir. Kapanan izler yeniden başlatmada doğrulanıp kullanılır.
- inceleme_9.tsv, adaylar_39.tsv, yollar_49.tsv ve referans_yollari_19.tsv kaynak, tüm adaylar, temsilciler ve paylaşılan dizileri gösterir.
- ayni_yazim_73.tsv, ayni_yazim_dogru_62.tsv, karar_kaniti.tsv, degisimler.tsv, kayiplar.tsv ve dizi_kayiplari.tsv riskleri gösterir.
- kararlar.tsv.gz, olcumler.tsv, sonuclar.json ve receipt.json tam paneli, ölçümleri ve dosya özetlerini içerir.
