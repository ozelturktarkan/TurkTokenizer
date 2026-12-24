# P257 · Çoğul adlar ve “çok”un kapsamı

15 Aralık 2026 · Kullanıcı koşusu (yerel kayıt) · Bağlam taslağı (yerel kayıt) · Eşleştirmeler (yerel kayıt) · İnceleme makbuzu (yerel kayıt)

**“Sağda çoğul ad varsa zarfı geri çek” kuralı için yeterli kanıt yok.** Sağdaki adın son eki çoğul olan 14 konumda kaynak “çok”u belirleyici (DET) olarak işaretliyor. Ancak bu 14 konumun hiçbiri P255’in hedefte ortak zarf önerisi koşullarını sağlamıyor. Ayrıca 19 çoğul bağlam arasında zamanı veya süreyi ifade eden bir sağ sözcük bulamadım. DEV’deki “çok yüzyıllar önce” örneği için doğrudan TRAIN karşılaştırması yok.

## Kapsam ve puanlar

P254’ün 1.385 konumu 212 belgeden, 1.322 cümle kaydından ve 1.296 bağlam imzasından geliyor. Birebir aynı metin ve birim tekilleştirildiğinde 1.359 konum kalıyor. P255’ten 674 kayıt, yani 661 farklı konum taşındı. Diğer 711 kayıt için kullanıcının koşusunda 673 metindeki 698 ayrı konum işlendi.

| P254 grubu | Toplam | Ortak öneri, ADV | Ortak öneri, zarf dışı | Diğer, ADV | Diğer, zarf dışı |
|---|---:|---:|---:|---:|---:|
| Eşiği geçti | 674 | 470 | 0 | 158 | 46 |
| Eşik altında | 657 | 312 | 0 | 67 | 278 |
| Eşik tanımsız | 54 | 46 | 0 | 0 | 8 |
| **Toplam** | **1.385** | **828** | **0** | **225** | **332** |

“Ortak öneri” iki A3’ün hedefte aynı zarf yolunu önermesinin yanında P251 yönlendirmesi, temel kolun uygun BPE dönüşü, diğer kolun MORPH kabulü ve fiziksel kimlik eşleşmesini de gerektiriyor. Koşul sağlanmadığında hangi alt koşulun engel olduğu P257’de kaydedilmedi. Eşik altındaki 312 ve eşiği tanımsız 46 ortak öneri kabul sayısına eklenemez.

828 ortak öneri 178 belge, 780 bağlam imzası ve 807 farklı metin-konum çifti içeriyor. **1.385 hedefin tamamı iki modelin dayandığı tam P21 seçicisinin eğitim kayıtlarında var.** Cümle, belge, sözcük, birim, bağlam imzası ve referans yolu eşleşti. Katman kayıtlarındaki P21 ağırlık özeti de eğitim kaydıyla aynı. P21 eğitim kodu (yerel kayıt) yalnız iç model için belge grubunu dışarıda bırakıyor. P254’ün beşli ayrımı sonradan öğrenilen puana ait. 828/828 uyumdan yeni sözcüklerde başarı sonucu çıkmaz.

## Çoğul bağlamları

P257 sonuç tablosu açılmadan önce [19 bağlam](COGUL.md), hedefin puanı ve kaynak türü gösterilmeden incelendi. Sağ sözcük çözümlemeleri görünüyordu. Altı konum P256’dan biliniyordu. Dilsel yorumlar ajan taslağıdır. Hedefin neyi nitelediği belirsizken bile sağdaki sözcüğün zaman bildirmediği açık olabilir.

| İki modelin aynı sağ yolu | Konum | Belge | “çok” kaynağı | Ortak öneri |
|---|---:|---:|---|---:|
| Ad kökü + çoğul | 11 | 10 | 11 DET | 0 |
| Türetim veya adlaşma + çoğul | 3 | 3 | 3 DET | 0 |
| Çoğuldan sonra başka ek | 3 | 3 | 2 DET, 1 ADV | 1 |
| Son tür zamir | 2 | 2 | 1 DET, 1 ADV | 1 |

- 14 son çoğul örneğinden altısı eşik üstünde, altısı eşik altında, ikisi eşiği tanımsız grupta. P256’daki ilk altı kayıt ve üç doğrudan çoğul aynen doğrulandı. 14 bağlam imzası, 13 belge var. 3.214.1 ve 3.214.19 aynı alıntıyı farklı başlangıçlarla tekrarlıyor.
- Türetim ve adlaşma örnekleri “gariplikler”, “iyiler” ve “terleyenler”. “Hepsi çok iyiler” bir yüklem, “elleri çok terleyenler” ise terlemenin derecesiyle okunabiliyor. “O daha çok panikler” için fiil okuması güçlü. P21 arşivinde “iyiler” için sıfat köklü yüklem ve “panikler” için `panikle + TAM_AOR + AGR_3_SING` yolları mevcut. Her iki örnekte kaynak ve modeller çoğul ad yolunda birleşse de bağlamın ayrıca incelenmesi gerekiyor.
- İki ortak öneri “çok yakınlarının” ve “en çok bunlara” örneklerinde. İlkinde çoğulu iyelik ve tamlayan ekleri izliyor. İkincisinde sağ sözcük yönelme durumunda bir zamir. İlki eşik altında, ikincisi eşiği tanımsız grupta.
- 19 konumda iki modelin sağ yolu aynı. 18 sağ yol kaynakla eşleşiyor. “Schiller’cilerde” için sağ kaynak çözümlenmemiş. Yalnız kaynakta veya tek modelde görülen çoğul yok. Tüm TRAIN’deki tek sağ yol ayrışması 3.118.5’te “geri” için ADV ve ADJ arasında.

## Eğitim dışında bırakılan belgelerden eski kayıtlar

P21 iç değerlendirme arşivinde (yerel kayıt) P257 ile birebir eşleşen 160 konum var. Bunlar iç seçici eğitiminin dışında bırakılmış 39 belge ve 150 bağlam imzası. Tam P21 eğitimine ise dahil edildiler. Aşağıdaki altı kayıt eski iç modelin A3 önerileridir. P185/P249 ortak önerileriyle veya A2 kabulleriyle toplanamaz.

| Kayıt | Parça | İç A3 | Kaynak | Bağlam yorumu |
|---|---|---|---|---|
| 3.78.43 | çok canlar | ADV | DET | Kişi sayısı okuması güçlü. |
| 3.214.1 ve 3.214.19 | çok şeyler | ADV | DET | İki kayıt, aynı alıntı. Miktar okuması güçlü. |
| 3.308.80 | daha çok panikler | DET | DET | Uyum var. “Panikler”in yüklem olma olasılığı incelenmeli. |
| 3.40.19 | en çok bunlara | ADV | ADV | Zarar görme derecesi karşılaştırılıyor. |
| 3.146.29 | en çok onlar | ADV | DET | “Onlar” özne. “En çok” çekilen acıyı karşılaştırıyor olabilir. |

Bu altı konumun tamamında hem ADV hem DET adayları mevcut. Doğrudan çoğul ad önünde miktar okumasını destekleyen eski uyuşmazlıklar yalnız iki ayrı belgeden geliyor. P21 iç değerlendirmesi daha önce kullanıldı. Bulgular geliştirme amaçlıdır.

## Karar ve öneri

A1, A2, A3, eğitim etiketleri ve eşikler değişmedi. P255’te P251’e göre **41 ek doğru ve 3 ek uyuşmazlık** korunuyor. İki CALIB koruması ve ayrı incelemeye açık DEV örnekleri yerinde. Yeni bir DEV, CALIB veya TEST koşusu başlatılmadı.

P258 için önce 160 arşiv kaydındaki A3 uyuşmazlıklarını incelemek yararlı olur. Hedefte ADV ve DET rekabetini, sağ sözcüğün olası yüklem oluşunu ve “en çok” gibi karşılaştırmaları ayrı tut. Aynı alıntıları aynı kanıt say. Kaynak sorunlarını seçici hatalarından ayır. Bu kayıtlar P185/P249 için doğrudan ret ölçütü vermez. Yeni model deneyi gerekirse A3’ün de ilgili belgeleri görmediği bir düzen kur.

Her iki koşu makbuzu, 20 hazırlık girdisi, 14 ara kayıt bölümü, P254 ve P255 bağlantıları, tüm kaynak konumları ve grup toplamları doğrulandı. Rapor ve özgün koşu dosyaları korunuyor.
