# P594 · Sekiz konumda karşıt bağlamlar

[BASLAT.cmd](BASLAT.cmd) yerel Python ortamını kullanır. [Durum](status.json) ve [sonuç](SONUC.md) burada güncellenir. Günlük ve ayrıntılı tablolar runs altındaki koşu klasörüne yazılır. Tekrar açıldığında başlatıcı, varsa makbuzları doğrular ve tamamlanmış ölçümü kullanır. Kararlar kaydedildikten sonra kesinti olursa doğrulanmış izlerden devam eder.

## Karşılaştırma

P593 geniş kolunun yedi DEV ve bir P225 konumu üzerinden 70 aday, 70 fiziksel yol ve konum bazında 48 farklı token dizisi incelenir. Beş iyelik örneğinde 52 aday, diğer üç konumda 18 aday vardır. Başlangıçta bu sekiz konum hem kaynak çözümlemesinden hem kaynak dizisinden ayrılıyor.

| Hedef | İki bağlamın sınadığı fark |
|---|---|
| ihlalleriyle | Onun ve onların, iç öbekteki ad çokluğu |
| üstüne | Senin ve onun |
| ettiklerini | Tekil ve çoğul yan cümle öznesi, ortak diziye giden adlaşmalar |
| oranları | Bankanın ve bankaların, eş görevli başların sayısı |
| tuşlarına | Klavyenin ve klavyelerin, ad ile sahibin çokluğu |
| notları | Öğrencinin notları yükseldi ve bu notları inceledim |
| alacak | Ödülü alacak öğrenci geldi ve kim ödülü alacak |
| göre | Yönelmeli ilgeç ve dilek bildiren kullanım |

1. P593 kararları, P578'deki sabit adaylar ve P21 sözleşmesi doğrulanır. Her iki kol aynı başlangıç bağlamını kullanır. Önceki müdahaleler kilitlidir. Dar kol güçlü kanıt ister. Geniş kol ayrıca komşulardaki kayıtlı aday ipuçlarını ve zayıf çoğul sahip varsayımını sınar. İç tamlamanın veya eş görevli başların çoğulluğunu dış sahibin sayısına aktarmak risklidir. Bu denemede adın açık çoğul eki korunur. Bu yolla değişen kararlar ve kayıplar ayrı sayılır.
2. Aynı rolü taşıyan birden fazla uygun aday, farklı anahtarlara ait ortak dizi veya belirsiz yol varsa otomatik seçim yapılmaz. “Ettiklerini” için önceki ve sonraki öbekler ile paylaşılan referans dizisi incelenir. “Notları” için çoğul belirtme, “alacak” için çekimli gelecek yalnız inceleme önerisidir. “Göre” için eksik sözcük eklenmez.
3. Gerçek kararlar hedef listesi ve kaynak etiketleri kullanılmadan kaydedilir. İzler kapandıktan sonra 2.497 cümlede 28.450 konum, 23.708 kabul birimi ve 73.014 aday karşılaştırılır. Kaynak morfolojisi ve sıralı token kimlikleri ayrı ölçülür. DEV'de P578'in tekil referans yolu, P225'te kayıtlı tam dizi kullanılır.
4. Her hedefin P593 başlangıç seçimi ve gerçek aday havuzu sabitken iki yapay komşu dizisi denenir. Komşu çözümlemeleri elle tasarlanmıştır. Bu kontrollerde önce bağlamın işaret ettiği rol, ardından seçilen adayın o özelliği taşıyıp taşımadığı ölçülür. Aynı rol farklı anahtarlarda görülebilir. Tasarım beklentileri karar işlevine girmez. 16 yapay bağlam ve 140 aday değerlendirmesi panel başarısına eklenmez. Paneldeki diğer aynı yazımlar da ayrı tabloda izlenir.

## Koruma ve çıktılar

22.409 etiketli kabulde 22.253 doğru, 156 yanlış var. 21.781 ölçülebilir dizinin 21.678'i doğru. Altı P593 kazanımı doğru kabul toplamında, beş zayıf kanıtlı kazanım bu altının içinde. Eski kazanımlar, 27 engelleme ve 489 tarihsel eşleşme adres bazında denetlenir. Yeni kazanımlar eski kayıpları gizlemez. Hedef dışı değişimler, farklı yanlışa geçişler ve hizasız iki kabul ayrıca izlenir. 98 A1 eksiği, dokuz çoklu yol ve 41 olası kaynak hatası yanlış kabul toplamında kalır.

- inceleme_8.tsv ve adaylar_70.tsv gerçek hedefleri, adayları ve yolları gösterir.
- karsit_16.tsv ve karsit_adaylar_140.tsv yapay çiftleri ve aday bazında rol uyumunu gösterir. ayni_yazim.tsv paneldeki diğer aynı yazımları içerir.
- ucuncu_okuma_3.tsv ve ortak_dizi.tsv tartışmalı okumaları ve paylaşılan diziyi ayırır.
- degisimler.tsv, kayiplar.tsv ve dizi_kayiplari.tsv iki kolun değişimlerini ve kayıplarını içerir.
- kararlar.tsv.gz, olcumler.tsv, sonuclar.json ve receipt.json tüm karşılaştırmayı ve makbuzu saklar.

DEV ve P225 geliştirme verileridir. Bağlam yorumları ve yapay örnekler Codex taslağıdır. Kaynakla eşleşme bağımsız doğrulama sağlamaz. P21, A1, modeller, BPE ve kaynak etiketleri sabittir. Eğitim, kalibrasyon, kapalı TEST veya yayın işlemi yoktur.
