# P9 uygulama sonucu

A1 düzeltmeleri uygulandı; seçici yeni gerçek adaylarla sıfırdan, güven modeli de bu yeni seçicinin CALIB kararlarıyla yeniden eğitildi. P9 ayrı deneysel girişten çalışıyor. %90 doğru MORPH kapsamı henüz sağlanmadı; kalan uyuşmazlıklar nedeniyle varsayılan P6 değiştirilmedi.

## Aynı DEV ve aynı referans eşlemesiyle karşılaştırma

23.478 sözcük, 23.299 çözümlenmiş kaynak etiketi, 179 belirsiz etiket. Aşağıdaki iki model de düzeltilmiş P9 işlevsel referansıyla ölçülür.

| Ölçü | P8 | P9 |
|---|---:|---:|
| Doğru adayın erişilebilirliği, etiketli sözcükler | %88,98 | %90,27 |
| Etiketli sözcüklerde seçilen yolun uyumu | %86,64 | %87,99 |
| Morfolojiye kabul | 18112 / %77,14 | 18823 / %80,17 |
| Doğru MORPH kapsamı, bütün sözcükler | 17918 / %76,32 | 18631 / %79,36 |
| Kabul içi yol uyumu | %98,93 | %98,98 |
| Kabul edilen referans uyuşmazlığı / belirsiz etiket | 192 / 2 | 190 / 2 |
| BPE sözcükleri | 5366 | 4655 |

Eşleştirilmiş seçim farkı: **368 düzelen, 54 gerileyen, net 314 ek uyumlu sözcük**. Bu tablo bireysel gerilemeleri gizlemez. Eski, değiştirilmemiş P8 referans eşlemesinde P8 %86,21, P9 %86,99; referans eşlemesi düzeltmesinin etkisi bu nedenle ayrıca izlenebilir.

P9 aday erişimi: 21033/23299 = %90,27. Doğru aday mevcutken seçim: 20501/21033 = %97,47. 2266 etiketli sözcükte uyumlu aday yok; 532 sözcükte aday var ama seçim yanlış. Kabul öncesi 20501 yol hem uyumlu hem ID'ye aktarılabilir.

## Eğitim ve güven kapısı

TRAIN: 27512 cümle, 306349 sözcük; 24502 eksik pozitif, 199051 karşıt eğitim örneği, 875508 aday satırı. Eksik pozitifler eklenmedi. 100 iterasyon bütçesiyle 100 iterasyon, ilk kayıp 1.26255603, son kayıp 0.02166221; iyileştiricinin yakınsama bayrağı `False` (STOP: TOTAL NO. of ITERATIONS REACHED LIMIT). Sonlu ağırlık ve kayıp azalması doğrulandı; iterasyon sınırı tam yakınsama olarak sunulmaz.

Güven modeli P8'le aynı CALIB belge alt bölmelerinde yeniden öğrenildi. Eşik `0.8473461496599819`. Eşik bölümünde gözlenen uyum %99,01. Bu puan kalibre doğruluk olasılığı veya evrensel güvence değildir. DEV'e göre eşik ayarı yapılmadı. Tam CALIB içinde öğrenim belgeleri bulunduğundan bu bölüm bağımsız test değildir.

## Gerçekleşme ve kayıt kontrolleri

Eski **224294 ID'nin tamamı** ve çözüldükleri baytlar aynı kaldı. Sabit sözlük uzantısı 8961 ID; toplam 233255 ID. Çalışma sırasında ID eklenmez. Aynı işlevsel yolun birden fazla gerçekleşmesi varsa ID'ye aktarılabilen eşdeğer gerçekleşme kullanılabilir; başka bir anlam yoluna geçilmez.

12 A1 sözleşme testi geçti. 87 canlı metin, bütün bayt değerleri, karakter/ID ofsetleri, ret durumunda BPE dışı ID sızmaması doğrulandı. DEV ve CALIB toplam 51343 sözcük geri çözümü geçti. Serileştirilmiş güven modeli tüm DEV kabul kararlarını yeniden üretti. P6'nın seçili girişi hâlâ yüklenip çalışıyor.

## Kalan çalışma

Sabit TRAIN kontrolünde A1 erişimi 4962 → 5089; 127 kazanım, 0 kayıp. ID'ye aktarılabilen uyumlu yol 5089; kalan ID yüzey boşluğu 0. Ayrıntılar `results_architecture_p9/remaining-train-worklist.json` içinde. Kalan iş listesi bütün girdileri otomatik gramer hatası saymaz: sözlükselleşme ve kök türü farkları, kaynak etiket sorunları, gerçekten eksik yollar ve opak girdiler ayrıdır.

Bir sonraki aday genişletmesi bu TRAIN listesinin sözlük/tür ve işlevsel yol kuyruğundan yapılmalı. Kalan kaynak etiket farkları topluca doğru kabul edilmemeli. Çok sözcüklü bileşikler ve insan denetimli tam karakter sınırı/ek kayıt ID altın verisi tamamlanmış değildir. TrMor etiketleri yarı otomatik olduğu için referans uyumu gerçek bölümleme doğruluğunun kusursuz ölçümü değildir.

## Çalıştırma

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& 'C:\Program Files\Python311\python.exe' -X utf8 s06e_p9.py "Onlara bununla geldim. Kullanıcılar programı ayarlıyor." --compact
```

[Uygulama planı](S06E-P9-A1-Secici-Guven-Plani.md), eşleştirilmiş sonuç (yerel kayıt), eğitim makbuzu (yerel kayıt), kabul değerlendirmesi (yerel kayıt).
