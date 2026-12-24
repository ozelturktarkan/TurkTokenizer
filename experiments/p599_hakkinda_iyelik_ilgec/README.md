# P599 · “hakkında / Hakkında” için kişi ve ilgeç işlevi

[BASLAT.cmd](BASLAT.cmd) yerel Python 3.11 ortamını kullanır. P597 geniş kolunun 20261224T100942000651Z kaydı başlangıçtır. P598'in 20261224T105327384379Z kaydı kişi önerilerini ve kaybı karşılaştırmak için kullanılır.

| Grup | Konum | Aday | Fiziksel yol | Puanlanan |
|---|---:|---:|---:|---:|
| P598 kaybı, “senin hakkında” | 1 | 3 | 3 | 1 |
| Diğer DEV örnekleri | 5 | 15 | 15 | 5 |
| P225 web örnekleri | 8 | 26 | 26 | 0 |
| Toplam | 14 | 44 | 44 | 6 |

## Üç ayrı soru

1. **Tamlayan hangi kişiyi destekliyor?** P598’in kişi kuralı P597 geniş başlangıcından yeniden hesaplanır. “Senin” ikinci tekil kişiye işaret edebilir. Öneri P598 iziyle karşılaştırılır.
2. **“Hakkında” hangi işlevde kullanılıyor?** Ad veya zamir öbeğinin ardından bilgi, aktarım ya da değerlendirme bağlamı konu ilişkisini destekler. Açık bir niteleyiciyle birlikte kısıtlama veya ısrar bildiren bağlam ise “hak” adının iyelikli kullanımını destekleyebilir. Çatışan veya yetersiz ipucunda işlev belirsiz bırakılır. Bunlar deneysel işlev önerileridir. P21 havuzunda ilgeç anahtarı yoktur. Sözlükteki zarf adayı ile ilgeç işlevi ayrı kaydedilir.
3. **Hangi fiziksel yol korunuyor?** İlgi eki ipucu açıklamada tutulur. İlgeç işlevi önerildiğinde veya işlev belirsiz kaldığında P598'in kişi değişikliği ertelenir ve P597'nin anahtarı ile tam ID dizisi korunur. İyelikli ad kanıtında, önceki müdahaleler ve fiziksel yol koşulları geçerliyse P598'in kişi önerisi uygulanabilir. Bu nedenle bir kaybın önlenmesi tek başına ilgeç işlevinin doğrulandığını göstermez.

## Dar ve geniş kol

- Dar kol P598’in doğrudan tamlayan koşulunu ve sağdaki en fazla üç sözcüğün kabul edilmiş çözümlemelerini kullanır.
- Geniş kol P598’in daha geniş tamlayan kuralını, sağdaki en fazla beş sözcüğü ve sınırlı yüzey ipuçlarını da inceler. Örneğin “söyledikleridir” için kabul edilmiş bir komşu çözümlemesi yoksa sözcüğün başlangıcı aktarım ipucu olabilir. Bu ipucu kaynak etiketi sayılmaz.
- Her iki kol P21 öbek sınırlarına ve noktalama işaretlerine uyar. Aday, etiket veya konum eklenmez. Karar işlevi hedef adreslerini ve kaynak etiketlerini almaz. Ölçüm öncesinde karar izleri kaydedilir. Tüm metinler iki kolda da geri çözülür.
- 10 yapay karşıt, kişi değişikliğini, ilgeç işlevini ve belirsizliği ayrı denetler. “Senin evinde” ve “onun evinde” örneklerinde başlangıç kişisi kasıtlı olarak ters verilir. Bu kontroller, “hakkında” için alınan önlemin açık iyelik düzeltmesini engelleyip engellemediğini gösterir. Doğal panel puanları ayrı tutulur.

## Ölçüm

2.497 cümlede 28.450 konum ve 73.014 aday denetlenir. P597 genişin 22.259/22.409 doğru kabulü ve 21.680/21.781 doğru token dizisi koruma hedefidir. Altı DEV örneğinde kaynak anahtarı ve tekil dizi bağımsız sayılır. Sekiz etiketsiz P225 örneğinde yalnız tutarlılık ve işlev önerileri raporlanır. P598’deki tek kaybı önlemek P597’ye göre yeni kazanım sayılmaz. Tek doğal “senin hakkında” örneği ve bu örneğe bakılarak seçilen ipuçları yeni metinlerde başarı garantisi vermez.

P597'nin dört kazanımı, önceki 52 inceleme, sekiz P596 koruması, 27 engelleme, 489 tarihsel eşleşme ve hedef dışı değişiklikler ayrıca izlenir. Kümeler örtüşebilir. DEV ve P225 geliştirme verileridir. P21, A1, A2, A3, BPE ve yayın sabittir. Yeni eğitim, kalibrasyon veya kapalı TEST kullanımı yoktur.

## Çıktılar

[Durum](status.json) ve [sonuç](SONUC.md) deney klasöründedir. Başlatıcı günlüğü runs altındaki koşu klasörüne yazar. Tekrar açıldığında tamamlanan sonuçları veya kapalı izleri doğrular.

- kisi_islev_14.tsv ve inceleme_14.tsv kişi kanıtını, işlevi, P598 seçimini ve son yolu yan yana verir.
- kayip_1.tsv, etiketli_6.tsv ve etiketsiz_8.tsv alt grupları gösterir.
- adaylar_44.tsv ve yollar_44.tsv her çözümlemeyi ve token dizisini listeler.
- karsit_10.tsv kurmaca kontrolleri içerir.
- kararlar.tsv.gz, degisimler.tsv, kayiplar.tsv, dizi_kayiplari.tsv, olcumler.tsv, sonuclar.json ve receipt.json tam paneli ve makbuzu içerir.
