# P539 koşu incelemesi · BPE’ye ne zaman bırakalım?

**Önerim, güvenilir bir çözüm seçilemeyen konumlarda BPE’ye dönüşü ayrı saymak ve yanlış morfolojik kabulü azaltmaya öncelik vermek.** P539’daki iki ayrılık ölçütünü otomatik erteleme kuralı olarak kullanmayı önermiyorum. İkisi de çok sayıda eşleşmeyi eliyor. Daha geniş olanı kalan seçimlerin uyumunu da düşürüyor.

[Koşu sonucu](SONUC.md) · Erteleme tablosu (yerel kayıt) · 59 aday yolu (yerel kayıt) · 651 uyuşmazlık (yerel kayıt) · 15 yerel ayrılık (yerel kayıt)

## Ne ölçüldü?

Kullanıcının çalıştırdığı `20261222T232341950178Z` koşusunun makbuzu, 48 çıktı, 18 paket dosyası, 4.960 girdi kaydı ve 90 yapay sınamanın tamamlanma kaydı doğrulandı. P538 ile başlangıç farkı sıfır. 27.512 cümledeki 295.907 uygun TRAIN konumu karşılaştırıldı. Bu inceleme kayıtlı sonuçlara dayanıyor. Koşu tekrarlanmadı.

Dört ana dalda 11.613 konum var. 7.632 konumda tek bir öneri puanlanabiliyor. Kalan 3.933 çoklu öneri, 11 çelişki ve 37 puan dışı tek öneri bu paydaya girmiyor. Bu son grubun 34’ünde kaynak yolu adaylarda yok, üçünde kaynak etiketi yok. Aday eksiğini seçici hatası olarak saymıyoruz.

- Tek adaylı 2.033 konumun tamamı eşleşti. Birden fazla P21 adayı arasından tek yol önerilen 5.599 konumun 4.948’i eşleşti. Burada uyum %88,11’den %88,37’ye çıktı.
- Birlikte 6.981 / 7.632 ile %91,47 kaynak uyumu var. P538’de 6.966 / 7.632 ile %91,27 idi. Aradaki artış yaklaşık 0,20 yüzde puan.
- Kalan %8,53, bir yol önerilmiş ve kaynağa uymamış 651 konum. Bu oranı ancak kaynakla karşılaştırınca görüyoruz. Denenen işaretler bu konumları çalışma anında güvenilir biçimde ayıramıyor. Önceki 152 kaynak şüphesi ve yeni dört yorumun bir tanesi de bu sayının içinde. Şüpheler ajan yorumudur. Sayımdan çıkarılmadı.
- Tüm 295.907 konum yan etki denetiminde kullanıldı. Bu geniş kapsamda 7.820 eşleşme, 997 puanlanabilir tek öneri uyuşmazlığı ve 100 çelişki var. Dört dalın dışındaki 284.294 konum değişmedi.

## Ertelemenin getirisi ve maliyeti

Kapsam, ilk 7.632 puanlanabilir seçimin ne kadarının kaldığını gösterir. Uyum, kalan eşleşmelerin kalan puanlanabilir seçimlere oranıdır. Son sütunda payda hiç küçülmez.

| Senaryo | Ertelenen eşleşme | Ertelenen uyuşmazlık | Kalan eşleşme | Kalan uyuşmazlık | Uyum | Kapsam | Eşleşme / 7.632 |
|---|---:|---:|---:|---:|---:|---:|---:|
| P538 ortak | 0 | 0 | 6.966 | 666 | %91,27 | %100 | %91,27 |
| P539 ortak | 0 | 0 | 6.981 | 651 | %91,47 | %100 | %91,47 |
| P539 seçenekleri ayrışınca | 13 | 2 | 6.968 | 649 | %91,48 | %99,80 | %91,30 |
| Geçmiş ayrılıklar da katılınca | 1.593 | 61 | 5.388 | 590 | %90,13 | %78,33 | %70,60 |

Yeni ayrılık, ortak önerinin dar, geniş veya ihtiyat seçimiyle farklılaştığı konumlardır. Ertelenen 13 eşleşmenin 11’i P539 kazanımı, ikisi “kilidi” ve “araştırmaya”. Uyuşmazlıkların yalnız 2 / 651’i (%0,31) yakalanır. Bunlardan biri de kaynak yorumu tartışmalı “kararı”. Kalan seçimlerin uyumu yalnız 0,0095 yüzde puan artar. Her ertelenen uyuşmazlık için 6,5 eşleşme bırakılır.

Geçmiş ayrılıklar dahil edilince 1.660 konum ertelenir. 1.654’ü puanlanabilir, altısı aday eksiği nedeniyle puan dışıdır. Bu senaryo 15 yeni eşleşmenin tümünü eler ve 590 / 651 uyuşmazlığı (%90,63) kaçırır. Her ertelenen uyuşmazlığa yaklaşık 26,1 eşleşme düşer. İki senaryo iç içe olduğundan sayıları toplanmaz.

| Yalnız birden fazla adaydan tek seçim | Eşleşme / kalan seçim | Uyum | Kapsam |
|---|---:|---:|---:|
| P539 ortak | 4.948 / 5.599 | %88,37 | %100 |
| Yeni ayrılık | 4.935 / 5.584 | %88,38 | %99,73 |
| Geçmiş dahil | 3.355 / 3.945 | %85,04 | %70,46 |

[P21 akışında](../early/P021/pipeline_p21.py) kabul edilmeyen yolun ham yazımı BPE ile taşınabilir. Bu durumda kök ve ek çözümlemesi sağlanmaz. Raporlamada doğru morfolojik kabul, yanlış morfolojik kabul, BPE’ye dönüş ve aday eksiğini ayırmak gerekir. Aday eksiği, BPE’ye dönüş nedenlerinden biri olabilir. Ertelenen bir eşleşmenin kapsam maliyetini ayrıca izleyelim. Hatalı öneriyi ertelemeye düzeltme puanı vermeyelim. Bu koşuda A2 kabulü, A3 puanlaması ve BPE kodlaması çalıştırılmadı. Gerçek kabul hatası ve BPE kullanım oranı bilinmiyor.

## 59 kararda hangi yol korunmalı?

**İzleyen karşılaştırmalar için önerim `ek39`.** 31 eski kazanım ve geniş koşulda riskli 11 eşleşme korundu. İki kayıptan “büyüklüğüyle” geri geldi. Geniş koşuldaki 15 ek fırsatın 14’ü alındı. Böylece 59 konumun 57’si eşleşti. 6.966 önceki eşleşmenin tamamı korundu. 15 yeni eşleşme dışında değişim, farklı bir yanlışa geçiş veya yeni kayıp yok. 100 çelişki sabit kaldı.

- **“Vereceğin kararı bekleyeceğim”** (`3.307.59/15`). İhtiyat koşulu kaynakta bulunan üçüncü tekil iyeliğe dönerek 6.982’ye çıkıyor. Ortak koşul “karar + belirtme” öneriyor. “Vereceğin” adı niteliyor, “kararı” bekleme eyleminin belirli nesnesi olarak okunuyor. Bu yüzden tek ek eşleşme için ihtiyata geçmeyi önermiyorum. Kaynağı olduğu gibi bıraktım ve uyuşmazlığı saydım.
- **“Önemli bir anlaşmaya imza attık”** (`3.44.8/9`). Ortak koşul “anlaş- + ma + ya” eylem adı yolunda kalıyor. Kalıplaşmış “anlaşmaya imza atmak” kullanımı kaynaktaki “anlaşma + ya” adını destekliyor. Geniş koşul bu yolu alırken “kilidi” ve “araştırmaya” eşleşmelerini kaybediyor. Toplamı 6.980.
- **“Kovanın üstünü de tahta bir kapakla örttükten”** (`1.15.537/10`). “Üst + üçüncü tekil iyelik + belirtme” korundu. “De”nin emir adayı eylem desteğinden çıkarıldı. Beş sözcük ilerideki “örttükten” için kayıtlı yol `ört/VERB+PART_DIK+CASE_ABL`. “Kovanın” iyelik bağını, “örttükten” nesne okumasını destekliyor.

## Sonraki inceleme için öncelik

| Dal | Puanlanan tek öneri | Eşleşme | Uyuşmazlık | Geçmiş dahil ayrılıkla yakalanan | İşaretsiz uyuşmazlık |
|---|---:|---:|---:|---:|---:|
| K16.2 | 1.040 | 661 | 379 | 20 | 359 |
| K04.2 | 1.339 | 1.176 | 163 | 32 | 131 |
| K02.2 | 4.471 | 4.368 | 103 | 7 | 96 |
| K15.3 | 782 | 776 | 6 | 2 | 4 |

K16.2 tek başına 379 / 651 uyuşmazlığı (%58,22) içeriyor. 373 eski izleme adresinin tamamı ve altı ek adres burada. Sıfat-fiil önerisine karşı 241 çekimli gelecek zaman ve 110 adlaşmış sıfat-fiil kaydı var. Bu 351 konumun hiçbirinde geçmiş dahil ayrılık işareti yok. Örneğin “Yapacak tek bir şey kalmıştı” bağlamında “şey” niteleme okumasını destekliyor. Kaynaktaki çekimli okumaya otomatik geçmek riskli.

P540 için önerim 1.040 puanlanabilir K16.2 konumunu (yerel kayıt) 241, 110, diğer 28 uyuşmazlık ve 661 eşleşme olarak birlikte incelemek. Yalnız ham bağlam ve adaylardan sağdaki ad, yüklem, kişi, hâl ve öbek sınırı kanıtlarını karşılaştıralım. Grup ve kaynak etiketlerini yalnız ölçümde kullanalım. 6.981 eşleşme (yerel kayıt) içinde bu 661 de var. Diğer 6.320 eşleşmeyi ve tüm 295.907 konumu yan etki denetiminde izleyelim. Hatalı olabilecek kararların yanı sıra ertelemenin kaç eşleşmeyi götürdüğünü sabit paydada gösterelim.

Bu, daha önce incelenmiş TRAIN verisindeki bir geliştirme denetimidir. Bağımsız doğruluk ölçülmedi. P21, kaynaklar, kabul kuralı ve üretim çıktıları değiştirilmedi. Eğitim, kalibrasyon veya yeni bir koşu başlatılmadı.
