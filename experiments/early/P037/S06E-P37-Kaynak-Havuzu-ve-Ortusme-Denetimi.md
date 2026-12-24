# P37 — Kaynak havuzu ve örtüşme denetimi

**7 yayıncıdan 547 kaynak belge/oturum toplandı; 502 aday metin, 47.807 boşlukla ayrılan sözcük birimi tarandı.** Kaynakların yakalanan gövdeleri/girişleri/konuşma turları toplam 280.757 birim içeriyor. Bu aşama toplama ve denetimdir; bağımsız morfoloji başarımı ölçülmedi. P21, A1/A3/ID/BPE ve güven eşikleri değişmedi.

## Sonuç

33.063 geçmiş TRAIN/CALIB/DEV/yazılmış bağlam kaydına karşı alıntı, paragraf/tur/kod ve bağımsız cümle aralıkları tarandı. Ayrıca yakalanan kaynak gövdeleri de denetlendi. Yeni alıntılar birbirleriyle simetrik olarak karşılaştırıldı; aynı kaynak ailesi ilişkileri kaydedildi.

- Alıntılarda geçmişe karşı **6 aday** uyarı verdi. Bunlar “Neden?”, “Dikkat!”, “Teşekkür ederim.” gibi kısa ortak ifadeler; tek başına eğitim verisi sızıntısı değiller.
- Yakalanan kaynak içeriğinde geçmişe karşı **25 kaynak** uyarı verdi. Bulunan bütün eşleşmeler 1–3 sözcüklük ifadelerdi; bu dizine göre daha uzun bağlam eşleşmesi çıkmadı. Bu, görülmemiş bütün verilerle bağımsızlık kanıtı değildir.
- Havuz içinde **86 belge çifti**, **59 aday** uyarı verdi. Ortak selamlamalar/başlıklar/komutlar yanında aynı röportaj şablonu, çeviri bildirimi ve Avidemux'un kopyalanmış açıklaması bulundu. Bu sayı aynı sayıda kopya belge anlamına gelmez.
- Alıntı ve kaynak denetimini birlikte ele alınca **80 aday inceleme kuyruğunda**, **422 adayda otomatik örtüşme uyarısı yok**. Hiçbiri henüz nihai bağımsızlık onayı almış sayılmıyor.
- **9 kaynak grubu açık yapay zekâ içeriği beyanı nedeniyle çıkarıldı:** 8 destek oturumu ve ChatGPT ile üretilmiş sohbeti içeren 1 haber. İnsan açılış mesajı ayrı seçilerek aynı oturum geri sokulmadı. Başka 36 kaynak, sabit çıkarım kuralıyla yeterli doğal Türkçe bağlam vermedi.

## Alan ve yayıncı çeşitliliği

| Alan | Aday | Otomatik örtüşme uyarısı yok | Bu adaylarda yayıncı | Yayıncı sınırıyla kapasite üst sınırı |
|---|---:|---:|---:|---:|
| Sıradan Türkçe | 215 | 199 | 4 | 12/12 |
| Sohbet | 43 | 30 | 1 | 3/12 |
| Teknik | 58 | 45 | 2 | 6/12 |
| Özel ad / marka | 96 | 78 | 6 | 12/12 |
| Yabancı sözcük | 28 | 25 | 6 | 12/12 |
| Kod / URL | 19 | 8 | 3 | 6/12 |
| Bileşik sözcük | 43 | 37 | 5 | 12/12 |

Kapasite, alan başına aynı yayıncıdan en çok3 ve hedef12 hesabıdır; **uygunluk veya seçilmiş belge sayısı değildir**. Kaynak kökeni, kalite ve ortak üst kaynak incelemesi bu üst sınırı düşürebilir. Sohbet yalnız teknik destek konuşmalarından geliyor; gündelik sohbet çeşitliliğini temsil etmiyor. Yabancı sözcük alanındaki 19 aday çoğunlukla “internet/web/blog” gibi yerleşmiş alıntı sözcüklere dayanıyor; güçlü kod değiştirme örneği oldukları varsayılmadı. Bileşik gruplar da henüz dilbilimsel gold değil.

| Yayıncı grubu | Yakalanan kaynak |
|---|---:|
| globalvoices | 80 |
| journo | 80 |
| pardus_gonullu | 80 |
| wikimedia | 149 |
| ubuntu_tr | 69 |
| document_foundation | 59 |
| cc_turkey | 30 |

Kaynak metinler [Global Voices](https://globalvoices.org/about/global-voices-attribution-policy/), [Journo](https://www.journo.com.tr/hakkimizda), [Pardus Gönüllüleri](https://gonullu.pardus.org.tr/wp-content/uploads/2025/10/ToplulukKurallari-V03.pdf), Vikipedi, Ubuntu Türkiye Wiki, Ask LibreOffice ve [Creative Commons Türkiye](https://creativecommons.org.tr/creative-commons-turkiye/) üzerinden toplandı. Site beyanları ve lisans sayfaları yakalandı; metinlerin kaynak/katkıcı bağlantıları kayıtlı. Ask LibreOffice kullanım koşullarının vakıf sitesine yönlenmesinin kullanıcı katkılarına kapsamı ve Pardus'un güncel lisans metninin eski yazılara uygulanması son kaynak incelemesinde açık kalıyor. Ubuntu Türkiye Wiki'nin API beyanı GNU FDL1.3+; bütün havuza tek lisans atanmadı.

## Verinin nasıl çıkarıldığı

İlk havuz ve denetim sonuçları korunuyor: 517 kaynak, 481 aday. Kaynak incelemesinde viki düzenleme bağlantılarının gövdeye karıştığı görüldü. Bu arayüz parçaları bütün ilgili kaynaklara uygulanan HTML çıkarımıyla ikinci sürümde giderildi; 24 alıntının önce/sonra özeti kayıtlı. Eski örtüşme uyarıları kendiliğinden temiz sayılmadı. İkinci sürüme 30 CC Türkiye yazısı eklendi; açık yapay zekâ beyanlı kaynaklar ayrıldı. Bütün bunlar model tahminleri alınmadan yapıldı.

Sabit kaynak arama ve metin çıkarımı, her kaynağın URL'si, yakalama zamanı, yanıt baytları/SHA256'sı, yayıncısı, üst kaynağı, katkıcı atfı ve kullanım dayanağı saklandı. UTF-8 metin özeti ve Unicode aralıkları kaynaktan yeniden doğrulandı. Aday alanı/odak aralıkları kaynak metninden türetilmiş geçici toplama metadatasıdır; A1 adayları veya morfoloji doğruluk etiketleri kullanılmadı. 90 alıntıda tam paragraf/turu bölmemek için uzunluk istisnası var; ayrıca 3 yazıda WordPress kısa kodu kalıntısı nihai seçimden önce yeniden çıkarım gerektiriyor.

WP kaynaklarında ilk üç yayıncıdan 2023 öncesi yayınlanan ilk80 yazı; Vikipedi'de önceden yazılmış konu listesi girişleri; Ubuntu'da alfabetik ilk70 sayfa; LibreOffice'te Türkçe kategorisinin ilk iki sayfasındaki ilk8 mevcut tam tur; CC Türkiye'de son30 açık yazı yakalandı. Bunlar rastgele Türkiye nüfusu örneklemi değildir. Vikipedi girişleri tam madde değildir; uzun destek oturumlarında yakalanmayan turlar kalabilir. Teknik çeviriler, alıntılar ve kaynak soy ağacı ayrıca incelenmeli.

Vikipedi'nin sonraki istekleri429, KDE API403, bazı forum uçları sertifika hatası verdi. Bunlar başarısız keşif olarak kaydedildi; erişim denetimleri aşılmadı. Bu eksikler özellikle sohbet/teknik yayıncı çeşitliliğine yansıyor.

## Kontroller ve sonraki adım

18 yazılım testi geçti: Türkçe normalizasyon, gömülü geçmiş cümle, sıra bağımsız çift taraması, kendisiyle eşleşmeme, Unicode aralıkları, kaynak arayüzünün ayrılması, açık AI beyanı, ortak kaynak ailesi ve izinsiz URL engeli. 502 adayın metin özeti/ofseti/yakalanan kaynak aralığı ve 162 başarılı HTTP yakalamasının SHA256'sı doğrulandı. P36 makbuzu ve kararlı P21 kilidi öncesi/sonrası aynı.

**Sonraki dar iş:** sohbet için en az3 yeni yayıncı ve gündelik konuşma bağlamı; teknik/kod için ek yayıncılar; yabancı sözcük odağının güçlendirilmesi; kaynak ve şablon kuyruğunun karara bağlanması. Kaynak sayısını aynı sitelerden şişirmek bu eksikleri çözmez. Ardından P36'nın tohum3601/yayıncı sınırıyla84 ham belge seçimi dondurulur. Şu an seçilmiş84, insan gold'u, yeni model çıkarımı ve paketleme yok.

Kapalı TEST açılmadı. Eski sözlük/veri kökeni, indekslenmemiş deneyler, çeviri ve yeniden anlatımlar için otomatik örtüşmesizlik kesin bağımsızlık olarak sunulamaz. Bir sonraki çalışma bu veriyle model/eşik ayarlamamalı; önce değerlendirme kaynağının niteliğini tamamlamalı.

Dosyalar: okunabilir aday kataloğu (yerel kayıt), güncel aday havuzu (yerel kayıt), inceleme kaydı (yerel kayıt), alan bazında denetim (yerel kayıt), kaynak gövdesi denetimi (yerel kayıt), durum kaydı (yerel kayıt).
