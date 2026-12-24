# P455 · İyelik ve belirtme koşusunun incelemesi

**10 nesne bağlantısının 10’unda kaynak çözümlemesi ve beklenen eylem birlikte bulundu. Ortak kural beşinde tek yol, beşinde üçer yol önerdi.** On cümle tek TRAIN belgesinden geliyor. Bu çalışma daha önce incelenmiş geliştirme verisi üzerinde bir ajan taslağıdır. Bağımsız doğruluk ölçümü yapılmadı.

[Koşu sonucu](SONUC.md) · 12 konum (yerel kayıt) · İzler (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Ana karşılaştırma

Altı “verilerini”, beş “verileri” ve bir “verilerinin” konumunda sekizer fiziksel aday korundu. On nesne taslağında eşleşme için hedefin kaynak yolu, eylemin adresi ve tam kaynak çözümlemesi birlikte arandı. İki ayrı konum bu paydaya alınmadı.

| Koşul | Birlikte eşleşen | Tek öneri | Çoklu öneri | Erteleme |
|---|---:|---:|---:|---:|
| Sağ komşu | 9/10 | 0 | 9 | 1 |
| Eşgüdümlü ara öbek de kabul edilince | 10/10 | 0 | 10 | 0 |
| Ortak iyelik ve belirtme kuralı | 10/10 | 5 | 5 | 0 |
| Ayrı çoğul tercihi | 10/10 | 10 | 0 | 0 |

- **K04.1** belirtili nesne yolunu on konumda destekledi. Dört “verileri” ile “tarihin verilerini” tek öneriye indi.
- **K04.3** aynı on konumun altısında iyelik ve belirtmeyi aynı adayda destekledi. Bu altı konum ayrıca sayılmadı. Sol bağın adresi altısında da uydu, tam çözümlemesi dördünde uydu. “Geçmiş verilerini” (2.1.5619/9) ve “günlük verilerini” (2.1.5662/20) için kaynak sıfat, öneri ad okuması taşıyor. Hedefteki uyum bu iki farkı çözmüyor.
- **Kapsam** kontrolünde “günlük verileri kaynağına” (2.1.379/5) için “kaynağına” başı bulundu. Kaynaktaki belirtme eki tek başına bir eylem bağı kurmaya yetmiyor. Görev açık tutuldu.
- **İlgi hâli** kontrolünde “verilerinin görsel bir temsilini” (2.1.5662/6) içindeki “verilerinin” sözcüğü “temsilini” başına bağlandı. Her iki kontrolde de beklenen başın kaynak yolu desteklendi ve hedefe nesne önerilmedi.

## “Performans verilerini” bağlantısı

2.1.5644/4 ile “görüntülemek” (2.1.5644/13) arasına “hem gerçek zamanlı olarak hem de günlük dosyalarından” giriyor. Eşgüdümlü öbeği tanıyan koşul sekiz sözcüğün üzerinden bu bağı kurdu. [P454’teki](../p454_arac_baglami/KOSU-INCELEMESI.md) 2.1.5644/1 için kullanılan, fiil ve sıfat türetimi içeren yardımcı yol ortak önerilerden çıktı. P21 adayları korundu.

Kalan üç yolun hepsi belirtmeyle bitiyor. Kaynakta çoğul ve üçüncü tekil iyelik var. Diğer iki yolda üçüncü çoğul iyelik, ayrı bir çoğul ekiyle veya o ek olmadan yer alıyor. Beş çoklu konumda da aynı ayrım kaldı. Çoğul ve üçüncü tekil iyeliği öne alan ayrı tercih bu beşinde kaynak yolunu seçti. Başka tamlayanlarda da geçerli olduğu gösterilmedi.

## Ana sayım dışındaki 17 konum

1.220 izin içinde, ana 12 konum dışında öbek aşamasında nesne adayı bulunan 17 konum var. Bunlar 15 cümle adresine ve 14 farklı içerik imzasına dağılıyor. Ortak kural 13 konumda öneri verdi. Dördünde tamlayan belirsiz kaldı. Aşağıdaki karşılaştırmada yalnızca kayıtlı eylem adresindeki kaynak anahtarı kontrol edildi. Bağlantıların kendisi için bağımsız etiket yok.

| 13 öneride kaynakla karşılaştırma | Konum | İnceleme |
|---|---:|---|
| Hedef ve eylem uyuşuyor | 5 | İki “kaynağını”, “özellikleri”, “dosyalarını” ve “Görünümü’nü” |
| Yalnız hedef uyuşuyor | 2 | Aynı cümlenin iki kaydında “bilgisayarı kapatamaz” için kapat- ve kapa- + ettirgen ayrımı |
| Yalnız eylem uyuşuyor | 4 | “Günlüğünü”, “bilgileri”, “nedenleri” ve “deseni” |
| İkisinde de fark var | 2 | “Olayları görüntüleme biçimini” içindeki nesne ve eylem adı |

Böylece 13 önerinin yedisinde hedefin kaynak yolu mevcut, beşinde eylem çözümlemesi de uyuyor. Farkları tek sınıfa koymak yanıltıcı olur.

- **“Bir olay deseni aramak”** (2.1.5523/19) önemli bir karşı örnek. Öbek belirtisiz nesne olabilir. “Desen-i” üzerindeki ek “olay deseni” tamlamasında üçüncü tekil iyeliği gösteriyor. Kaynak bu okumayı taşıyor. Kural yalnız belirtme önerdi. Nesne görevinden doğrudan belirtme eki çıkarılmamalı.
- **“Olayları görüntüleme biçimini”** (2.1.2842/8 ve 2.1.6060/9) için “olayları” belirtme önerisi [P400 incelemesiyle](../p400_olaylari_desen_kontrolu_archive/SONUC.md) uyumlu. Kaynak iyelik gösteriyor. Bunun yanında “görüntüleme” eylem adı iken kural olumsuz emir okumasını kullandı. Bu iki kararı ayrı ölçmek gerekiyor.
- **“Güvenlik günlüğünü”** (2.1.904/14) için iyelik ve belirtme aynı. Ad kökü önerisi [P349 incelemesiyle](../p349_yonetici_gunluk_archive/SONUC.md) uyumlu. Kaynakta sıfattan adlaşma var.
- **“Bilgileri kaydederken standart nedenleri kullanın”** (2.1.5514/7 ve /10) için iki eylemle ilişkili görevler ayrı denetlenmeli. İki hedefte de kaynak iyelik, kural belirtme gösteriyor.
- **Dört ertelemede** öbek aşamasında hedef ve eylem kaynak yolları mevcut. “Geçmişinizi gösterir” (2.1.393/6), “Olay Günlüğü hizmetini kullanarak” (2.1.5522/11), “verilerinin görsel bir temsilini görmek” (2.1.5662/9) ve “günlük dosyasının yalnızca bir bölümünü görüntüleyebilirsiniz” (2.1.5663/18) tamlayan belirsizliği nedeniyle ortak öneriye geçmedi. Son örnekte [P383](../p383_yalnizca_bir_bolumunu_archive/SONUC.md) ve [P391](../p391_bolumu_bolumunu_sentez_archive/SONUC.md) kaynak yolunu koruyor.

## Koruma ve ilerleme

P454’ün kayıtlı 36 eşleşmesi, bunların içindeki 27 tek öneri ve “Olay İzleyicisi” ertelemesi korundu. 47 boş aday kümesi ve iki kök eksikliği ayrı tutuldu. Bu 49 kontrol ile iki ek kontrolde yeni nesne önerisi yok. K19.1 yeniden çalıştırılmadı.

[P438 ölçütleriyle](../p438_dal_denetimi_archive/YONTEM.md) K04.1 ve K04.3 ilk kez kısmi kanıt aldı. **62 dalın 19’u kısmen çözülmüş, 43’ü doğrudan sınama bekliyor.** Bu 43 dalın 12’sinde yalnız sözdizimi, 21’inde sözdizimiyle birlikte anlam veya gönderge, 10’unda yalnız anlam veya gönderge gerekiyor. Tam doğrulanmış dal sayısı sıfır.

## P456 önerisi

13 ek öneri ve dört ertelemeyi aynı 17 konumda inceleyelim. K04.2’deki yalın iyelikli başı K04.1 ve K04.3 ile karşılaştıralım. Önce nesne öbeğinin sınırını, eylem adı ile emir ayrımını ve belirtme ekinin gerçekten bulunup bulunmadığını sınayalım. Hedef, sol dayanak ve eylem çözümlemelerini ayrı kaydedelim. P455’in on bağlantısı, beş tek önerisi, iki ayrı konumu ve P454 kontrolleri korunsun. İki sol komşu farkı ayrıca izlensin.

[Koşu makbuzu](runs/20261218T215938675069Z/receipt.json), 1.103 kaynak, 15 paket dosyası, altı çıktı ve 42 yapay sınama kaydı doğrulandı. Deney tekrarlanmadı. P456 başlatılmadı. P21, üretim ve etiketler değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
