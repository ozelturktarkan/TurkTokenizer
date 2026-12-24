# P541 koşu incelemesi ve genel kapanış kararı

**Bu geliştirme turunu kapatmayı, sonraki karşılaştırmalarda `ek41` kararlarını saklamayı ve P21’i korumayı öneriyorum.** Ortak kurallar P521’den bu yana önemli ölçüde ilerledi. Kayıtlı seçiciyle doğrudan karşılaştırma, bu kuralları otomatik uygulamanın eski doğru seçimlere zarar verebileceğini gösteriyor.

[Koşu raporu](SONUC.md) · [Genel kapanış](KAPANIS.md) · Karşılaştırılabilen 908 karar (yerel kayıt) · 6.982 eşleşme (yerel kayıt) · P521’den kalan 36 kayıp (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json)

## P541’de ne değişti?

`20261223T010302296418Z` koşusunun tamamlanma durumu, 75 yapay sınamanın kayıtları, 50 çıktı, 18 paket dosyası, 5.112 girdi ve 13 tarihsel kaynağın özetleri doğrulandı. P540 ve P541’in 27.512 cümlesinde uygun konumlar aynı. 31.936 iz satırındaki önceki alanlar birebir korunmuş. 295.907 uygun TRAIN konumunun yalnız birinde `ek41` ile `ek39` farklı.

> Palavra olduğu ne zaman **anlaşılacak** merak ediyorum.

`3.278.38/4` konumunda “ne zaman” ve “merak ediyorum” dolaylı soruyu destekliyor. Aynı kök ve edilgen çatıda sıfat-fiilden çekimli gelecek zamana geçildi. Bu değişiklik kaynakla uyumlu. Bu konumda eski seçiciyle karşılaştırılabilir bir kayıt yok.

| Koşul | P539’dan korunan | Kazanım | Kayıp | Tek öneride eşleşme / 7.632 |
|---|---:|---:|---:|---:|
| P539 ek39 | 6.981 | 0 | 0 | 6.981 |
| P540 ek40 | 6.941 | 5 | 40 | 6.946 |
| P541 dar41 | 6.981 | 1 | 0 | 6.982 |
| P541 ek41 | 6.981 | 1 | 0 | 6.982 |
| P541 genis41 | 6.977 | 1 | 4 | 6.978 |

146 konumda (yerel kayıt) 144 ayrı pencere var. Ortak kural P540’taki 40 kaybı önledi, beş kazanımın birini aldı. Bir farklı yanlışta eski uyuşmazlık sürdü. 100 niteleme incelemesinde karar aynı kaldı. Bunların 99’unda görev ayrışıyor. “Güçlendirecek” örneğinde görev niteleme olsa da kök ve türetim yolu ayrışıyor. Eski 152 kaynak şüphesiyle bu 100 adres kesişmiyor. Şüpheler ölçümde kaldı, etiketler değiştirilmedi.

894 karşılaştırma, üç aday eksiği, 152 çoklu öneri ve 100 çelişkinin önceki yolları korundu. Dar ve ortak koşul bu veride aynı kararı verdi. Ortak koşulun seçimi önceden belirlenen karşılaştırmaya dayanıyor. Daha geniş koşul aynı kazanç için dört eşleşmeyi kaybetti.

## P521’den beri kazanç nereden geldi?

| Karşılaştırma | Puanlanabilen tek öneri | Eşleşme | Uyuşmazlık | Uyum |
|---|---:|---:|---:|---:|
| P521 E | 7.230 | 5.038 | 2.192 | %69,68 |
| P541 aynı 7.230 adreste | 7.230 | 6.581 | 649 | %91,02 |
| P541 güncel ana grup | 7.632 | 6.982 | 650 | %91,48 |
| P541 tüm taramada puanlanabilen tek öneriler | 8.817 | 7.821 | 996 | %88,70 |

Aynı adreslerde 1.579 uyuşmazlık düzeldi, 36 eski eşleşme kaybedildi. Net artış 1.543 eşleşme ve 21,34 yüzde puan. Ayrıca çoklu öneriden tek öneriye geçen 402 konumun 401’i eşleşti. Böylece P521’e göre toplam net artış 1.944 oldu. P541’in P539’a göre tek kazanımı bu birikimin içinde. 36 eski kaybın 25’i K04.2, yedisi K02.2, dördü K16.2 dalında. 24’ü önceki kaynak şüphesi listesinde.

| Dal | Eşleşme | Uyuşmazlık | Uyum |
|---|---:|---:|---:|
| K02.2 tür adı | 4.368 | 103 | %97,70 |
| K04.2 yalın iyelikli baş | 1.176 | 163 | %87,83 |
| K15.3 niteleyen -CA | 776 | 6 | %99,23 |
| K16.2 gelecek sıfat-fiili | 662 | 378 | %63,65 |

650 uyuşmazlığın %58,15’i K16.2’de. Ana 11.613 adresin 3.933’ü çoklu, 11’i çelişkili ve 37’si puan dışı tek öneri. Böylece %91,48 yalnız 7.632 puanlanabilen tek öneriyi kapsıyor. Tüm taramada 8.887 tek önerinin 70’i puan dışı. Ayrıca 4.210 çoklu, 100 çelişkili ve 282.710 önerisiz konum var. Kuralların sessiz kaldığı bir sözcükte mevcut sistem hâlâ seçim yapabilir.

## Kuralı doğrudan uygularsak ne olur?

P435’in kayıtlı iç seçici önerisi ile P541 tek önerisinin aynı kaynakla puanlanabildiği 908 adresi eşleştirdim. Yeni bir model çalıştırılmadı. Bu alt küme seçilmiş ve tekrarlı geliştirme verisidir.

| Kaynakla eşleşen | Dört ana dal | Diğer | Toplam |
|---|---:|---:|---:|
| İkisi de | 713 | 84 | 797 |
| Yalnız eski seçici | 57 | 26 | 83 |
| Yalnız ortak kural | 14 | 3 | 17 |
| İkisi de uyuşmuyor | 8 | 3 | 11 |

Eski seçici 880/908 (%96,92), kural 814/908 (%89,65) eşleşti. Tüm ortak öneriler eski seçimin yerine geçseydi 17 kazanıma karşı 83 kayıp, net 66 daha az eşleşme olurdu. Bu fark P539’a göre yeni kayıp sayısı değildir. Aynı 908 konumda P541’in P539’a göre kararı değişmedi. 83 riskin 36’sı K16.2’de. Bu 908 kayıttan tüm metne oran taşınamaz. A2 kabulü de burada ölçülmedi.

## Koruma sayaçları nasıl okunmalı?

- 1.834 kişi kontrolünde sekiz tek öneri de izinli. 1.796 konumda bu kurallar öneri vermedi, 30’unda çelişki var. Sıfır kişi ihlali bu sekiz kararı kapsıyor.
- 41 zarfın 31’inde tek öneri kaynakla eşleşti. Dokuz “ardından” ve bir “gereğince” konumunda eski çelişki sürdü. Bu on adreste yanlış bir tek yol seçilmedi.
- 257 eski eşleşmede yedi tek öneri, yedi çelişki, bir çoklu ve 242 önerisiz konum var. Yedi tek önerinin ikisinde “içinde” için eski seçime ters düşen karar var. Bu ikisi yukarıdaki 83’ün içinde. Ayrı 17 risk adresinin 16’sında eşleşme var. Kontrol grupları örtüşebilir.

## BPE ve gerçek kullanım

K16.2’de “karşı kanıt” ile 46 kararı ertelemek 41 eşleşmeyi ve beş uyuşmazlığı ayırıyor. Kalanların uyumu %63,65’ten %62,47’ye düşüyor. Zayıf bağları da ekleyince 277 eşleşme ve 90 uyuşmazlık erteleniyor, kalan uyum %57,21’e düşüyor. Bu işaretlerle toplu erteleme önermiyorum. Erteleme tablosu (yerel kayıt)

Gerçek BPE’ye dönüş oranı, son token sayısı ve dil modeli kaybı burada ölçülmedi. %91,48’in tamamlayıcısı ana gruptaki uyuşmazlık payı. P200’de haber devamında ölçülen %0,753 göreli kayıp azalması ve P201’de başka modelle görülen %1,135 kayıp artışı farklı görev ve koşullara ait. Hibrit başarımı için eşit bütçe, aynı hedefler ve içerik örtüşmesi denetlenmiş yeni belgeler gerekir.

## Kapanış kapsamı ve sonraki karar

- P416’nın 1.315 kartı 19 aileye ayrılmıştı. Üç yazım önerisi ile 52 eski aday eksiği ayrı kaldı. 62 dalın (yerel kayıt) 18’i P520’de kısmen öneri verdi, 17’sinde kaynak yolu bulunan konum var. 44 dal ortak taramaya uyarlanmadı. P541 dört ana dalı karşılaştırdı. 44 sayısı yanlış çözüm veya yapılacak deney sayısı değildir.
- 98 işaretin (yerel kayıt) 12’si ölçüldü, sekizi görüldü. A3’e doğrudan ulaştığı gösterilen üç yüzey işareti -madan/-meden, -maksızın/-meksizin ve -CA. Kalanlarda altı işaret hedef adaylarının tamamını, üçü komşu adaylarını ve aralığı, 44’ü bağ ve görevi, 42’si anlam veya göndergeyi gerektiriyor. Bunları çıkarım sırasında hazır varsayamayız.
- P503’ün eski seçicisinde (yerel kayıt) bilinen yazımlarda 24.326/25.498 (%95,40), yeni yazımlarda 4.620/5.733 (%80,59), bilinen kökün yeni çekiminde 1.968/2.131 (%92,35), eğitim ve eski aday havuzunda görülmeyip sözlükte doğru türle bulunan köklerde 780/873 (%89,35) tam eşleşme var. Gruplar örtüşür. Sözlük dışındaki 273 yeni kökün 383 kullanımında kaynak yolu adaylarda yok. A3 bu yolları seçemez. Sözlük desteği olan 305/318 öneri de bağlamı tek başına doğrulamıyor.

**Önerilen sonraki adım** eğitimden önce A3’ün gerçek girdileriyle hangi özelliklerin üretilebildiğini kayda bağlamak. İlk küçük karşılaştırmada P21’i sabit tutup eski seçiciyi, aynı girdili kontrolü ve erişimi doğrulanmış işaretlerin eklendiği A3’ü karşılaştıralım. 83 risk ve 17 kazanım adresini regresyon kontrolü olarak ayıralım. Her A3 için kendi A2’siyle doğru ve yanlış kabulü, reddedilen doğruları, aday eksiklerini ve gerçek BPE’ye dönüşü birlikte ölçelim. Görülmemiş kök ve yeni çekim sonuçlarını ayrı sunalım. Kişi ve zarf kontrollerinde sessiz veya çelişkili durumları tek doğru gibi saymayalım.

Bu değerlendirme ajan önerisidir. Kullanıcı onayı bekleyen eğitim ve kalibrasyon başlatılmadı. Üretim, P21, sözlük, etiketler, BPE ve kapalı TEST korundu.
