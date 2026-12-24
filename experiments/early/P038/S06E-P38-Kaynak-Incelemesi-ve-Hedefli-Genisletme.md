# P38 — Kaynak incelemesi ve hedefli genişletme

**P37'nin 80 adaylık örtüşme kuyruğu karara bağlandı; 104 yeni kaynak yakalamasından 72 aday eklendi.** Güncel havuz 574 aday ve55.135 boşlukla ayrılan birim içeriyor. P21/A1/A3/ID/BPE ve eşikler değişmedi; eğitim, gold veya model çıkarımı yapılmadı.

## Örtüşme kararları

P37 kuyruğundaki61 adayın uyarıları ortak ifade/başlık/standart komut kaynaklıydı. Diğer19 aday ortak kaynak ailelerine bağlandı: aynı APT belgesi, aynı Avidemux tanımı, ortak röportaj soru dizisi, aynı etkinliğin özeti ve tekrar eden duyuru şablonları. Bu ailelerden son kümeye en fazla bir belge alınabilecek. Ortak kaynağı farklı belge adıyla bağımsız sayma yolu kapatıldı.

Yeni havuz tekrar tarandı. Son denetimde 197 çift için {'SHARED_SOURCE_FAMILY_AT_MOST_ONE_SELECTED': 30, 'DISMISSED_NON_DIAGNOSTIC_COMMON_CONTENT': 164, 'UNRESOLVED_CONTEXT_REVIEW': 3} kararları var. Henüz açıklanmamış otomatik örtüşme adayı sayısı 3. Yeni kaynak gövdelerinde tarihçeye çıkan kısa ifadeler de ayrı incelendi; 'Neyse', 'Elbette' veya 'Günaydın' gibi ifadeler sızıntı diye etiketlenmedi. P36'nın otomatik eşleşme kuralı/eşiği aynen duruyor; yalnız görülen her kanıt için inceleme gerekçesi yazıldı. Bütün ilk uyarılar korunuyor.

Bu, indekslenmemiş tarihçe, çeviri kaynakları veya sözlük kökeni bakımından tam bağımsızlık beyanı değildir. İncelemeyi Codex ajanı yaptı; insan gold'u veya iki bağımsız insan değerlendirmesi olarak sunulamaz.

## Eklenen kaynaklar ve kalite düzeltmeleri

- MDN'nin Türkçe içerik kaldırılmadan önceki sabit sürümünden48 dokümantasyon sayfası yakalandı: `ee3b1c87e3c8e72ca130943eed260ad642246581`. [MDN kaynak ve atıf koşulları](https://developer.mozilla.org/en-US/docs/MDN/Writing_guidelines/Attrib_copyright_license) kayıtlıdır. Eski teknik içerik yalnız dil örneği; güncel yazılım kullanım tavsiyesi olarak sunulmuyor.
- Python'un Türkçe belgelerinden26 sayfa; Türkçe Vikipedi topluluk tartışmalarının2020 yılındaki12 aylık arşivi; OpenStreetMap Türkiye kategorisinden18 açık oturum yakalandı. Toplam104 kaynağın32'si yeterli Türkçe bağlam çıkarımı sağlayamadı. Python öğreticisinin farklı bölümleri tek kaynak ailesinde tutuluyor; tek kitaptan ayrı bağımsız belgeler üretilmedi.
- OpenStreetMap'ten çıkan13 adayın kullanıcı katkısı yeniden kullanım lisansı açıkça doğrulanmadı. Harita lisansı veya kullanım şartları sayfasının kendi lisansı forum mesajlarına uygulanmadı; bunlar yalnız inceleme havuzunda ve seçim engelli.
- [FastAPI Türkçe sayfasının](https://fastapi.tiangolo.com/tr/learn/) AI çeviri beyanı yakalandı; bu kaynak ailesi doğal ana havuza eklenmedi.
- Yabancı sözcük odak aramasındaki parça eşleşmesi giderildi: `mousepad` içinden `mouse`, `printf` içinden `print` gibi sayımlar artık yapılmıyor. Kod/URL içindeki eşleşmeler ve yalnız yaygın alıntı sözcükler güçlü yabancı-dil odağı sayılmıyor.25 aday bu odak koşulunu karşılamıyor. Ham metinleri silinmedi; alan uygunluğu açıkça engellendi. Bu sezgisel odak denetimi dilsel gold veya tam bir yabancı sözcük sınıflandırıcısı değil; kaçırdığı çekimli biçimler son incelemede ele alınabilir.
- Vikipedi alıntılarındaki12 arayüz 'yanıtla' denetimi kaynağın HTML sınıfından ayrıştırılarak kaldırıldı. Kaynak ve alıntının önce/sonra hash'leri korundu; imza/zaman damgası ve doğal yazım korunuyor. Ocak örneği idari duyuru olduğundan konuşma örneği seçimine ayrıca kapatıldı. Diğer topluluk konuşmaları da gündelik özel sohbetin temsilcisi sayılmıyor.

## Güncel durum

| Alan | Havuz | Yeni aday | Ajan ön denetimini geçen | Kaynak/yayıncı sınırıyla mümkün sayı |
|---|---:|---:|---:|---:|
| Sıradan Türkçe | 215 | 0 | 215 | 12/12 |
| Sohbet | 68 | 25 | 54 | 6/12 |
| Teknik | 83 | 25 | 70 | 10/12 |
| Özel ad / marka | 103 | 7 | 99 | 12/12 |
| Yabancı sözcük | 29 | 1 | 3 | 3/12 |
| Kod / URL | 33 | 14 | 26 | 10/12 |
| Bileşik sözcük | 43 | 0 | 42 | 12/12 |

Ön denetimden 509 aday geçiyor; 65 adayın somut engeli var. Bunlar25 yetersiz yabancı odak,22 açılmamış MDN makrosu,13 belirsiz forum kullanım dayanağı,3 WordPress kısa kod kalıntısı,1 belge içi tekrar ve1 idari duyuru. Bu engeller çözülmeden ilgili kayıtlar son örnekleme giremiyor. Makro/şablon artığı normal Türkçe metin diye kabul edilmiyor.

Tohum3601, alan başına12, yayıncı başına3 ve ortak kaynak aileleri birlikte uygulanınca **65/84** aday için yalnız bir kapasite hesabı elde ediliyor. Bu son küme seçimi değildir; kapasite hesabı için kullanılan kimlikler değerlendirme girdisi olarak dondurulmadı. Kaynak kökeni, lisans istisnaları, panel niteliği ve bağımsız insan etiketleme koşulları hâlâ açık. Eski P37 kapasitesiyle fark bir model başarımı değişikliği değildir; kaynak ve odak sayımı artık daha sıkıdır.

## Sonraki dar iş

Önce mevcut MDN makrolarını kaynağın tanımlı görüntüleme kurallarıyla çözmek ve3 WordPress kalıntısını gidermek, eldeki teknik/kod çeşitliliğini kullanılabilir hale getirir. Yabancı sözcük alanı için en az9 güçlü bağlam ve sohbet için en az2 ek uygun yayıncı gerekir; aynı destek sitesinden çok sayıda sayfa toplamak bu açığı kapatmıyor. OpenStreetMap kullanıcı içeriği lisansı açıklığa kavuşursa bir yayıncı katkısı sağlayabilir; henüz izin varmış gibi davranılmıyor. Sonra son kaynak incelemesi ve84 ham örnek dondurma, ardından kör gold/ID eşlemesi ve tek sabitP21 ölçümü gelir.

16 yazılım testi geçti.574 adayın ham metin/hash/kaynak aralığı ve odak ofsetleri ile 120 başarılı yeni HTTP yakalamasının SHA256'sı doğrulandı. P37'nin380 hash'li makbuzu ve P21 kilidi aynı. Kapalı TEST açılmadı; yeni doğruluk yüzdesi veya paketleme hazırlığı iddiası yok.

Güncel dosyalar: [completion.json](results_architecture_p38/completion.json), incelenmiş aday havuzu (yerel kayıt), inceleme kaydı (yerel kayıt), örtüşme kararları (yerel kayıt), kaynak lisans kayıtları (yerel kayıt). Ara aşama readiness/final-readiness dosyaları kronolojik denetim kanıtıdır; güncel giriş completion.json'dur.
