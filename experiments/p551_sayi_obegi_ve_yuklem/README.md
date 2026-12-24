# P551 · Sayı öbeği ve yüklem bağlantısı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P550 incelemesi](../p550_bildirim_ve_ortak_bas/KOSU-INCELEMESI.md)

**BASLAT.cmd** tek yerel CPU koşusu başlatır. Durum status.json dosyasında, günlük runs altındaki koşu klasöründe run.log dosyasında tutulur. Hazırlık ve P21 kilidi doğrulanır. Yapay sınamaların ardından önceki kararlar aynı girdilerle yeniden üretilir. Öneri makbuzu yazılmışsa aynı hazırlıkta yeniden başlatmak bu adımı tekrar etmez. Koşu kapanınca SONUC.md ve BAGLANTILAR.md oluşur.

## Üç bağı nasıl ölçeceğiz?

P550’de üç hedef de kaynak türüyle uyumluydu. Doğru türün yanlış yüklemle gerekçelendirilebildiğini gördük. Bu nedenle hedefin kanonik anahtarını ve dayanak konumunu ayrı ölçüyoruz.

| Koşul | P550 dayanağı | İncelenecek yüklem | Sınır |
|---|---|---|---|
| bulunduğu takdirde | yedi | düşülecektir | virgül |
| etmediği takdirde | çözülür | çözülür | noktalamasız |
| istedikleri takdirde | bulunamadı | gönderirim | çift tire |

- Alttaki aday motoru ve ad–sıfat-fiil çifti P550 ile aynı. Koşul işareti için ad kökü ve bulunma hâli aynı adayda aranır. Kural takdirde, hâlinde, halinde ve durumunda biçimlerine uygulanabilir. İncelenen sözcüğün yüzeyi veya adresi üzerinden karar verilmez.
- Koşul sınırının sağında en çok 11 birim incelenir. Yazıyla verilmiş sayılar için yalın sayı adayı ve basamak sırası birlikte aranır. Rakam dizileri de tanınır. Ardışık sayıların ardından çekimli fiille yarışmayan bir ad varsa miktar adı olarak kaydedilir. Gerçek fiil olabilecek tek sayıda, önceki sözcüğün hâli ve öbek sonu ayrıca aranır. Örnekler arasında “elmayı yedi” ve “otobüse bin” bulunur.
- Bir yüklem adayı için fiil kökü, kip ve kişi aynı çözümlemede bulunmalı. Çelişkili ad ve çekimli fiil, eksik arama, açık öbek sınırı veya bozuk sayı sırası bağlantıyı durdurur. Virgül ile desteklenen açık bağlantı, rakip kök yoksa ad yolunu destekleyebilir. Noktalamasız ve eşleşen iki tireli koşullarda bulunan yüklem kaydedilir, tür seçimi ilk tercihte kalır. Bu dar koşul P550 ile karşılaştırılabilirliği korur.
- Referanslar (yerel kayıt) ve kaynak etiketleri seçim işlevine verilmez. Kapanışta ham bağlam birimleri kaynak aralıklarına eşlenir. Beklenen konum ve yüzey, P435’in kayıtlı çekim yolunun yüklem adayları arasında bulunması, sayı öbeğinin tüm konumları, miktar adı ve sınır ayrı sayılır. Birden çok çekimli aday varsa tek aday seçilmiş sayılmaz. Sözdizimsel bağlantılar ajan taslağıdır. “Yüz” sözcüğünün bağlamdaki sayı görevi ile kaynak etiketi ayrı tutulur.
- Üç örneğin yalnız birinde sayı öbeği beklenir. Diğer ikisinde gereksiz sayı öbeği önerilmesi de başarısızlık olarak kaydedilir. Bu küçük örneklem genel bir sayı veya sözdizimi başarımı vermez.

## Koruma ve kapsam

- Ayrılmış TRAIN kümesindeki 146 konumun 3’ü koşul, 4’ü açık uyuşmazlık ve 139’u diğer kontrollerdir. P550’deki 142 eşleşme üç koşulu zaten içerir. P543 A ilk seçiminin 138 eşleşmesi ayrı karşılaştırılır.
- “Bulunduğu alanda”, “geliştirdiği ‘Şema Terapi Tekniği’”, “söylediği ya da yaptığı ufak şeyler” ve “anlattıkları” ayri_4.tsv içinde izlenir. Önceki etiketler ve seçimler saklanır. Koşul dışında değişiklikler ayrıca listelenir.
- 515 konumluk panelde P550’den devam ve önceki -DIK kararını P185 tabanından yeniden kurma karşılaştırılır. Diğer iki desenin kararları taşınır. Her iki kolda 390 DEV ve 99 P225 web eşleşmesi için aynı çözümleme ve fiziksel kimlik dizisi aranır. Doğru adayın bulunmadığı 15 kayıt ayrıca gösterilir. Koruma hedefinin kaçırılması da raporlanır.
- P21 kararlı, P185 mevcut A2’siyle deney tabanı, P543 A iç karşılaştırmadır. Eğitim, yeniden puanlama, kalibrasyon, veri veya üretim değişikliği yoktur. Bağımsız değerlendirme iddiası yoktur. Kapalı TEST açılmaz.

## Çıktılar

Koşu dizinindeki takdirde_3.tsv hedef ve yüklem kararlarını, sayi_ve_yuklem.tsv izlenen birimleri, kontrol_146.tsv ile panel_515.tsv iki karşılaştırmayı gösterir. Öneriler oneriler.json ve oneri_makbuzu.json ile kapatılır. Sonuç özeti sonuclar.json, dosya bütünlüğü receipt.json içindedir. COMPLETE yalnız dosyaların ve ölçüm tutarlılığının doğrulandığını gösterir.
