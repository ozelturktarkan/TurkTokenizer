# P544 · A3 ağırlıkları ve ek özelliklerin katkısı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P200 taban değerlendirmesi](TABAN.md) · [Önceki sonuç](../p543_kontrollu_a3/KOSU-INCELEMESI.md)

Kullanıcı bu klasördeki BASLAT.cmd dosyasını çalıştırır. Yerel P145 Python ortamı ve kayıtlı P543 ağırlıkları kullanılır. Ağ erişimi, yeni eğitim, kalibrasyon, etiket değişimi ve üretim ayarı yoktur.

## Hangi puanları karşılaştırıyoruz?

| Kod | P21 özellik alanının ağırlıkları | P543 ek alanı |
|---|---|---|
| A | A | Kapalı |
| C | B | Kapalı |
| B | B | Açık |
| D | A | Açık, B’nin ek ağırlıkları |

A ve B eğitilmiş modellerdir. C ve D yalnız tanı hesabıdır. A → C ortak ağırlıklardaki değişimi, C → B yeni sütunların B üzerinde puana doğrudan etkisini, A → D aynı eklerin A üzerindeki etkisini ölçer. En yüksek puanı seçmek doğrusal olmadığı için bu iki sırada karar değişimleri farklı olabilir. Bu karşılaştırma ek sütunlarla yeniden eğitimin tüm etkisini nedensel olarak ayırmaz.

Bütün adaylara aynı sırayla P543 puanı verilir. Seçimler ve doğru adayların negatif log olasılıkları önceki kayıtla karşılaştırılır. Kaynak etiketi puanlamanın ardından ölçüm için okunur. 7.053 iç değerlendirme örneği birincil gruptur. Diğer iki rol yalnız tanı içindir. P543’teki 21 karar değişikliği 9 kazanım ve 12 kayıptan oluşur. Bunların üçü 307 işaretli örneğin içindedir. 18 işaretsiz değişim, yeni sütunların kapalı olduğu kontroldür.

## Dosyalar

- Zaman damgalı koşuda run.log ve status.json ilerlemeyi gösterir. İzler yazılıp makbuzu kapandığında sonraki başlatma aynı hazırlıkta bu taramayı kullanır. Tamamlanmış koşunun çıktıları tekrar doğrulanır.
- SONUC.md ana özeti ve 21 kararı, degisen_21.tsv cümle bağlamlarını ve tam yolları, odak_307.tsv işaretli adayları, kontrol_100.tsv geçmiş kontrolleri içerir.
- A ve B ayrıştığında sabit karşıtlık B kazananı eksi A kazananıdır. Aynı adayı seçtiklerinde B’nin ikinci adayı eksi ortak kazanan kullanılır. common_change ortak marj değişimi, extra_change B ek sütunlarının marj değişimidir. local, left, right sırasıyla aday yapısı ve sol, sağ komşu bileşenleridir. rounding, float32 toplama sırası nedeniyle kalan küçük sayısal farkı gösterir.
- ozellik_20672.tsv her sütunun ağırlığını, aday satırlarını, kullanıldığı konumları ve adaylar arasında değiştiği konumları içerir. Sütunlar tek tek devre dışı bırakılmaz. Sıfır kullanım, bu örneklerde sütunun devreye girmediğini gösterir.
- gruplar.tsv her karşılaştırmada değişen doğru ve yanlış seçimleri, belge farklarını ve ortalama log kaybını verir. izler.jsonl.gz dört puanı ve kullanılan sütunları aday düzeyinde saklar. result.json ve receipt.json denetim içindir.

Yeni sütunlar aynı sözcük sonunu taşıyan tüm yapılarda gerçek bir ek bulunduğunu varsaymaz. Örneğin Düzce özel addır. Sayımlar kaynakla eşleşmeyi ölçer. 83 eski kayıp ile 17 eski kazanım grupların içine dahildir.