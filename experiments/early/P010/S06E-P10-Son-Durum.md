# P10 son durum — P10M geliştirme girişi

**A1 düzeltmeleri, seçicinin yeniden eğitimi ve güven kapısının yeniden öğrenimi tamamlandı. Son deneysel giriş `s06e_p10m.Tokenizer()`. %90 doğru morfolojik kabul henüz sağlanmadı.**

## Sonuç ve tercih

Aynı 23.478 DEV sözcüğü ve ortak işlevsel gösterim kullanıldı. İlk P10 kapısının kapsam artışı, kabul edilen uyuşmazlıkları da artırdı. Eski/yeni seçici anlaşmasını öğrenen P10G ayrıca denendi. Son tercih, yalnız 17 CALIB eşik belgesindeki güven payı ve kapsama göre yapıldı; bu seçim P10'un daha temkinli eşiğini seçti. P10M canlı kullanımda ikinci bir seçici çalıştırmıyor.

| Ölçü | P9 | İlk P10 | P10G | Son P10M |
|---|---:|---:|---:|---:|
| Doğru MORPH | 18631 / %79,36 | 19201 / %81,78 | 18991 / %80,89 | 18788 / %80,02 |
| Kabul edilen referans uyuşmazlığı | 190 | 239 | 206 | 192 |
| Kabul edilen belirsiz etiket | 2 | 2 | 2 | 2 |
| Kabul içi uyum | %98,98 | %98,76 | %98,92 | %98,98 |
| BPE sözcüğü | 4655 | 4036 | 4279 | 4496 |

Son P10M, P9'a göre **157 ek doğru kabul** sağladı; **2 ek referans uyuşmazlığı** kaldı. Sıfır hata veya hiç gerileme iddiası yok. P10S anlaşmazlık vetosu da denendi; P10G'nin zaten reddettiği durumları reddettiği için ölçümü değiştirmedi ve son giriş olarak seçilmedi.

## Gerçek cümle girişi

1985 DEV cümlesi gerçek ayırma, bağlam, seçim, kapı ve ID yolundan geçti. Kaynak sözcükleri tek boşlukla birleştirildi; kaynakta özgün boşluk/satır düzeni bilinmiyor. Etiketsiz aday önbellekleri tekrar aramayı önledi; yeni yüzeyler canlı analiz edildi.

| Canlı ölçü | P9 | P10M |
|---|---:|---:|
| Doğru MORPH kapsamı | 18634 / %79,37 | 18789 / %80,03 |
| Referans uyuşmazlığı / belirsiz | 191 / 2 | 193 / 2 |
| Kabul içi uyum | %98,97 | %98,97 |

110 kaynak sözcüğü birden çok parçaya ayrılıyor; bunlar doğru MORPH sayısına eklenmedi. P10M'de bu grubun 85 sözcüğü en az bir morfolojik parça içeriyor. Kaynakta parçalar için ayrı sınır altını bulunmadığından bu sayı kendiliğinden doğru/yanlış diye yorumlanamaz. Bütün cümleler eksiksiz geri çözüldü.

## Uygulanan A1 ve eğitim

- 1.250 ayrı şapkasız yazım adayı; aynı kök/lemma/türde çakışan 186 varyant dışarıda bırakıldı. Özgün sözlük kimliği ve yazımı korunuyor.
- Kaynak metadata'sıyla zaman ilgisi, ilgi zamiri bağlayıcısı, 20 dar sözlük işteşlik lisansı, de/ye edilgeni ve çatı sonrasında geniş zaman düzeltmeleri.
- Olumsuz yeterliğin kaynak gösterimiyle eşlenmesi ve köksel olumsuz ek fiil zaman sınırı. Gerçek ek ID'leri birleştirilmedi.
- Sabit TRAIN kontrolünde 5.089 -> 5.146 erişim: 39 yeni gerçek aday, 18 gösterim düzeltmesi; 0 kayıp. Her iki taraf aynı yeni gösterimle ölçülürse 5.107 -> 5.146.
- 74.967 farklı yüzey yeniden analiz edildi. TRAIN'de eksik pozitif 24.502 -> 21.346. Altın aday eklenmedi. Seçici sıfırdan, aynı 100 iterasyon/L2 bütçesiyle eğitildi. Kayıp 1,26514445 -> 0,02276162; iterasyon sınırına ulaşıldı, tam yakınsama iddiası yok.
- P10 seçici ortak gösterimle 220 sözcüğü düzeltti, 38 sözcüğü geriletti. Doğru seçim %88,29 -> %89,07.

## Kapının güven payı

P10M eşiği `0.8638200317557745`. CALIB'de 9609 kabul, 9529 uyum, %99,17 gözlenen uyum. Tek taraflı Wilson alt puanı %99'u geçen noktalar içinde kapsamı en yüksek olan seçildi; iki risk modeli de aynı kuralla karşılaştırıldı. Protokol: `training_controls/architecture_p10g/margin-protocol.json`.

Bu alt puan **istatistiksel evrensel garanti değildir**: belge içindeki sözcükler bağımlı ve birden fazla eşik/model arasından seçim yapılıyor. Açık bir güven payı olarak kullanıldı. P10G/P10M tasarımı P10 DEV gerilemesi görüldükten sonra yapıldı; dolayısıyla sonuç geliştirme ölçümüdür. Ağırlık/eşik seçiminde DEV etiketi kullanılmadı; kapalı bölüm açılmadı. Yeni bağımsız başarı iddiası yok.

## Kontroller ve kalan engel

19 A1 sözleşme testi, 95 son giriş testi, bütün baytlar, kod/URL/Unicode/ofset/ret-ID yalıtımı geçti. P9'un 233.255 ID'si ve baytları birebir aynı; sona 3.920 ID eklendi, toplam 237.175. Çalışırken ID üretilmiyor. Serileştirilmiş son kapı DEV kabul sayılarını yeniden üretti. P8/P9/P10 dondurulmuş kaynak ve sonuçlar korunuyor.

Seçicinin kabul öncesi doğru sayısı 20752/23478 = **%88,39**. Dolayısıyla bu seçiciyi sabit tutup sadece kapıyı gevşeterek %90 doğru kapsama ulaşılamaz. 2012 aday/temsil eksiği, doğru aday mevcutken 535 seçim hatası var. Son kapı ayrıca 1964 uyumlu seçimi BPE'ye bırakıyor.

Sabit TRAIN kuyruğunda 108 kök türü/kaynak geleneği, 66 sözlükselleşme, 100 analizsiz ve 14 işlevsel yol vakası kaldı; opak girdiler ayrıca duruyor. Sonraki aday çalışması bu kuyruktan, özellikle özel ad ve sözlükselleşme temsilinden yürümeli. Kaynak etiketlerini topluca doğru sayma veya ek zincirlerini silerek eşitleme yapılmamalı. Kesmenin ekten sonra geldiği adlar ve çok sözcüklü bileşikler ayrıca ele alınmalı.

Yarı otomatik TrMor yol uyumu, insan denetimli ham karakter sınırı/ek kayıt ID doğruluğuyla aynı değildir. Varsayılan P6 seçimi değiştirilmedi; P10M ayrı geliştirme girişidir.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& 'C:\Program Files\Python311\python.exe' -X utf8 s06e_p10m.py "Reklamlar klavyede yazıldı. Bunu yapamazsın." --compact
```

Plan: `S06E-P10-Aday-Temsil-Plani.md`. Aday/seçici makbuzu: `results_architecture_p10/release-receipt.json`. Son kapı: `results_architecture_p10g/margin-policy.json`. Bütün kabul denemeleri ve canlı sonuçlar `results_architecture_p10g` altındadır.
