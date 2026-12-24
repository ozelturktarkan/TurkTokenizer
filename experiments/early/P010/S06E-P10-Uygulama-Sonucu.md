# P10 uygulama sonucu

A1 düzeltmeleri uygulandı; seçici yeni gerçek adaylarla sıfırdan, güven modeli de bu yeni seçicinin CALIB kararlarıyla yeniden eğitildi. P10 ayrı deneysel girişten çalışıyor. %90 doğru MORPH kapsamı henüz sağlanmadı; kalan uyuşmazlıklar nedeniyle varsayılan P6 değiştirilmedi.

## Aynı DEV ve aynı referans eşlemesiyle karşılaştırma

23.478 sözcük, 23.299 çözümlenmiş kaynak etiketi, 179 belirsiz etiket. Aşağıdaki iki model de düzeltilmiş P10 işlevsel referansıyla ölçülür. P9'un kısa yeterlik ekine ait eski anahtar gösterimi de aynı işlevsel sıraya çevrilir; eski seçim ve kapı değiştirilmez. Böylece yalnız gösterim değişiminden gelen kazanç yeni eğitime yazılmaz.

| Ölçü | P9 | P10 |
|---|---:|---:|
| Doğru adayın erişilebilirliği, etiketli sözcükler | %90,64 | %91,36 |
| Etiketli sözcüklerde seçilen yolun uyumu | %88,29 | %89,07 |
| Morfolojiye kabul | 18823 / %80,17 | 19442 / %82,81 |
| Doğru MORPH kapsamı, bütün sözcükler | 18631 / %79,36 | 19201 / %81,78 |
| Kabul içi yol uyumu | %98,98 | %98,76 |
| Kabul edilen referans uyuşmazlığı / belirsiz etiket | 190 / 2 | 239 / 2 |
| BPE sözcükleri | 4655 | 4036 |

Eşleştirilmiş seçim farkı: **220 düzelen, 38 gerileyen, net 182 ek uyumlu sözcük**. Bu tablo bireysel gerilemeleri gizlemez. Eski, değiştirilmemiş P9 referans eşlemesinde P9 %87,99, P10 %89,06; referans eşlemesi düzeltmesinin etkisi bu nedenle ayrıca izlenebilir.

P10 aday erişimi: 21287/23299 = %91,36. Doğru aday mevcutken seçim: 20752/21287 = %97,49. 2012 etiketli sözcükte uyumlu aday yok; 535 sözcükte aday var ama seçim yanlış. Kabul öncesi 20752 yol hem uyumlu hem ID'ye aktarılabilir.

## Gerçek cümle girişinden ek ölçüm

Her iki sürümün gerçek metin ayırma, bağlam kurma, seçim, güven ve ID yolu aynı 1985 DEV cümlesinde çalıştırıldı. Kaynaktaki sözcükler tek boşlukla birleştirildi; özgün yazıdaki boşlukların bilindiği iddia edilmez. Etiketsiz aday önbelleği yalnız tekrar gramer aramasını önler; önbellekte olmayan yeni parçalar canlı analiz edilir. Bu ölçüme göre ayar yapılmadı.

| Canlı giriş | P9 | P10 |
|---|---:|---:|
| Doğru MORPH kapsamı | 18634 / %79,37 | 19199 / %81,77 |
| Kabul edilen uyuşmazlık / belirsiz | 191 / 2 | 238 / 2 |
| Birden fazla parçaya ayrılan kaynak sözcük | 110 | 110 |

Birden fazla parçaya ayrılan kaynak sözcükler doğru MORPH sayısına eklenmez; kısmi morfolojik ID taşıyanlar ayrıca JSON'da gösterilir. Bu kaynakta onların her parçası için bağımsız sınır altını yoktur. Cümlelerin tamamı ID'lerden eksiksiz geri çözüldü.

## Eğitim ve güven kapısı

TRAIN: 27512 cümle, 306349 sözcük; 21346 eksik pozitif, 201621 karşıt eğitim örneği, 889192 aday satırı. Eksik pozitifler eklenmedi. 100 iterasyon bütçesiyle 100 iterasyon, ilk kayıp 1.26514445, son kayıp 0.02276162; iyileştiricinin yakınsama bayrağı `False` (STOP: TOTAL NO. of ITERATIONS REACHED LIMIT). Sonlu ağırlık ve kayıp azalması doğrulandı; iterasyon sınırı tam yakınsama olarak sunulmaz.

Güven modeli P9'le aynı CALIB belge alt bölmelerinde yeniden öğrenildi. Eşik `0.8300661382285113`. Eşik bölümünde gözlenen uyum %99,01. Bu puan kalibre doğruluk olasılığı veya evrensel güvence değildir. DEV'e göre eşik ayarı yapılmadı. Tam CALIB içinde öğrenim belgeleri bulunduğundan bu bölüm bağımsız test değildir.

## Gerçekleşme ve kayıt kontrolleri

Eski **233255 ID'nin tamamı** ve çözüldükleri baytlar aynı kaldı. Sabit sözlük uzantısı 3920 ID; toplam 237175 ID. Çalışma sırasında ID eklenmez. Aynı işlevsel yolun birden fazla gerçekleşmesi varsa ID'ye aktarılabilen eşdeğer gerçekleşme kullanılabilir; başka bir anlam yoluna geçilmez.

19 A1 sözleşme testi geçti. 95 canlı metin, bütün bayt değerleri, karakter/ID ofsetleri, ret durumunda BPE dışı ID sızmaması doğrulandı. DEV ve CALIB toplam 51343 sözcük geri çözümü geçti. Serileştirilmiş güven modeli tüm DEV kabul kararlarını yeniden üretti. P6'nın seçili girişi hâlâ yüklenip çalışıyor.

## Kalan çalışma

İlk TRAIN kazanımının 39 tanesi yeni gramer/sözlük adayından, 18 tanesi gösterim düzeltmesinden gelir. Aynı yeni gösterimle eski aday erişimi 5107, P10 erişimi 5146; böylece temsil kazanımı saf aday genişlemesi olarak sunulmaz.

Sabit TRAIN kontrolünde A1 erişimi 5089 → 5146; 57 kazanım, 0 kayıp. ID'ye aktarılabilen uyumlu yol 5146; kalan ID yüzey boşluğu 0. Ayrıntılar `results_architecture_p10/remaining-train-worklist.json` içinde. Kalan iş listesi bütün girdileri otomatik gramer hatası saymaz: sözlükselleşme ve kök türü farkları, kaynak etiket sorunları, gerçekten eksik yollar ve opak girdiler ayrıdır.

Bir sonraki aday genişletmesi bu TRAIN listesinin sözlük/tür ve işlevsel yol kuyruğundan yapılmalı. Kalan kaynak etiket farkları topluca doğru kabul edilmemeli. Çok sözcüklü bileşikler ve insan denetimli tam karakter sınırı/ek kayıt ID altın verisi tamamlanmış değildir. TrMor etiketleri yarı otomatik olduğu için referans uyumu gerçek bölümleme doğruluğunun kusursuz ölçümü değildir.

## Çalıştırma

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& 'C:\Program Files\Python311\python.exe' -X utf8 s06e_p10.py "Onlara bununla geldim. Kullanıcılar programı ayarlıyor." --compact
```

[Uygulama planı](S06E-P10-Aday-Temsil-Plani.md), eşleştirilmiş sonuç (yerel kayıt), eğitim makbuzu (yerel kayıt), kabul değerlendirmesi (yerel kayıt).
