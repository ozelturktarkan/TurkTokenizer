# Deney arşivi · P1–P609

[Proje](../README.md) · [Dosya dizini (JSON)](index.json) · [P609 sonuçları](p609_rust_bpe/SONUC.md) · [RC2 kaynakları](p607_bagimsiz_rust_rc2/rc2/native/)

Bir aşamanın raporuna gitmek için **P numarasını**, kaynaklarına ve ölçüm dosyalarına ulaşmak için **başlığını** seçin. Tüm aşamalar bu sayfada. Tarayıcının arama işleviyle sözcük veya numara arayabilirsiniz.

<a id="donemler"></a>

| Dönem | Çalışma |
|---|---|
| [P1–P23](#p1) | Aday motoru, sözcük sınırları ve P21 temeli |
| [P24–P68](#p24) | Güven kapısı, veri incelemesi ve ilk BPE ölçümleri |
| [P69–P119](#p69) | Rust çekirdeği, bellek, hız ve eşdeğerlik |
| [P120–P144](#p120) | Qwen, YÖNT ve soru deneyleri |
| [P145–P200](#p145) | Küçük modeller, seçiciler ve metin devamı |
| [P201–P259](#p201) | Token sınırları, web örnekleri ve bağlam |
| [P260–P309](#p260) | Aday eksiği, fiilimsiler ve ilk desen arşivi |
| [P310–P365](#p310) | Ad grupları, zarflar ve eylem bağları |
| [P366–P415](#p366) | İyelik, belirtme ve kökten bağımsız desenler |
| [P416–P475](#p416) | Ortak kurallar ve 62 dalın denetimi |
| [P476–P541](#p476) | TRAIN taramaları, sözlük ve hata denetimi |
| [P542–P573](#p542) | A3 eğitimleri, A2 kalibrasyonu ve RC1 |
| [P574–P609](#p574) | Bağlam kuralları, Rust RC2 ve BPE karşılaştırması |

## Kayıtları okuma

P numaraları deneyleri, tasarım kararlarını, hata incelemelerini ve paket aşamalarını kapsar. Rapor sütununda her çalışmanın kendi bulgularına ve sınırlamalarına ulaşabilirsiniz. Bazı aşamaların ortak raporu vardır. P283A ve P284A ek incelemeleri de kendi ana kayıtlarında yer alır.

İlk çalışmalar [early](early/) altında toplanmıştır. [Ortak Python dosyaları](early/shared/) ve [A2/A3 bileşenleri](early/a23/) birden fazla çalışma tarafından kullanılır. P129’un daha önce yayımlanmış kaynakları ile sonuçları korunmuştur. [Eski depo dalları](../ARSIV.md) ayrıca listelenir.

Bu arşiv kaynak kodlarını, yöntemleri, kararları ve ölçüm özetlerini içerir. Eski betikler, özgün dizinleri ve önbellekleri bulunan araştırma ortamını varsayar. Ham derlemler, model ağırlıkları, özel çalışma dizinleri, günlükler ve tekrarlanan büyük HTML arşivleri dağıtıma dahil edilmedi. Bazı kaynak alıntıları kısaltıldı. Bilgisayara özgü yollar sadeleştirildi. Yerel kayıt ibaresi özgün koşudaki dosyayı gösterir.

Deney klasörlerindeki makbuzlar özgün koşulara aittir. Bu depodaki kopyaların SHA-256 değerleri [paket listesinde](../PACKAGE-MANIFEST.json) tutulur. Hazır motor ve model dosyaları için [RC2 paketini](https://github.com/ozelturktarkan/TurkTokenizer/releases/tag/v0.2.0-rc.2) kullanın. [Lisans ve kaynak bildirimleri](../THIRD_PARTY_NOTICES.md).

<a id="p1"></a>

## P1–P23 · Aday motoru, sözcük sınırları ve P21 temeli

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P1](early/P001/S06E-E05-P1-degerlendirmesi.md) | [Ses sınıfları ve telaffuz onarımı](early/P001/) | Rapor | — |
| [P2](early/P002/S06E-E05-P2-degerlendirmesi.md) | [Sözcüksel çözümleme](early/P002/) | Rapor | — |
| [P3](early/P003/S06E-P3-YONT-degerlendirmesi.md) | [YÖNT ve dil bilgisi çözümleyicisi](early/P003/) | Rapor | — |
| [P4](early/P004/S06E-P4-Atomik-Hata-Haritasi-ve-Kestirmeler.md) | [Atomik hata haritası ve dilbilgisel kestirmeler](early/P004/) | Rapor | — |
| [P5](early/P005/S06E-P5-Gemini-Yol-Haritasi-Degerlendirmesi-ve-Sonuc.md) | [Gemini yol haritasının değerlendirmesi ve S06E-P5 sonucu](early/P005/) | Rapor | — |
| [P6](early/P006/S06E-P6-1-Siki-Kabul-Sonuc.md) | [Morfolojik kabul ve güven denetimi](early/P006/) | Rapor | — |
| [P7](early/P007/S06E-P7-Ilk-Kestirme-Paketi-Sonuc.md) | [İlk kestirme kurallar](early/P007/) | Rapor | — |
| [P8](early/P008/S06E-P8-Uygulama-Sonucu.md) | [Aday motoru ve mimari](early/P008/) | Rapor | — |
| [P9](early/P009/S06E-P9-Uygulama-Sonucu.md) | [Aday seçimi ve güven kapısı](early/P009/) | Rapor | — |
| [P10](early/P010/S06E-P10-Uygulama-Sonucu.md) | [Aday temsili ve değerlendirme](early/P010/) | Rapor | — |
| [P11](early/P011/S06E-P11-Uygulama-Sonucu.md) | [Aday temsili ve güven sınırı](early/P011/) | Rapor | — |
| [P12](early/P012/S06E-P12-Egitim-Hedefi-Temizligi-Sonuc.md) | [Eğitim hedefi temizliği ve birlikte yeniden eğitim](early/P012/) | Rapor | — |
| [P13](early/P013/S06E-P13-Baglam-Secimi-Sonuc.md) | [/ P13W: komşu adaylarla bağlam seçimi](early/P013/) | Rapor | — |
| [P14](early/P014/S06E-P14-Baglam-Etiketleri-Sonuc.md) | [Bağlamı yanlış öğreten iyelik etiketlerinin onarımı](early/P014/) | Rapor | — |
| [P15](early/P015/S06E-P15-Yerel-Baglam-Dengesi-Sonuc.md) | [Yerel/bağlam dengesi kontrolü ve yanlış kaynak hedefleri](early/P015/) | Rapor | — |
| [P16](early/P016/S06E-P16-Duzeltilmis-Veri-ve-Secici-Sonuc.md) | [Düzeltilmiş kaynakla eşit boyutlu seçici kontrolü ve yeniden kalibrasyon](early/P016/) | Rapor | — |
| [P17](early/P017/S06E-P17-Baglam-Egitimi-ve-Ortak-Kapi-Sonuc.md) | [Bağlam eğitimi ve seçici–güven kapısının ortak değerlendirmesi](early/P017/) | Rapor | — |
| [P18](early/P018/S06E-P18-Baglam-Bilgili-Guven-Kapisi-Sonuc.md) | [Bağlam bilgisini kullanan güven kapısı](early/P018/) | Rapor | — |
| [P19](early/P019/S06E-P19-Ortak-Baglam-ve-Yeniden-Egitim-Sonuc.md) | [Ortak bağlam ve birlikte yeniden eğitim](early/P019/) | Rapor | — |
| [P20](early/P020/S06E-P20-Sozcuk-Siniri-ve-Guvenli-Hedef-Aktarimi-Sonuc.md) | [Sözcük grubu sınırı ve güvenli hedef aktarımı](early/P020/) | Rapor | — |
| [P21](early/P021/S06E-P21-Sifat-CA-Adaylari-ve-Ortak-Yeniden-Egitim-Sonuc.md) | [P21 adayları ve sabit temsil](early/P021/) | Rapor | — |
| [P22](early/P022/S06E-P22-Morfolojik-Baglam-ve-Sinirli-Duzeltme-Sonuc.md) | [Morfolojik bağlam ve sınırlı düzeltme](early/P022/) | Rapor | — |
| [P23](early/P023/S06E-P23-Egitim-Etiketlerini-Ayirma-ve-Yeniden-Egitim-Sonuc.md) | [Eğitim etiketlerini ayırma ve yeniden eğitim](early/P023/) | Rapor | — |

[Dönemlere dön](#donemler)

<a id="p24"></a>

## P24–P68 · Güven kapısı, veri incelemesi ve ilk BPE ölçümleri

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P24](early/P024/S06E-P24-P21-Kararli-Surum-ve-A2-A3-Gecisi.md) | [P21'i sabitleme ve A2/A3 geliştirmesine geçiş](early/P024/) | Rapor | — |
| [P25](early/P025/S06E-P25-A2-Kalibrasyon-Deneyi-Sonuc.md) | [P21 sabitken A2 kalibrasyonu](early/P025/) | Rapor | — |
| [P26](early/P026/S06E-P26-A3-Komsu-Harf-Baglami-ve-Yeni-A2-Sonuc.md) | [A3 komşu harf bağlamı ve yeni A2](early/P026/) | Rapor | — |
| [P27](early/P027/S06E-P27-A3-Cumle-Zinciri-ve-Iki-Yeni-A2-Sonuc.md) | [Cümlede aday olasılıklarını birlikte değerlendirme](early/P027/) | Rapor | — |
| [P28](early/P028/S06E-P28-Donmus-A3-Roles-Kanitli-A2-Sonuc.md) | [P21 seçimi sabit, roles kanıtı yalnız A2'de](early/P028/) | Rapor | — |
| [P29](early/P029/S06E-P29-A2-Ic-Ice-Belge-Dogrulamasi-Sonuc.md) | [P28 A2 tarifinin belge dışında doğrulanması](early/P029/) | Rapor | — |
| [P30](early/P030/S06E-P30-A2-TRAIN-Belge-Kararliligi-Sonuc.md) | [A2 roles kanıtının TRAIN belgesine bağımlılığı](early/P030/) | Rapor | — |
| [P31](early/P031/S06E-P31-Paketleme-Hazirligi-ve-Yol-Haritasi.md) | [Paketleme hazırlığı ve ürün yol haritası](early/P031/) | Rapor | — |
| [P32](early/P032/S06E-P32-Mimari-Doygunluk-Arastirmasi.md) | [Mimari doygunluk araştırması](early/P032/) | Rapor | — |
| [P33](early/P033/S06E-P33-A2-Ciftli-Siralama-Deneyi-Sonuc.md) | [A2 öğrenme hedefini değiştiren ilk varyasyon](early/P033/) | Rapor | — |
| [P34](early/P034/S06E-P34-A2-Mutlak-Komsu-Uyumu-Deneyi-Sonuc.md) | [Seçilen analizin mutlak komşu uyumu](early/P034/) | Rapor | — |
| [P35](early/P035/S06E-P35-A2-Kanit-Etkilesimleri-Deneyi-Sonuc.md) | [Mevcut A2 kanıtlarının etkileşimi](early/P035/) | Rapor | — |
| [P36](early/P036/S06E-P36-Bagimsiz-Degerlendirme-Protokolu.md) | [Bağımsız değerlendirme protokolü hazır](early/P036/) | Rapor | — |
| [P37](early/P037/S06E-P37-Kaynak-Havuzu-ve-Ortusme-Denetimi.md) | [Kaynak havuzu ve örtüşme denetimi](early/P037/) | Rapor | — |
| [P38](early/P038/S06E-P38-Kapanis-Eki.md) | [Kaynak incelemesi — kapanış eki](early/P038/) | Rapor | — |
| [P39](early/P039/S06E-P39-Kaynak-Onarimi-ve-Baglam-Denetimi.md) | [Kaynak onarımı ve bağlam denetimi](early/P039/) | Rapor | — |
| [P40](early/P040/S06E-P40-Kaynak-Genisletme-ve-Sohbet-Sinir-Denetimi.md) | [Kaynak genişletme ve sohbet sınır denetimi](early/P040/) | Rapor | — |
| [P41](early/P041/S06E-P41-Kaynak-Aciklarinin-Tamamlanmasi.md) | [Kaynak açıklarının tamamlanması](early/P041/) | Rapor | — |
| [P42](early/P042/S06E-P42-Kaynak-Incelemesi-ve-Insan-Paketleri.md) | [Kaynak incelemesi ve insan çalışma paketleri](early/P042/) | Rapor | — |
| [P43](early/P043/S06E-P43-Incelemeci-Bulgulari-ve-Kaynak-Kapisi.md) | [İncelemeci bulguları ve kaynak inceleme teslimi](early/P043/) | Rapor | — |
| [P44](early/P044/S06E-P44-Kaynak-Yedekleri-ve-Sohbet-Acigi.md) | [Kaynak yedekleri ve kalan sohbet açığı](early/P044/) | Rapor | — |
| [P45](early/P045/S06E-P45-HTML-Duzeltmeleri-ve-Kaynak-Notlari.md) | [HTML düzeltmeleri ve kaynak inceleme notları](early/P045/) | Rapor | — |
| [P46](early/P046/S06E-P46-Vikipedi-Ileti-Aktarimi-Onarimi.md) | [Vikipedi ileti aktarımı onarımı](early/P046/) | Rapor | — |
| [P47](early/P047/S06E-P47-Kaynak-Toplama-Tamamlandi.md) | [Kaynak toplama tamamlandı](early/P047/) | Rapor | — |
| [P48](early/P048/S06E-P48-Gemini-Bulgulari-ve-Kaynak-Listesi-Duzeltmesi.md) | [Gemini bulgularının değerlendirilmesi](early/P048/) | Rapor | — |
| [P49](early/P049/S06E-P49-Kaynak-Teslimi-ve-Morfoloji-Hazirligi.md) | [Kaynak teslimi ve morfoloji hazırlığı](early/P049/) | Rapor | — |
| [P50](early/P050/S06E-P50-Kaynak-Kullanim-Kanitlari.md) | [Kaynak kullanım kanıtları](early/P050/) | Rapor | — |
| [P51](early/P051/S06E-P51-Kaynak-Kararinin-Sonraki-Adimi.md) | [Kaynak kararının sonraki adımı](early/P051/) | Rapor | — |
| [P52](early/P052/S06E-P52-Kaynaklari-Sabitleme-ve-Morfoloji-Calismasi.md) | [Kaynaklar sabitlendi, morfoloji çalışması başladı](early/P052/) | Rapor | — |
| [P53](early/P053/S06E-P53-Dilsel-Okumalar-ve-Sozluk-ID-Eslemesi.md) | [778 sözcüklük ilk okuma ve sözlük ID önerileri](early/P053/) | Rapor | — |
| [P54](early/P054/README-BETA.md) | [P21 kurulabilir Python beta paketi](early/P054/) | Rapor | — |
| [P55](early/P055/P21-84-METIN-SONUCLARI.md) | [84 metinde morfoloji ön değerlendirmesi](early/P055/) | Rapor | — |
| [P56](early/P056/P21-BPE-KARSILASTIRMA-P56.md) | [TürkTokenizer P21 / byte-BPE kullanım karşılaştırması](early/P056/) | Rapor | — |
| [P57](early/P057/P21-BPE-MORFOLOJI-EK-KANAL-P57.md) | [BPE ana akışına P21 morfoloji bilgisi ekleme](early/P057/) | Rapor | — |
| [P58](early/P058/P21-OPTIMIZASYON-YOL-HARITASI-P58.md) | [Optimizasyon önerilerinin değerlendirilmesi ve yol haritası](early/P058/) | Rapor | — |
| [P59](early/P059/P21-CALISMA-KATMANI-P59.md) | [P21 çıktısını koruyan çalışma katmanı](early/P059/) | Rapor | — |
| [P60](early/P060/P21-GECIS-CAGRISI-OPTIMIZASYONU-P60.md) | [Aynı P21 geçişlerini daha düşük çağrı maliyetiyle yürütme](early/P060/) | Rapor | — |
| [P61](early/P061/P21-BELLEK-ORTAKLASTIRMA-P61.md) | [Codec metinlerini yükleme sırasında ortaklaştırma](early/P061/) | Rapor | — |
| [P62](early/P062/P21-OPTIMIZE-PAKET-ADAYI-P62.md) | [P21 için kurulabilir optimize paket adayı](early/P062/) | Rapor | — |
| [P63](early/P063/P21-SABLONLU-KOMPAKT-CODEC-P63.md) | [Şablonlu kompakt codec deneyi](early/P063/) | Rapor | — |
| [P64](early/P066/P21-BELLEK-VE-HIZ-DENEYLERI-P64-P66.md) | [P63 sonrası bellek ve hız denemesi](early/P064/) | Rapor | — |
| [P65](early/P066/P21-BELLEK-VE-HIZ-DENEYLERI-P64-P66.md) | [Bellek ve hız denemelerinin ikinci aşaması](early/P065/) | Rapor | — |
| [P66](early/P066/P21-BELLEK-VE-HIZ-DENEYLERI-P64-P66.md) | [P64–P66 karşılaştırması](early/P066/) | Rapor | — |
| [P67](early/P067/P21-KOMPAKT-PAKET-VE-UZUN-AKIS-P67.md) | [P67 kompakt paket ve uzun akış doğrulaması](early/P067/) | Rapor | — |
| [P68](early/P068/P21-OZELLIK-ONBELLEKLERI-P68.md) | [Özellik önbelleklerinin bellek ve hız deneyi](early/P068/) | Rapor | — |

[Dönemlere dön](#donemler)

<a id="p69"></a>

## P69–P119 · Rust çekirdeği, bellek, hız ve eşdeğerlik

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P69](P69-20260915/P69-UZUN-AKIS-RAPORU.md) | [Uzun metin akışında bellek](P69-20260915/) | Rapor | — |
| [P70](P70-20260915/P70-BELLEK-RAPORU.md) | [Bellek ölçümü](P70-20260915/) | Rapor | — |
| [P71](P71-20260915/P71-NATIVE-CEKIRDEK-RAPORU.md) | [Python dışı A3 toplama çekirdeği](P71-20260915/) | Rapor | — |
| [P72](P72-20260915/P72-NATIVE-OZELLIK-RAPORU.md) | [Yerel A3 özellik çıkarımı ve puan toplama](P72-20260915/) | Rapor | — |
| [P73](P73-20260915/P73-NATIVE-A23-RAPORU.md) | [Yerel A3 karar ve A2 güven hesapları](P73-20260915/) | Rapor | — |
| [P74](P74-20260915/P74-NATIVE-CODEC-RAPORU.md) | [Yerel codec ve ortografik sınır kararı](P74-20260915/) | Rapor | — |
| [P75](P75-20260915/P75-NATIVE-HAM-PLAN-RAPORU.md) | [Yerel ham metin planı ve korunmuş aralıklar](P75-20260915/) | Rapor | — |
| [P76](P76-20260915/P76-NATIVE-SOZLUK-RAPORU.md) | [A1 sözlük katmanı ve kök seçimi](P76-20260915/) | Rapor | — |
| [P77](P77-20260915/P77-NATIVE-YUZEY-RAPORU.md) | [A1 başlangıç ve yüzey kuralları](P77-20260915/) | Rapor | — |
| [P78](P78-20260915/P78-NATIVE-KURAL-RAPORU.md) | [A1 kuralları ve durum genişletmesi](P78-20260915/) | Rapor | — |
| [P79](P79-20260916/P79-RUST-ARAMA-RAPORU.md) | [Rust araması ve tipli yol denetimi](P79-20260916/) | Rapor | — |
| [P80](P80-20260916/P78-BPE-KARSILASTIRMA-P80.md) | [P78 ile BPE karşılaştırması](P80-20260916/) | Rapor | — |
| [P81](P81-20260916/REPORT.md) | [Python gerektirmeyen tam Rust çalışma zamanı](P81-20260916/) | Rapor | — |
| [P82](P82-20260916/REPORT.md) | [Daha hızlı, daha az bellek kullanan Rust çalışma zamanı](P82-20260916/) | Rapor | — |
| [P83](P83-20260916/REPORT.md) | [Dinamik ek şablonu deneyi](P83-20260916/) | Rapor | — |
| [P84](P84-20260916/REPORT.md) | [Güçlü BPE ve kökte boşluk işareti](P84-20260916/) | Rapor | — |
| [P85](P85-20260916/REPORT.md) | [Kök ve ek paketini tek ana konumda birleştirme](P85-20260916/) | Rapor | — |
| [P86](P86-20260916/REPORT.md) | [Aynı sonuçla daha hızlı Rust çözümleme](P86-20260916/) | Rapor | — |
| [P87](P87-20260916/REPORT.md) | [Bağlam ve CRC32 tekrarlarının kaldırılması](P87-20260916/) | Rapor | — |
| [P88](P88-20260917/REPORT.md) | [Aday üretiminde geçici kopyalar](P88-20260917/) | Rapor | — |
| [P89](P89-20260917/REPORT.md) | [İmkansız ek geçişlerini erken eleme](P89-20260917/) | Rapor | — |
| [P90](P90-20260917/REPORT.md) | [Tamamlanan sıcak yol tanısı](P90-20260917/) | Rapor | — |
| [P91](P91-20260917/REPORT.md) | [Runtime aday hazırlığının yeniden kullanımı](P91-20260917/) | Rapor | — |
| [P92](P92-20260917/REPORT.md) | [Encode yolunda JSON tekrarları](P92-20260917/) | Rapor | — |
| [P93](P93-20260917/REPORT.md) | [Metin grubu bağlam hazırlığı](P93-20260917/) | Rapor | — |
| [P94](P94-20260917/REPORT.md) | [Kalan sürenin tanısı](P94-20260917/) | Rapor | — |
| [P95](P95-20260917/REPORT.md) | [Encode-only rapor nesneleri](P95-20260917/) | Rapor | — |
| [P96](P96-20260917/REPORT.md) | [Deskriptörleri geçici String oluşturmadan hashleme](P96-20260917/) | Rapor | — |
| [P97](P97-20260917/REPORT.md) | [Bağlam hedeflerinin geçici dizgileri](P97-20260917/) | Rapor | — |
| [P98](P98-20260917/REPORT.md) | [Puanlayıcı için doğrudan özellik indeksleri](P98-20260917/) | Rapor | — |
| [P99](P99-20260917/REPORT.md) | [Başarısız derleme kaydı](P99-20260917/) | Rapor | — |
| [P100](P100-20260917/REPORT.md) | [JSON kapsayıcılarını tek çıktı tamponunda birleştirme](P100-20260917/) | Rapor | — |
| [P101](P101-20260917/REPORT.md) | [P100 sonrası darboğaz tanısı](P101-20260917/) | Rapor | — |
| [P102](P102-20260917/REPORT.md) | [JSON dizgilerinde toplu UTF8 kopyalama](P102-20260917/) | Rapor | — |
| [P103](P103-20260917/REPORT.md) | [Arama içinde geçici Node belleğini yeniden kullanma](P103-20260917/) | Rapor | — |
| [P104](P104-20260917/REPORT.md) | [Kural sabitlerini kopyalamadan karşılaştırma](P104-20260917/) | Rapor | — |
| [P105](P105-20260917/REPORT.md) | [Kural araması alt aşamalarının maliyeti](P105-20260917/) | Rapor | — |
| [P106](P106-20260917/REPORT.md) | [Bağlamı sabit alan adlarıyla kurma](P106-20260917/) | Rapor | — |
| [P107](P107-20260923/REPORT.md) | [Türkçe/ASCII son ünlü taraması](P107-20260923/) | Rapor | — |
| [P108](P108-20260923/REPORT.md) | [Gereksiz fonetik dönüşümü atlama](P108-20260923/) | Rapor | — |
| [P109](P109-20260923/OZET.md) | [Bellek artışının kaynağı](P109-20260923/) | Ölçüm durdu | — |
| [P110](P110-20260923/REPORT.md) | [Rust bellek kaynağı tanısı](P110-20260923/) | Rapor | — |
| [P111](P111-20260923/REPORT.md) | [Exact lookup indeksi](P111-20260923/) | Rapor | — |
| [P112](P112-20260923/FAILURE.md) | [Derleme aşamasında başarısız](P112-20260923/) | Hata kaydı | — |
| [P113](P113-20260923/REPORT.md) | [Aday alma aşamasının tanısı](P113-20260923/) | Rapor | — |
| [P114](P114-20260923/REPORT.md) | [Aynı Rust ikilisiyle 4 ve 8 MiB aday önbelleği](P114-20260923/) | Rapor | — |
| [P115](P115-20260923/REPORT.md) | [4 MiB referansta aramanın iç maliyeti](P115-20260923/) | Rapor | — |
| [P116](P116-20260923/REPORT.md) | [Değişmeyen ek ön filtresi planı](P116-20260923/) | Rapor | — |
| [P117](P117-20260923/REPORT.md) | [Hedef başına izinli kural listesi](P117-20260923/) | Rapor | — |
| [P118](P118-20260923/REPORT.md) | [Kural uygulamasının örneklemeli maliyet tanısı](P118-20260923/) | Rapor | — |
| [P119](P119-20260923/REPORT.md) | [Durum geçişlerinde sabit alan adlarını paylaşma](P119-20260923/) | Rapor | — |

[Dönemlere dön](#donemler)

<a id="p120"></a>

## P120–P144 · Qwen, YÖNT ve soru deneyleri

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P120](P120-20260923/OZET.md) | [CUDA model denetimi](P120-20260923/) | CUDA hatası | — |
| [P121](P121-20260923/OZET.md) | [Kaynak ayrımının geçersiz sayılması](P121-20260923/) | Geçersiz | — |
| [P122](P122-20260923/REPORT.md) | [Morfolojik öğretmen ile küçük nedensel dil modeli](P122-20260923/) | Rapor | — |
| [P123](P123-20260923/OZET.md) | [Qwen belge sınırı](P123-20260923/) | Geçersiz | — |
| [P124](P124-20260923/OZET.md) | [Belge sonu denetimi](P124-20260923/) | Sınama durdu | — |
| [P125](P125-20260923/OZET.md) | [Ön eğitimli model için işlem bütçesi](P125-20260923/) | P126’ya aktarıldı | — |
| [P126](P126-20260923/OZET.md) | [Qwen ve morfolojik öğretmen](P126-20260923/) | Ölçüm P127’de | — |
| [P127](P127-20260923/REPORT.md) | [Ön eğitimli 0.6B modelde morfolojik öğretmen](P127-20260923/) | Rapor | — |
| [P128](P128-20260924/REPORT.md) | [Adaya bağlı YÖNT çekirdeği](P128-20260924/) | Rapor | — |
| [P129](P129-20260924/SONUC_OZETI.md) | [Qwen BPE, morfoloji ve YÖNT](P129-20260924/) | Sonuç | — |
| [P130](P130-20261015/SONUC_OZETI.md) | [Donmuş P129 plain üzerinde aday morfolojisi + YÖNT](P130-20261015/) | Rapor | — |
| [P131](P131-20261125/SONUC.txt) | [Olay ve açık sahiplik](P131-20261125/) | Rapor | — |
| [P132](P132-20261125/results/SONUC.txt) | [Şık ve sözcük sırası incelemesi](P132-20261125/) | Rapor | — |
| [P133](P133-R1-20261125/results/SONUC.txt) | [Alan gösterimi ve rakip olay kontrolü](P133-R1-20261125/) | Kısmi | — |
| [P134](P134-20261125/results/SONUC.txt) | [Rol kapsamı ve sözcük karşıtları](P134-20261125/) | Rapor | — |
| [P135](P135-20261125/results/SONUC.txt) | [Şıklar, diziliş ve büyük harf](P135-20261125/) | Rapor | — |
| [P136](P136-20261125/results/SONUC.txt) | [24 seçenek sırasıyla karşılaştırma](P136-20261125/) | Rapor | — |
| [P137](P137-20261126/RAPOR-P137-SONUC.md) | [72 şık takası](P137-20261126/) | İnceleme | — |
| [P138](P138-20261126/results/SONUC.txt) | [Nesnenin üç gösterimi](P138-20261126/) | Rapor | — |
| [P139](P139-20261126/results/SONUC.txt) | [Aynı nesne için iki özne sorusu](P139-20261126/) | Rapor | — |
| [P140](P140-20261126/RAPOR-P140.md) | [UfakZeka ile canlı TürkTokenizer karşılaştırması](P140-20261126/) | Rapor | — |
| [P141](P141-20261126/SONUC.md) | [UfakZeka ile belirsizlik ve soyutlama](P141-20261126/) | Rapor | — |
| [P142](P142-20261126/SONUC.md) | [Anahtar, halka ve defter](P142-20261126/) | Rapor | — |
| [P143](P143-20261126/SONUC.md) | [Ek adayları, olay rolleri ve UfakZeka](P143-20261126/) | Rapor | — |
| [P144](P144-20261126/SONUC.md) | [İki satır olay ve sahiplik bilgisiyle UfakZeka](P144-20261126/) | Rapor | — |

[Dönemlere dön](#donemler)

<a id="p145"></a>

## P145–P200 · Küçük modeller, seçiciler ve metin devamı

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P145](p145_ufakzeka/SONUC.md) | [Yerel eğitim hazırlığı ve işlev denemesi](p145_ufakzeka/) | Rapor | — |
| [P146](p146_ufakzeka_pilot/SONUC.md) | [Dört koşul, üç tohum, 128 eğitim adımı](p146_ufakzeka_pilot/) | Rapor | — |
| [P147](p147_selector/raporlar/20261127T002357428130Z/SONUC.txt) | [Düşük maliyetli bağlam denetimi](p147_selector/) | Rapor | — |
| [P148](p148_selector/SONUC.md) | [İlk küçük seçici düzeltmesinin sonucu](p148_selector/) | Rapor | — |
| [P149](p149_counterexamples/raporlar/20261127T021134007732Z/SONUC.md) | [Dört ailede karşı örnek denetimi](p149_counterexamples/) | Rapor | — |
| [P150](p150_heading/raporlar/20261127T023413254707Z/SONUC.md) | [Başlık düzeltmesi ve tam yol denetimi](p150_heading/) | Rapor | — |
| [P151](p151_algorithm_review/ARASTIRMA.md) | [Seçici algoritmalarının incelemesi](p151_algorithm_review/) | Rapor | — |
| [P152](p152_context_selector/SONUC.md) | [Maliyet pilotu tamamlandı](p152_context_selector/) | Rapor | — |
| [P153](p153_hard_selector/SONUC.md) | [Tek pilot tamamlandı](p153_hard_selector/) | Rapor | — |
| [P154](p154_reference_review/SONUC.md) | [Üç TRAIN uyuşmazlığı ve iki şüpheli DEV kazanımı](p154_reference_review/) | Rapor | — |
| [P155](p155_propn_noun_review/SONUC.md) | [Selanikli için aynı kök ve tam zincir karşı örnekleri](p155_propn_noun_review/) | Rapor | — |
| [P156](p156_train_positive_search/SONUC.md) | [Başka TRAIN belgelerinde temiz PROPN desteği araması](p156_train_positive_search/) | Rapor | — |
| [P157](p157_bare_transfer/SONUC.md) | [Yalın kök aktarım pilotu tamamlandı](p157_bare_transfer/) | Rapor | — |
| [P158](p158_transfer_review/SONUC.md) | [P157 sonuç incelemesi](p158_transfer_review/) | Rapor | — |
| [P159](p159_kev_engine/SONUC.md) | [FAILED](p159_kev_engine/) | Rapor | — |
| [P160](p160_tiny_selector/SONUC.md) | [R1 — Kayıtlı modelin değerlendirmesi tamamlandı](p160_tiny_selector/) | Rapor | — |
| [P161](p161_tiny_selector_review/OZET.md) | [P160 seçici incelemesi](p161_tiny_selector_review/) | İnceleme | — |
| [P162](p162_id_selector/SONUC.md) | [Kimlik dizisi seçicisi](p162_id_selector/) | Rapor | — |
| [P163](p163_p162_inceleme/OZET.md) | [P162 süre tahmini](p163_p162_inceleme/) | Süre sınırı | — |
| [P164](p164_p162_inceleme/OZET.md) | [P162 ikinci süre denetimi](p164_p162_inceleme/) | Süre sınırı | — |
| [P165](p165_weight_edit/SONUC.md) | [Ağırlık müdahalesi karşılaştırması](p165_weight_edit/) | Rapor | — |
| [P166](p166_pair_local/SONUC.md) | [Dar ADJ–NOUN pilotu](p166_pair_local/) | Rapor | — |
| [P167](p167_scoped_a2/SONUC.md) | [Kapsamı ayrılmış A2 pilotu](p167_scoped_a2/) | Rapor | — |
| [P168](p168_noun_guard/SONUC.md) | [Açık isim sıralaması engeli](p168_noun_guard/) | Rapor | — |
| [P169](p169_poss_acc_evidence/SONUC.md) | [TRAIN iyelik–belirtme kanıt pilotu](p169_poss_acc_evidence/) | Rapor | — |
| [P170](p170_local_genitive/SONUC.md) | [Yerel tamlayan pilotu](p170_local_genitive/) | Rapor | — |
| [P171](p171_nonfinite_object/SONUC.md) | [Fiilimsi ve nesne bağı](p171_nonfinite_object/) | Rapor | — |
| [P172](p172_talep/SONUC.md) | [Arzın talebi karşılayamaması](p172_talep/) | Rapor | — |
| [P173](p173_vehicle_object/SONUC.md) | [Araç adında belirtme kanıtı](p173_vehicle_object/) | Rapor | — |
| [P174](p174_parallel_infinitives/SONUC.md) | [Paralel nesne–mastar](p174_parallel_infinitives/) | Rapor | — |
| [P175](p175_bound_genitive/SONUC.md) | [Başka bir isme bağlanan tamlayan](p175_bound_genitive/) | Rapor | — |
| [P176](p176_poss_acc_refit/SONUC.md) | [İyelik ve belirtme için yeni A3 ve A2](p176_poss_acc_refit/) | Rapor | — |
| [P177](p177_document_train/SONUC.md) | [İyelik ve belirtme](p177_document_train/) | Rapor | — |
| [P178](p178_epoch_selector/SONUC.md) | [Epoch ve A2 sonucu](p178_epoch_selector/) | Rapor | — |
| [P179](p179_object_phrase/SONUC.md) | [Tarif cümlelerinde nesnenin kapsamı](p179_object_phrase/) | Rapor | — |
| [P180](p180_bulk_admission/results/SONUC.md) | [Tüm kaynak sözcüklerinde P21 ve toplu A2 denemesi](p180_bulk_admission/) | Rapor | — |
| [P181](p181_path_support/SONUC.md) | [P180’in 160 kabulü](p181_path_support/) | Rapor | — |
| [P182](p182_object_scope/SONUC.md) | [İyelik ve belirtme](p182_object_scope/) | Rapor | — |
| [P183](p183_review/SONUC.md) | [İyelik–belirtme kararlarının cümle içinde denetimi](p183_review/) | Rapor | — |
| [P184](p184_compound_gate/SONUC.md) | [Tamlama kanıtıyla A2 kabulü](p184_compound_gate/) | Rapor | — |
| [P185](p185_plural_owner/SONUC.md) | [Açık çoğul tamlayan ve tekil iyelik](p185_plural_owner/) | Rapor | — |
| [P186](p186_plural_selector/SONUC.md) | [Çoğul sahip seçimi ve kabulü](p186_plural_selector/) | Rapor | — |
| [P187](p187_direct_owner/SONUC.md) | [Doğrudan çoğul tamlayan](p187_direct_owner/) | Rapor | — |
| [P188](p188_nonfinite_owner/SONUC.md) | [Fiilimsinin nesnesinde yerel iyelik puanı](p188_nonfinite_owner/) | Rapor | — |
| [P189](p189_context_gate/SONUC.md) | [TRAIN bağlamıyla BPE retleri](p189_context_gate/) | Rapor | — |
| [P190](p190_bare_names/SONUC.md) | [Eksiz özel adların kabulü](p190_bare_names/) | Rapor | — |
| [P191](p191_person_pair/SONUC.md) | [Ad-soyad bağlamında kök seçimi](p191_person_pair/) | Rapor | — |
| [P192](p192_person_context/SONUC.md) | [Kişiye bağlanan unvan ve eylem](p192_person_context/) | Rapor | — |
| [P193](p193_structural/SONUC.md) | [Sözcükten bağımsız morfolojik seçim](p193_structural/) | Rapor | — |
| [P194](p194_root_audit/SONUC.md) | [Rakip kök denetimi](p194_root_audit/) | Rapor | — |
| [P195](p195_chain_selector/SONUC.md) | [Aynı kökte rakip ek zincirleri](p195_chain_selector/) | Rapor | — |
| [P196](p196_participle_root/SONUC.md) | [Sıfat-fiil kökü ve tam yol kabulü](p196_participle_root/) | Rapor | — |
| [P197](p197_rival_roots/SONUC.md) | [Rakip kök ve normal ek ID’leri](p197_rival_roots/) | Rapor | — |
| [P198](p198_input_lm/SONUC.md) | [P185 ve düz BPE ile devam tahmini](p198_input_lm/) | Rapor | — |
| [P199](p199_three_inputs/SONUC.md) | [P185, P197 ve düz BPE](p199_three_inputs/) | Rapor | — |
| [P200](p200_fresh_docs/SONUC.md) | [P185 ve düz BPE, yeni tohumlar ve yeni belgeler](p200_fresh_docs/) | Rapor | — |

[Dönemlere dön](#donemler)

<a id="p201"></a>

## P201–P259 · Token sınırları, web örnekleri ve bağlam

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P201](p201_ufak_hybrid/SONUC.md) | [Ufak Zeka ve P185 girdi katmanı](p201_ufak_hybrid/) | Rapor | — |
| [P202](p202_root_affix/SONUC.md) | [P201 hibritinde kök ve ek katkısı](p202_root_affix/) | Rapor | — |
| [P203](p203_root_ids/SONUC.md) | [İki haberde tek kök ID’sini kapatmanın etkisi](p203_root_ids/) | Rapor | — |
| [P204](p204_root_pairs/SONUC.md) | [Kökleri ikili kapatınca ne değişiyor?](p204_root_pairs/) | Rapor | — |
| [P205](p205_bpe_boundaries/SONUC.md) | [BPE retlerinde kök sınırı ve token maliyeti](p205_bpe_boundaries/) | Rapor | — |
| [P206](p206_person_reading/SONUC.md) | [Kişi adı ve cins isim](p206_person_reading/) | Rapor | — |
| [P207](p207_informal_names/SONUC.md) | [Küçük harfli, kesmesiz yazımda bilinen özel ad yolları](p207_informal_names/) | Rapor | — |
| [P208](p208_context_signals/SONUC.md) | [Aynı yazımda özel ad ve cins isim](p208_context_signals/) | Rapor | — |
| [P209](p209_person_witness/SONUC.md) | [Unvan veya meslek tanığı](p209_person_witness/) | Rapor | — |
| [P210](p210_person_paths/SONUC.md) | [Kişi adı bağlamında tam ek yolu](p210_person_paths/) | Rapor | — |
| [P211](p211_calendar_day/SONUC.md) | [Gün sayısı ile çekimli ay adı](p211_calendar_day/) | Rapor | — |
| [P212](p212_full_name/SONUC.md) | [Başka TRAIN belgesinde tam kurum veya sokak adı](p212_full_name/) | Rapor | — |
| [P213](p213_person_action/SONUC.md) | [Eylemi yapan kişi ve soyad yolu](p213_person_action/) | Rapor | — |
| [P214](p214_given_transfer/SONUC.md) | [Başka soyadından ön ad tanığı](p214_given_transfer/) | Rapor | — |
| [P215](p215_reported_actor/SONUC.md) | [Ali’nin aktarılan sözü ve konuşmanın muhatabı](p215_reported_actor/) | Rapor | — |
| [P216](p216_compound_actor/SONUC.md) | [İkram eden ve tadına bakan](p216_compound_actor/) | Rapor | — |
| [P217](p217_speech_subject/SONUC.md) | [Virgül ve “şöyle” sonrasında konuşan kişi](p217_speech_subject/) | Rapor | — |
| [P218](p218_person_alias/SONUC.md) | [Kişi bağıyla hazır özel ad ID’sini açma](p218_person_alias/) | Rapor | — |
| [P219](p219_title_attachment/SONUC.md) | [Unvanın bağlı olduğu kişi](p219_title_attachment/) | Rapor | — |
| [P220](p220_document_name/SONUC.md) | [Belge içinde tam ad-soyad tekrarı](p220_document_name/) | Rapor | — |
| [P221](p221_surname_reference/SONUC.md) | [Yalın soyadlarında A2 kabulü](p221_surname_reference/) | Rapor | — |
| [P222](p222_external_witness/SONUC.md) | [Dış TRAIN tanığı ve hedefte kişi bağı](p222_external_witness/) | Rapor | — |
| [P223](p223_three_documents/SONUC.md) | [Üç belge tanığıyla soyadı kabulü](p223_three_documents/) | Rapor | — |
| [P224](p224_institution_heads/SONUC.md) | [Çekimli yer ve kurum başları](p224_institution_heads/) | Rapor | — |
| [P225](p225_blind_paths/SONUC.md) | [Kör morfoloji karşılaştırması](p225_blind_paths/) | Rapor | — |
| [P226](p226_campaign_labels/SONUC.md) | [Kampanya etiketleri](p226_campaign_labels/) | Rapor | — |
| [P227](p227_draw_witness/SONUC.md) | [Çekilişte ödül ve kazanan bağı](p227_draw_witness/) | Rapor | — |
| [P228](p228_draw_money/SONUC.md) | [Çekilişten para kazanmak](p228_draw_money/) | Rapor | — |
| [P229](p229_draw_amount/SONUC.md) | [Nebraska’da parasal ödül](p229_draw_amount/) | Rapor | — |
| [P230](p230_lottery_prize/SONUC.md) | [Piyango çekilişinden ödül kazanıldığına](p230_lottery_prize/) | Rapor | — |
| [P231](p231_group_draw/SONUC.md) | [Grup kuraları çekilişinden sonra](p231_group_draw/) | Rapor | — |
| [P232](p232_draw_groups_formed/SONUC.md) | [Çekilişten sonra grupların oluşması](p232_draw_groups_formed/) | Rapor | — |
| [P233](p233_semifinal_draw/SONUC.md) | [Gruplara ayrılan ülkeler ve yarı final kurası](p233_semifinal_draw/) | Rapor | — |
| [P234](p234_lottery_tickets/SONUC.md) | [Bilet ve ikramiyenin aynı çekilişe bağlanması](p234_lottery_tickets/) | Rapor | — |
| [P235](p235_parenthetical_draw/SONUC.md) | [Kura (çekiliş) ile](p235_parenthetical_draw/) | Rapor | — |
| [P236](p236_draw_ticket/SONUC.md) | [Çekiliş biletini](p236_draw_ticket/) | Rapor | — |
| [P237](p237_draw_ticket_sale/SONUC.md) | [Çekiliş biletleri de sattılar](p237_draw_ticket_sale/) | Rapor | — |
| [P238](p238_draw_ticket_witness/SONUC.md) | [Çekiliş bileti için karşılıklı belge tanığı](p238_draw_ticket_witness/) | Rapor | — |
| [P239](p239_aorist_labels/SONUC.md) | [Geniş zaman ikilemelerinde beş TRAIN düzeltmesi](p239_aorist_labels/) | Rapor | — |
| [P240](p240_aorist_witnesses/SONUC.md) | [Yer yemez ve döner dönmez](p240_aorist_witnesses/) | Rapor | — |
| [P241](p241_right_aorist/SONUC.md) | [Kabul edilen sağ fiilin A2’ye katkısı](p241_right_aorist/) | Rapor | — |
| [P242](p242_dative_aorist/SONUC.md) | [Yönelme ve gelir gelmez bağı](p242_dative_aorist/) | Rapor | — |
| [P243](p243_dative_witnesses/SONUC.md) | [Dış TRAIN tanıklarıyla A2](p243_dative_witnesses/) | Rapor | — |
| [P244](p244_comma_boundary/SONUC.md) | [Sözcükler arasındaki boşluksuz virgül](p244_comma_boundary/) | Rapor | — |
| [P245](p245_geri_nominal/SONUC.md) | [Geri sözcüğünün isim bağı](p245_geri_nominal/) | Rapor | — |
| [P246](p246_vocal_witnesses/SONUC.md) | [Geri vokal için belge tanıkları](p246_vocal_witnesses/) | Rapor | — |
| [P247](p247_vocal_yap/SONUC.md) | [Geri vokal yapmak](p247_vocal_yap/) | Rapor | — |
| [P248](p248_vocal_candidate/SONUC.md) | [Geri vokal yapmak ve seçilmeyen isim adayı](p248_vocal_candidate/) | Rapor | — |
| [P249](p249_vocal_noun/SONUC.md) | [“Geri vokal yapmak” ifadesinde vokalin isim olarak seçilmesi](p249_vocal_noun/) | Rapor | — |
| [P250](p250_regression/SONUC.md) | [Birikmiş değişikliklerin regresyon ölçümü](p250_regression/) | Rapor | — |
| [P251](p251_scoped_pairs/SONUC.md) | [P185 tabanı ve bağlama göre model seçimi](p251_scoped_pairs/) | Rapor | — |
| [P252](p252_agreement_gate/SONUC.md) | [Aynı yolu seçen iki model için A2 deneyi](p252_agreement_gate/) | Rapor | — |
| [P253](p253_cok_context/SONUC.md) | [“çok” zarfı için bağlam kanıtı](p253_cok_context/) | Rapor | — |
| [P254](p254_cok_crossfit/SONUC.md) | [“çok” zarfı için belge bazında çapraz doğrulama](p254_cok_crossfit/) | Rapor | — |
| [P255](p255_cok_right_pos/SONUC.md) | [Sağ komşunun seçilen türü ve “çok” zarfı](p255_cok_right_pos/) | Rapor | — |
| [P256](p256_cok_review/SONUC.md) | [“Çok” hangi sözcüğü ya da öbeği etkiliyor?](p256_cok_review/) | Rapor | — |
| [P257](p257_cok_plural/SONUC.md) | [“Çok” sözcüğünden sonraki çoğul adlar](p257_cok_plural/) | Rapor | — |
| [P258](p258_cok_inner_review/SONUC.md) | [“Çok” yeni bağlamlarda nasıl çözümlenmiş?](p258_cok_inner_review/) | Rapor | — |
| [P259](p259_unseen_forms/SONUC.md) | [İç eğitimde görülmeyen sözcük biçimleri](p259_unseen_forms/) | Rapor | — |

[Dönemlere dön](#donemler)

<a id="p260"></a>

## P260–P309 · Aday eksiği, fiilimsiler ve ilk desen arşivi

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P260](p260_missing_paths/SONUC.md) | [P259’da eksik kalan kaynak yolları](p260_missing_paths/) | Rapor | — |
| [P261](p261_root_boundary/SONUC.md) | [Kök sınırı değişince ne kalıyor?](p261_root_boundary/) | Rapor | — |
| [P262](p262_converb_review/SONUC.md) | [İki zarf-fiil sorunu](p262_converb_review/) | Rapor | — |
| [P263](p263_madan_train_review/SONUC.md) | [“-madan” ve “-meden” için TRAIN ne öğretti?](p263_madan_train_review/) | Rapor | — |
| [P264](p264_madan_contrasts/SONUC.md) | [Aynı sözcük ne zaman başka bir görev üstleniyor?](p264_madan_contrasts/) | Rapor | — |
| [P265](p265_madan_blind_review/SONUC.md) | [Kaynak etiketlerini görmeden “-madan” ve “-meden” incelemesi](p265_madan_blind_review/) | Rapor | [Yöntem](p265_madan_blind_review/YONTEM.md) |
| [P266](p266_madan_remaining/SONUC.md) | [Aynı yazılışta eğitim hedefi değişiyor mu?](p266_madan_remaining/) | Rapor | [Yöntem](p266_madan_remaining/YONTEM.md) |
| [P267](p267_madan_label_draft/SONUC.md) | [Dört TRAIN konumu için zarf-fiil önerisi](p267_madan_label_draft/) | Rapor | — |
| [P268](p268_madan_second_review/SONUC.md) | [Farklı belgelerde “-madan / -meden”](p268_madan_second_review/) | Rapor | — |
| [P269](p269_madan_scope/SONUC.md) | [“Çözmeden çıkamaz” ile “fazla para harcamadan” arasındaki fark](p269_madan_scope/) | Rapor | — |
| [P270](p270_madan_base_voice/SONUC.md) | [Zarf-fiile geçerken kök ve çatı korunuyor mu?](p270_madan_base_voice/) | Rapor | — |
| [P271](p271_cignemeden_shared/SONUC.md) | [Aynı cümlede iki “çiğnemeden”](p271_cignemeden_shared/) | Rapor | — |
| [P272](p272_madan_need/SONUC.md) | [Gerek görmemek, yapmamak anlamına gelir mi?](p272_madan_need/) | Rapor | — |
| [P273](p273_madan_obligation/SONUC.md) | [“Gerek kalmadan” ve “zorunda kalmadan”](p273_madan_obligation/) | Rapor | — |
| [P274](p274_madan_intent_awareness/SONUC.md) | [“İstemeden” ile “farkına varmadan” aynı şeyi mi anlatıyor?](p274_madan_intent_awareness/) | Rapor | — |
| [P275](p275_madan_time_loss/SONUC.md) | [“Zaman kaybetmeden” ne kadar hızlı demek?](p275_madan_time_loss/) | Rapor | — |
| [P276](p276_madan_context/SONUC.md) | [Bir ölçütü dikkate almama, zarar görmeme ve süren ruh hâli](p276_madan_context/) | Rapor | — |
| [P277](p277_madan_boundary_review/SONUC.md) | [Görüşmeden, uygulamadan, bulunmadan](p277_madan_boundary_review/) | Rapor | — |
| [P278](p278_madan_guide/SONUC.md) | [“-madan / -meden” için bağlamın sınırları](p278_madan_guide/) | Rapor | — |
| [P279](p279_madan_once/SONUC.md) | [“-madan önce” hangi yolu destekliyor?](p279_madan_once/) | Rapor | — |
| [P280](p280_once_controls/SONUC.md) | [“Önce”nin edat ve zarf kullanımları](p280_once_controls/) | Rapor | [Yöntem](p280_once_controls/YONTEM.md) |
| [P281](p281_once_documents/SONUC.md) | [“Önce”nin hedef etiketi belgeye göre değişiyor mu?](p281_once_documents/) | Rapor | [Yöntem](p281_once_documents/YONTEM.md) |
| [P282](p282_once_inventory/SONUC.md) | [İç TRAIN’de “önce”nin adayları ve hedefleri](p282_once_inventory/) | Rapor | — |
| [P283](p283_morphology_archive/SONUC.md) | [Morfolojik desen arşivi ve önceki deneyler](p283_morphology_archive/) | Rapor | [Desenler](p283_morphology_archive/DESENLER.md) · [P283A](p283a_early_archive/SONUC.md) |
| [P284](p284_cok_archive/SONUC.md) | [“Çok” ve erken dönem kuralları](p284_cok_archive/) | Rapor | [Desenler](p284_cok_archive/DESENLER.md) · [P284A](p284a_foundations/SONUC.md) |
| [P285](p285_geri_vokal_archive/SONUC.md) | [“Geri vokal” hangi kararı değiştirdi?](p285_geri_vokal_archive/) | Rapor | [Desenler](p285_geri_vokal_archive/DESENLER.md) |
| [P286](p286_person_archive/SONUC.md) | [Kişi adlarını başka belgede tanımak](p286_person_archive/) | Rapor | [Desenler](p286_person_archive/DESENLER.md) |
| [P287](p287_cekilis_archive/SONUC.md) | [Çekiliş](p287_cekilis_archive/) | Rapor | [Desenler](p287_cekilis_archive/DESENLER.md) |
| [P288](p288_aorist_archive/SONUC.md) | [Geniş zaman ikilemeleri](p288_aorist_archive/) | Rapor | [Desenler](p288_aorist_archive/DESENLER.md) |
| [P289](p289_comma_archive/SONUC.md) | [Boşluksuz virgül morfolojik çözümlemeyi nerede değiştirdi?](p289_comma_archive/) | Rapor | [Desenler](p289_comma_archive/DESENLER.md) |
| [P290](p290_yukumlu_archive/SONUC.md) | [Yükümlüye ve yükümlülük ailesi](p290_yukumlu_archive/) | Rapor | [Desenler](p290_yukumlu_archive/DESENLER.md) |
| [P291](p291_sorumluluk_archive/SONUC.md) | [Sorumlu ve sorumluluk](p291_sorumluluk_archive/) | Rapor | [Desenler](p291_sorumluluk_archive/DESENLER.md) |
| [P292](p292_sorumlulugu_archive/SONUC.md) | [“Sorumluluğu” ve “sorumluluğunu”](p292_sorumlulugu_archive/) | Rapor | [Desenler](p292_sorumlulugu_archive/DESENLER.md) |
| [P293](p293_zorunluluk_archive/SONUC.md) | [Zorunlu ve zorunluluk](p293_zorunluluk_archive/) | Rapor | [Desenler](p293_zorunluluk_archive/DESENLER.md) |
| [P294](p294_zorunda_archive/SONUC.md) | [Zorunda ve zorundasın](p294_zorunda_archive/) | Rapor | [Desenler](p294_zorunda_archive/DESENLER.md) |
| [P295](p295_zorunda_kalmak_archive/SONUC.md) | [Zorunda kalmak ve kalayım](p295_zorunda_kalmak_archive/) | Rapor | [Desenler](p295_zorunda_kalmak_archive/DESENLER.md) |
| [P296](p296_optative_archive/SONUC.md) | [-ayım / -eyim ile birinci tekil istek kipi](p296_optative_archive/) | Rapor | [Desenler](p296_optative_archive/DESENLER.md) |
| [P297](p297_tadayim_duyayim_archive/SONUC.md) | [“Hepsini tadayım derken” ve “ilgi duyayım diye”](p297_tadayim_duyayim_archive/) | Rapor | [Desenler](p297_tadayim_duyayim_archive/DESENLER.md) |
| [P298](p298_duydun_duysa_archive/SONUC.md) | [Duydun, duysa ve Duysanız](p298_duydun_duysa_archive/) | Rapor | [Desenler](p298_duydun_duysa_archive/DESENLER.md) |
| [P299](p299_olayi_archive/SONUC.md) | [“Olayı” hangi cümlelerde nesne?](p299_olayi_archive/) | Rapor | [Desenler](p299_olayi_archive/DESENLER.md) |
| [P300](p300_olaylari_archive/SONUC.md) | [“Olayları” hangi görevde?](p300_olaylari_archive/) | Rapor | [Desenler](p300_olaylari_archive/DESENLER.md) |
| [P301](p301_olaylarin_archive/SONUC.md) | [“Olayların” hangi sözcüğe bağlanıyor?](p301_olaylarin_archive/) | Rapor | [Desenler](p301_olaylarin_archive/DESENLER.md) |
| [P302](p302_bayanlari_archive/SONUC.md) | [“Bayanları” ve “bayanların” hangi öğeye bağlanıyor?](p302_bayanlari_archive/) | Rapor | [Desenler](p302_bayanlari_archive/DESENLER.md) |
| [P303](p303_bayani_bayanim_archive/SONUC.md) | [“Bayanı” ve “bayanım” aynı tür iyelik mi taşıyor?](p303_bayani_bayanim_archive/) | Rapor | [Desenler](p303_bayani_bayanim_archive/DESENLER.md) |
| [P304](p304_tanima_archive/SONUC.md) | [“tanıma” ve “Tanıma” için bağlam incelemesi](p304_tanima_archive/) | Rapor | [Desenler](p304_tanima_archive/DESENLER.md) |
| [P305](p305_tanimlama_archive/SONUC.md) | [“tanımlama” ve “Tanımlama” için bağlam incelemesi](p305_tanimlama_archive/) | Rapor | [Desenler](p305_tanimlama_archive/DESENLER.md) |
| [P306](p306_tanima_tanimla_archive/SONUC.md) | [“Konuşma Tanıma” ve “Tanımla” adlarının çekimi](p306_tanima_tanimla_archive/) | Rapor | [Desenler](p306_tanima_tanimla_archive/DESENLER.md) |
| [P307](p307_acma_ac_archive/SONUC.md) | [“Tek Oturum Açma’nın”, “Adsız Oturum Açma’yı” ve “Aç’ı”](p307_acma_ac_archive/) | Rapor | [Desenler](p307_acma_ac_archive/DESENLER.md) |
| [P308](p308_acin_archive/SONUC.md) | [“Açın” ve “açın” için üç yönerge](p308_acin_archive/) | Rapor | [Desenler](p308_acin_archive/DESENLER.md) |
| [P309](p309_duzenleyicisi_archive/SONUC.md) | [“Grup İlkesi Nesne Düzenleyicisi” adının on kullanımı](p309_duzenleyicisi_archive/) | Rapor | [Desenler](p309_duzenleyicisi_archive/DESENLER.md) |

[Dönemlere dön](#donemler)

<a id="p310"></a>

## P310–P365 · Ad grupları, zarflar ve eylem bağları

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P310](p310_duzenleyicinde_archive/SONUC.md) | [“Düzenleyici’nde” ve iki “Düzenleyicisi’nde”](p310_duzenleyicinde_archive/) | Rapor | [Desenler](p310_duzenleyicinde_archive/DESENLER.md) |
| [P311](p311_yoneticisi_archive/SONUC.md) | [Yöneticisi’ni, Yöneticisi’nde ve Yöneticisi’nin](p311_yoneticisi_archive/) | Rapor | [Desenler](p311_yoneticisi_archive/DESENLER.md) |
| [P312](p312_ekran_okuyucusu_archive/SONUC.md) | [İki “Ekran Okuyucusu’nun” örneği](p312_ekran_okuyucusu_archive/) | Rapor | [Desenler](p312_ekran_okuyucusu_archive/DESENLER.md) |
| [P313](p313_olay_goruntuleyicisi_archive/SONUC.md) | [Olay Görüntüleyicisi ve Kapanma Olayı Görüntüleyicisi](p313_olay_goruntuleyicisi_archive/) | Rapor | [Desenler](p313_olay_goruntuleyicisi_archive/DESENLER.md) |
| [P314](p314_olay_izleyicisi_archive/SONUC.md) | [Kapanma Olayı İzleyicisi ve Olay İzleyicisi](p314_olay_izleyicisi_archive/) | Rapor | [Desenler](p314_olay_izleyicisi_archive/DESENLER.md) |
| [P315](p315_performans_guvenilirlik_archive/SONUC.md) | [Performans İzleyicisi ve Güvenilirlik İzleyicisi](p315_performans_guvenilirlik_archive/) | Rapor | [Desenler](p315_performans_guvenilirlik_archive/DESENLER.md) |
| [P316](p316_gunluk_archive/SONUC.md) | [Olay günlüğü ile bir olay günlüğe kaydedildiğinde](p316_gunluk_archive/) | Rapor | [Desenler](p316_gunluk_archive/DESENLER.md) |
| [P317](p317_gunlukleri_archive/SONUC.md) | [“Günlükleri” sözcüğündeki son -i](p317_gunlukleri_archive/) | Rapor | [Desenler](p317_gunlukleri_archive/DESENLER.md) |
| [P318](p318_tani_gunlugu_archive/SONUC.md) | [“Tanı günlüğü’nü” ile “Tanı Günlüğü’nü”](p318_tani_gunlugu_archive/) | Rapor | [Desenler](p318_tani_gunlugu_archive/DESENLER.md) |
| [P319](p319_uyarilari_archive/SONUC.md) | [“Uyarıları” sözcüğünde iyelik ve belirtme](p319_uyarilari_archive/) | Rapor | [Desenler](p319_uyarilari_archive/DESENLER.md) |
| [P320](p320_hatalari_archive/SONUC.md) | [“hataları” ve “Hataları”](p320_hatalari_archive/) | Rapor | [Desenler](p320_hatalari_archive/DESENLER.md) |
| [P321](p321_gider_cozumle_archive/SONUC.md) | [“Gider” ve “Çözümle” komutları ile 26 “gider”](p321_gider_cozumle_archive/) | Rapor | [Desenler](p321_gider_cozumle_archive/DESENLER.md) |
| [P322](p322_giderken_archive/SONUC.md) | [“giderken” ve “Giderken” için kök seçimi](p322_giderken_archive/) | Rapor | [Desenler](p322_giderken_archive/DESENLER.md) |
| [P323](p323_gelirken_archive/SONUC.md) | [Beş “gelirken” örneği](p323_gelirken_archive/) | Rapor | [Desenler](p323_gelirken_archive/DESENLER.md) |
| [P324](p324_cikarken_archive/SONUC.md) | [25 “çıkarken” örneği](p324_cikarken_archive/) | Rapor | [Desenler](p324_cikarken_archive/DESENLER.md) |
| [P325](p325_ederken_archive/SONUC.md) | [21 “ederken” örneği](p325_ederken_archive/) | Rapor | [Desenler](p325_ederken_archive/DESENLER.md) |
| [P326](p326_okurken_archive/SONUC.md) | [Dokuz “okurken” ve bir “Okurken”](p326_okurken_archive/) | Rapor | [Desenler](p326_okurken_archive/DESENLER.md) |
| [P327](p327_yerken_archive/SONUC.md) | [Yedi “yerken” örneği](p327_yerken_archive/) | Rapor | [Desenler](p327_yerken_archive/DESENLER.md) |
| [P328](p328_dusunurken_archive/SONUC.md) | [Altı “düşünürken” örneği](p328_dusunurken_archive/) | Rapor | [Desenler](p328_dusunurken_archive/DESENLER.md) |
| [P329](p329_yazarken_archive/SONUC.md) | [Dört “yazarken” örneği](p329_yazarken_archive/) | Rapor | [Desenler](p329_yazarken_archive/DESENLER.md) |
| [P330](p330_cizerken_archive/SONUC.md) | [Dört “çizerken” örneği](p330_cizerken_archive/) | Rapor | [Desenler](p330_cizerken_archive/DESENLER.md) |
| [P331](p331_tutarken_archive/SONUC.md) | [Dört “tutarken” örneği](p331_tutarken_archive/) | Rapor | [Desenler](p331_tutarken_archive/DESENLER.md) |
| [P332](p332_donerken_archive/SONUC.md) | [Dört “dönerken” örneği](p332_donerken_archive/) | Rapor | [Desenler](p332_donerken_archive/DESENLER.md) |
| [P333](p333_batarken_archive/SONUC.md) | [Üç “batarken” örneği](p333_batarken_archive/) | Rapor | [Desenler](p333_batarken_archive/DESENLER.md) |
| [P334](p334_cekerken_archive/SONUC.md) | [Çekerken](p334_cekerken_archive/) | Rapor | [Desenler](p334_cekerken_archive/DESENLER.md) |
| [P335](p335_koyarken_archive/SONUC.md) | [Düşündürücü sonuçlar ortaya koyarken](p335_koyarken_archive/) | Rapor | [Desenler](p335_koyarken_archive/DESENLER.md) |
| [P336](p336_ken_pattern_archive/SONUC.md) | [120 konumda ortak -ken desenleri](p336_ken_pattern_archive/) | Rapor | [Desenler](p336_ken_pattern_archive/DESENLER.md) |
| [P337](p337_gecerken_archive/SONUC.md) | [Geçerken](p337_gecerken_archive/) | Rapor | [Desenler](p337_gecerken_archive/DESENLER.md) |
| [P338](p338_acarken_archive/SONUC.md) | [Üç “açarken” örneği](p338_acarken_archive/) | Rapor | [Desenler](p338_acarken_archive/DESENLER.md) |
| [P339](p339_ucarken_archive/SONUC.md) | [Üç “uçarken” örneği](p339_ucarken_archive/) | Rapor | [Desenler](p339_ucarken_archive/DESENLER.md) |
| [P340](p340_ken_joint_archive/SONUC.md) | [139 konumda ortak -ken desenleri](p340_ken_joint_archive/) | Rapor | [Desenler](p340_ken_joint_archive/DESENLER.md) |
| [P341](p341_dusunmeden_archive/SONUC.md) | [Dokuz “düşünmeden” · 17 Aralık 2026](p341_dusunmeden_archive/) | Rapor | [Desenler](p341_dusunmeden_archive/DESENLER.md) |
| [P342](p342_maksizin_archive/SONUC.md) | [24 “-maksızın / -meksizin” örneği · 17 Aralık 2026](p342_maksizin_archive/) | Rapor | [Desenler](p342_maksizin_archive/DESENLER.md) |
| [P343](p343_kipirda_archive/SONUC.md) | [Kıpırda- ailesinde hareket, çatı ve yeterlik · 17 Aralık 2026](p343_kipirda_archive/) | Rapor | [Desenler](p343_kipirda_archive/DESENLER.md) |
| [P344](p344_kipirtisiz_archive/SONUC.md) | [Kıpırtısız, hareketsiz ve hareketsizce · 17 Aralık 2026](p344_kipirtisiz_archive/) | Rapor | [Desenler](p344_kipirtisiz_archive/DESENLER.md) |
| [P345](p345_sessizce_archive/SONUC.md) | [10 “sessizce” ve 3 “Sessizce” · 17 Aralık 2026](p345_sessizce_archive/) | Rapor | [Desenler](p345_sessizce_archive/DESENLER.md) |
| [P346](p346_sizca_archive/SONUC.md) | [Kalan 15 konumda -ca ve -ce](p346_sizca_archive/) | Rapor | [Desenler](p346_sizca_archive/DESENLER.md) |
| [P347](p347_ca_roles_archive/SONUC.md) | [Adice, alçakça, düşmanca ve babaca](p347_ca_roles_archive/) | Rapor | [Desenler](p347_ca_roles_archive/DESENLER.md) |
| [P348](p348_dusmanca_alcakca_archive/SONUC.md) | [Üç düşmanca ve bir alçakça](p348_dusmanca_alcakca_archive/) | Rapor | [Desenler](p348_dusmanca_alcakca_archive/DESENLER.md) |
| [P349](p349_yonetici_gunluk_archive/SONUC.md) | [Yöneticisi ve günlük için ortak kök gösterimi](p349_yonetici_gunluk_archive/) | Rapor | [Desenler](p349_yonetici_gunluk_archive/DESENLER.md) |
| [P350](p350_number_agreement_archive/SONUC.md) | [Olayları, günlüklerini ve hataları](p350_number_agreement_archive/) | Rapor | [Desenler](p350_number_agreement_archive/DESENLER.md) |
| [P351](p351_ki_gibi_archive/SONUC.md) | [“İzleyicisi’ndeki” ve “gider gibi”](p351_ki_gibi_archive/) | Rapor | [Desenler](p351_ki_gibi_archive/DESENLER.md) |
| [P352](p352_dusunmeden_idioms_archive/SONUC.md) | [“Düşünmeden edemiyor” ve “düşünmeden durabilmek de olanaksızdı”](p352_dusunmeden_idioms_archive/) | Rapor | [Desenler](p352_dusunmeden_idioms_archive/DESENLER.md) |
| [P353](p353_maksizin_roots_archive/SONUC.md) | [Kıpırdanmaksızın, kapatmaksızın ve gözetmeksizin](p353_maksizin_roots_archive/) | Rapor | [Desenler](p353_maksizin_roots_archive/DESENLER.md) |
| [P354](p354_attachment_archive/SONUC.md) | [Hareketsiz, hesapsızca ve sessizce](p354_attachment_archive/) | Rapor | [Desenler](p354_attachment_archive/DESENLER.md) |
| [P355](p355_raw_forms_archive/SONUC.md) | [Üç yazımın morfolojik çözümlemeye etkisi](p355_raw_forms_archive/) | Rapor | [Desenler](p355_raw_forms_archive/DESENLER.md) |
| [P356](p356_madan_once_archive/SONUC.md) | [On iki “-madan / -meden” örneği](p356_madan_once_archive/) | Rapor | [Desenler](p356_madan_once_archive/DESENLER.md) |
| [P357](p357_kayip_archive/SONUC.md) | [Sessizce kayıp gidiyordu](p357_kayip_archive/) | Rapor | [Desenler](p357_kayip_archive/DESENLER.md) |
| [P358](p358_ekonomik_kayip_archive/SONUC.md) | [İki ekonomik kayıp örneği](p358_ekonomik_kayip_archive/) | Rapor | [Desenler](p358_ekonomik_kayip_archive/DESENLER.md) |
| [P359](p359_kayiptir_kayiplarimiz_archive/SONUC.md) | [Kayıptır ve kayıplarımız](p359_kayiptir_kayiplarimiz_archive/) | Rapor | [Desenler](p359_kayiptir_kayiplarimiz_archive/DESENLER.md) |
| [P360](p360_olusacak_artacak_archive/SONUC.md) | [Oluşacak ve artacak](p360_olusacak_artacak_archive/) | Rapor | [Desenler](p360_olusacak_artacak_archive/DESENLER.md) |
| [P361](p361_olusacak_archive/SONUC.md) | [Dört “oluşacak” örneği](p361_olusacak_archive/) | Rapor | [Desenler](p361_olusacak_archive/DESENLER.md) |
| [P362](p362_artacak_archive/SONUC.md) | [“Fiyatlar artacak mı?” ve “GÜCÜMÜZ ARTACAK”](p362_artacak_archive/) | Rapor | [Desenler](p362_artacak_archive/DESENLER.md) |
| [P363](p363_artacagi_archive/SONUC.md) | [“Artacağı” hangi sözcüğe bağlanıyor?](p363_artacagi_archive/) | Rapor | [Desenler](p363_artacagi_archive/DESENLER.md) |
| [P364](p364_beklenti_archive/SONUC.md) | [Üç beklenti, üç ayrı fiil yapısı](p364_beklenti_archive/) | Rapor | [Desenler](p364_beklenti_archive/DESENLER.md) |
| [P365](p365_ortamlar_gorusunde_archive/SONUC.md) | [“Karşılanmadığı ve karşılanamayacağı ortamlar” ile “tamamlanamayacağı görüşünde”](p365_ortamlar_gorusunde_archive/) | Rapor | [Desenler](p365_ortamlar_gorusunde_archive/DESENLER.md) |

[Dönemlere dön](#donemler)

<a id="p366"></a>

## P366–P415 · İyelik, belirtme ve kökten bağımsız desenler

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P366](p366_bir_bolumu_archive/SONUC.md) | [Sekiz “bir bölümü” örneğinde iyelik ve belirtme](p366_bir_bolumu_archive/) | Rapor | [Desenler](p366_bir_bolumu_archive/DESENLER.md) |
| [P367](p367_diger_bir_bolumu_archive/SONUC.md) | [Diğer sekiz “bir bölümü” örneği](p367_diger_bir_bolumu_archive/) | Rapor | [Desenler](p367_diger_bir_bolumu_archive/DESENLER.md) |
| [P368](p368_disk_daraltma_archive/SONUC.md) | [Disk daraltma bağlamında “bölümü” ve “Bölümü”](p368_disk_daraltma_archive/) | Rapor | [Desenler](p368_disk_daraltma_archive/DESENLER.md) |
| [P369](p369_sistem_bolumu_archive/SONUC.md) | [“Sistem bölümü”, “önyükleme bölümü” ve “O bölümü veya sürücüyü”](p369_sistem_bolumu_archive/) | Rapor | [Desenler](p369_sistem_bolumu_archive/DESENLER.md) |
| [P370](p370_evin_o_bolumu_archive/SONUC.md) | [“Evin o bölümü” ve iki “bu bölümü”](p370_evin_o_bolumu_archive/) | Rapor | [Desenler](p370_evin_o_bolumu_archive/DESENLER.md) |
| [P371](p371_alt_kesirli_kapali_bolumu_archive/SONUC.md) | [“Gövdesinin alt bölümü”, “Sayının kesirli bölümü” ve “Mekanın kapalı bölümü”](p371_alt_kesirli_kapali_bolumu_archive/) | Rapor | [Desenler](p371_alt_kesirli_kapali_bolumu_archive/DESENLER.md) |
| [P372](p372_tam_sayi_apart_bolumu_archive/SONUC.md) | [“Tam sayı bölümü yoksa” ve “52 odalık apart bölümü var”](p372_tam_sayi_apart_bolumu_archive/) | Rapor | [Desenler](p372_tam_sayi_apart_bolumu_archive/DESENLER.md) |
| [P373](p373_predetor_bolumu_archive/SONUC.md) | [Akvaryumun iki bölümü ve Predetor bölümü](p373_predetor_bolumu_archive/) | Rapor | [Desenler](p373_predetor_bolumu_archive/DESENLER.md) |
| [P374](p374_fen_psikoloji_bolumu_archive/SONUC.md) | [Bölüm adı, görev ve mezuniyet](p374_fen_psikoloji_bolumu_archive/) | Rapor | [Desenler](p374_fen_psikoloji_bolumu_archive/DESENLER.md) |
| [P375](p375_iceren_istediginiz_bolumu_archive/SONUC.md) | [İçeren bölüm ve seçilen bölüm](p375_iceren_istediginiz_bolumu_archive/) | Rapor | [Desenler](p375_iceren_istediginiz_bolumu_archive/DESENLER.md) |
| [P376](p376_odaklanilan_bulacaginiz_bolumu_archive/SONUC.md) | [İzlenen bölüm ve bilinen bölüm](p376_odaklanilan_bulacaginiz_bolumu_archive/) | Rapor | [Desenler](p376_odaklanilan_bulacaginiz_bolumu_archive/DESENLER.md) |
| [P377](p377_genisletmek_gun_bolumu_archive/SONUC.md) | [Genişletilen bölüm ve gün bölümü](p377_genisletmek_gun_bolumu_archive/) | Rapor | [Desenler](p377_genisletmek_gun_bolumu_archive/DESENLER.md) |
| [P378](p378_gorev_sonuc_bolumu_archive/SONUC.md) | [Görev bölümü ve sonuç bölümü](p378_gorev_sonuc_bolumu_archive/) | Rapor | [Desenler](p378_gorev_sonuc_bolumu_archive/DESENLER.md) |
| [P379](p379_son_dort_bolumu_archive/SONUC.md) | [Son dört “bölümü”](p379_son_dort_bolumu_archive/) | Rapor | [Desenler](p379_son_dort_bolumu_archive/DESENLER.md) |
| [P380](p380_bir_bolumunu_archive/SONUC.md) | [Beş “bir bölümünü”](p380_bir_bolumunu_archive/) | Rapor | [Desenler](p380_bir_bolumunu_archive/DESENLER.md) |
| [P381](p381_onemli_buyuk_bolumunu_archive/SONUC.md) | [“Önemli bölümünü” ve “büyük bölümünü”](p381_onemli_buyuk_bolumunu_archive/) | Rapor | [Desenler](p381_onemli_buyuk_bolumunu_archive/DESENLER.md) |
| [P382](p382_satis_alim_bolumunu_archive/SONUC.md) | [Satışlarının ve alımlarının daha büyük bir bölümünü](p382_satis_alim_bolumunu_archive/) | Rapor | [Desenler](p382_satis_alim_bolumunu_archive/DESENLER.md) |
| [P383](p383_yalnizca_bir_bolumunu_archive/SONUC.md) | [Üç “yalnızca bir bölümünü”](p383_yalnizca_bir_bolumunu_archive/) | Rapor | [Desenler](p383_yalnizca_bir_bolumunu_archive/DESENLER.md) |
| [P384](p384_defter_depo_bolumunu_archive/SONUC.md) | [Kayıt defteri ve döviz depoları](p384_defter_depo_bolumunu_archive/) | Rapor | [Desenler](p384_defter_depo_bolumunu_archive/DESENLER.md) |
| [P385](p385_govde_asagi_ust_bolumunu_archive/SONUC.md) | [Gövdesinin aşağı ve üst bölümünü](p385_govde_asagi_ust_bolumunu_archive/) | Rapor | [Desenler](p385_govde_asagi_ust_bolumunu_archive/DESENLER.md) |
| [P386](p386_sifat_fiil_bolumunu_archive/SONUC.md) | [Sıfat-fiil öbekleri ve “bölümünü”](p386_sifat_fiil_bolumunu_archive/) | Rapor | [Desenler](p386_sifat_fiil_bolumunu_archive/DESENLER.md) |
| [P387](p387_ilgilendiren_bolumunu_archive/SONUC.md) | [Asıl bizi ilgilendiren bölümünü](p387_ilgilendiren_bolumunu_archive/) | Rapor | [Desenler](p387_ilgilendiren_bolumunu_archive/DESENLER.md) |
| [P388](p388_kurs_ikinci_bolumunu_archive/SONUC.md) | [Derin su kursunun ikinci bölümünü](p388_kurs_ikinci_bolumunu_archive/) | Rapor | [Desenler](p388_kurs_ikinci_bolumunu_archive/DESENLER.md) |
| [P389](p389_filtreler_bilimler_bolumunu_archive/SONUC.md) | [Belirli Filtreler ve İktisadi ve İdari Bilimler](p389_filtreler_bilimler_bolumunu_archive/) | Rapor | [Desenler](p389_filtreler_bilimler_bolumunu_archive/DESENLER.md) |
| [P390](p390_tekel_icki_bolumunu_archive/SONUC.md) | [Tekel’in içki bölümünü](p390_tekel_icki_bolumunu_archive/) | Rapor | [Desenler](p390_tekel_icki_bolumunu_archive/DESENLER.md) |
| [P391](p391_bolumu_bolumunu_sentez_archive/SONUC.md) | [“Bölümü” ve “bölümünü” için ortak desenler](p391_bolumu_bolumunu_sentez_archive/) | Rapor | [Desenler](p391_bolumu_bolumunu_sentez_archive/DESENLER.md) |
| [P392](p392_bankacilar_bolumu_kismi_archive/SONUC.md) | [Bankacıların bir bölümü ve bir kısmı ise](p392_bankacilar_bolumu_kismi_archive/) | Rapor | [Desenler](p392_bankacilar_bolumu_kismi_archive/DESENLER.md) |
| [P393](p393_o_kismi_diskin_kismi_archive/SONUC.md) | [“O kısmı” ile “diskin veri içeren kısmı”](p393_o_kismi_diskin_kismi_archive/) | Rapor | [Desenler](p393_o_kismi_diskin_kismi_archive/DESENLER.md) |
| [P394](p394_kesirli_kismi_bolumu_archive/SONUC.md) | [Kesirli kısmı ve kesirli bölümü](p394_kesirli_kismi_bolumu_archive/) | Rapor | [Desenler](p394_kesirli_kismi_bolumu_archive/DESENLER.md) |
| [P395](p395_bir_kismi_bir_bolumu_archive/SONUC.md) | [Beş “bir kısmı” ve sekiz “bir bölümü”](p395_bir_kismi_bir_bolumu_archive/) | Rapor | [Desenler](p395_bir_kismi_bir_bolumu_archive/DESENLER.md) |
| [P396](p396_diger_bir_kismi_bir_bolumu_archive/SONUC.md) | [Kalan altı “bir kısmı” ve sekiz “bir bölümü”](p396_diger_bir_kismi_bir_bolumu_archive/) | Rapor | [Desenler](p396_diger_bir_kismi_bir_bolumu_archive/DESENLER.md) |
| [P397](p397_kismi_sentez_archive/SONUC.md) | [22 “kısmı” konumunun ortak desenleri](p397_kismi_sentez_archive/) | Rapor | [Desenler](p397_kismi_sentez_archive/DESENLER.md) |
| [P398](p398_bolumu_kismi_sentez_archive/SONUC.md) | [İki kökte iyelik ve belirtme](p398_bolumu_kismi_sentez_archive/) | Rapor | [Desenler](p398_bolumu_kismi_sentez_archive/DESENLER.md) |
| [P399](p399_olayi_desen_kontrolu_archive/SONUC.md) | [“Olayı” sözcüğünde iyelik ve belirtme](p399_olayi_desen_kontrolu_archive/) | Rapor | [Desenler](p399_olayi_desen_kontrolu_archive/DESENLER.md) |
| [P400](p400_olaylari_desen_kontrolu_archive/SONUC.md) | [“Olayları” biçiminde çoğul, iyelik ve belirtme](p400_olaylari_desen_kontrolu_archive/) | Rapor | [Desenler](p400_olaylari_desen_kontrolu_archive/DESENLER.md) |
| [P401](p401_olaylarin_desen_kontrolu_archive/SONUC.md) | [“Olayların” hangi sözcüğe bağlanıyor?](p401_olaylarin_desen_kontrolu_archive/) | Rapor | [Desenler](p401_olaylarin_desen_kontrolu_archive/DESENLER.md) |
| [P402](p402_bayanlari_bayanlarin_desen_kontrolu_archive/SONUC.md) | [“Bayanları” ve “bayanların” hangi ögeye bağlanıyor?](p402_bayanlari_bayanlarin_desen_kontrolu_archive/) | Rapor | [Desenler](p402_bayanlari_bayanlarin_desen_kontrolu_archive/DESENLER.md) |
| [P403](p403_bayani_bayanim_desen_kontrolu_archive/SONUC.md) | [“Hiçbir bayanı tanıma” ve “Ben … bir bayanım”](p403_bayani_bayanim_desen_kontrolu_archive/) | Rapor | [Desenler](p403_bayani_bayanim_desen_kontrolu_archive/DESENLER.md) |
| [P404](p404_tanima_desen_kontrolu_archive/SONUC.md) | [“tanıma” ve “Tanıma” hangi görevde?](p404_tanima_desen_kontrolu_archive/) | Rapor | [Desenler](p404_tanima_desen_kontrolu_archive/DESENLER.md) |
| [P405](p405_tanimlama_desen_kontrolu_archive/SONUC.md) | [“Tanımlama” ne zaman eylem adı?](p405_tanimlama_desen_kontrolu_archive/) | Rapor | [Desenler](p405_tanimlama_desen_kontrolu_archive/DESENLER.md) |
| [P406](p406_tanima_tanimla_desen_kontrolu_archive/SONUC.md) | [“Konuşma Tanıma” ve “Tanımla” nasıl ek alıyor?](p406_tanima_tanimla_desen_kontrolu_archive/) | Rapor | [Desenler](p406_tanima_tanimla_desen_kontrolu_archive/DESENLER.md) |
| [P407](p407_acma_ac_desen_kontrolu_archive/SONUC.md) | [“Açma” ve “Aç” hangi adı ve hangi eki taşıyor?](p407_acma_ac_desen_kontrolu_archive/) | Rapor | [Desenler](p407_acma_ac_desen_kontrolu_archive/DESENLER.md) |
| [P408](p408_acin_desen_kontrolu_archive/SONUC.md) | [“Düzenleyicisi’ni Açın” yönergesinde ad nerede bitiyor?](p408_acin_desen_kontrolu_archive/) | Rapor | [Desenler](p408_acin_desen_kontrolu_archive/DESENLER.md) |
| [P409](p409_duzenleyicisi_desen_kontrolu_archive/SONUC.md) | [Grup İlkesi Nesne Düzenleyicisi](p409_duzenleyicisi_desen_kontrolu_archive/) | Rapor | [Desenler](p409_duzenleyicisi_desen_kontrolu_archive/DESENLER.md) |
| [P410](p410_duzenleyicinde_desen_kontrolu_archive/SONUC.md) | [“Düzenleyici’nde” ve iki “Düzenleyicisi’nde”](p410_duzenleyicinde_desen_kontrolu_archive/) | Rapor | [Desenler](p410_duzenleyicinde_desen_kontrolu_archive/DESENLER.md) |
| [P411](p411_yoneticisi_desen_kontrolu_archive/SONUC.md) | [Yöneticisi’ni, Yöneticisi’nde ve Yöneticisi’nin](p411_yoneticisi_desen_kontrolu_archive/) | Rapor | [Desenler](p411_yoneticisi_desen_kontrolu_archive/DESENLER.md) |
| [P412](p412_ekran_okuyucusu_desen_kontrolu_archive/SONUC.md) | [İki “Ekran Okuyucusu’nun” örneği](p412_ekran_okuyucusu_desen_kontrolu_archive/) | Rapor | [Desenler](p412_ekran_okuyucusu_desen_kontrolu_archive/DESENLER.md) |
| [P413](p413_madan_meden_kararlari_archive/SONUC.md) | [Kalan on “-madan / -meden” örneği](p413_madan_meden_kararlari_archive/) | Rapor | [Desenler](p413_madan_meden_kararlari_archive/DESENLER.md) |
| [P414](p414_cati_sayi_kapsam_archive/SONUC.md) | [Kıpırdanmaksızın, hataları ve hareketsiz](p414_cati_sayi_kapsam_archive/) | Rapor | [Desenler](p414_cati_sayi_kapsam_archive/DESENLER.md) |
| [P415](p415_tanimlama_ikinci_inceleme_archive/SONUC.md) | [İki “tanımlama” örneği](p415_tanimlama_ikinci_inceleme_archive/) | Rapor | [Desenler](p415_tanimlama_ikinci_inceleme_archive/DESENLER.md) |

[Dönemlere dön](#donemler)

<a id="p416"></a>

## P416–P475 · Ortak kurallar ve 62 dalın denetimi

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P416](p416_ortak_morfolojik_kurallar_archive/SONUC.md) | [Ortak morfolojik kurallar](p416_ortak_morfolojik_kurallar_archive/) | Rapor | [Kurallar](p416_ortak_morfolojik_kurallar_archive/KURALLAR.md) |
| [P417](p417_baglam_isaretleri_archive/SONUC.md) | [Ham metin ve mevcut adaylardan hangi işaretler çıkarılabilir?](p417_baglam_isaretleri_archive/) | Rapor | [İşaretler](p417_baglam_isaretleri_archive/ISARETLER.md) |
| [P418](p418_tamlayan_tamlanan/SONUC.md) | [Açık tamlayan–tamlanan bağları](p418_tamlayan_tamlanan/) | Rapor | [Yöntem](p418_tamlayan_tamlanan/YONTEM.md) |
| [P419](p419_bas_ve_fiilimsi/SONUC.md) | [Rakip başlar ve alternatif fiilimsi okumaları](p419_bas_ve_fiilimsi/) | Rapor | [İnceleme](p419_bas_ve_fiilimsi/KOSU-INCELEMESI.md) |
| [P420](p420_tamlayan_turu_kisi/SONUC.md) | [Tamlayanın türü ve fiilimsinin kişi uyumu](p420_tamlayan_turu_kisi/) | Rapor | [İnceleme](p420_tamlayan_turu_kisi/KOSU-INCELEMESI.md) |
| [P421](p421_yanlis_askiya_alma/SONUC.md) | [Doğru bağlar askıya alındı mı?](p421_yanlis_askiya_alma/) | Rapor | [İnceleme](p421_yanlis_askiya_alma/KOSU-INCELEMESI.md) |
| [P422](p422_belirtisiz_tamlama/SONUC.md) | [Belirtisiz tamlama için ek bağlam](p422_belirtisiz_tamlama/) | Rapor | [İnceleme](p422_belirtisiz_tamlama/KOSU-INCELEMESI.md) |
| [P423](p423_obek_siniri_kisi/SONUC.md) | [Öbek sınırı ve yüklem kişisi](p423_obek_siniri_kisi/) | Rapor | [İnceleme](p423_obek_siniri_kisi/KOSU-INCELEMESI.md) |
| [P424](p424_train_kapsam/SONUC.md) | [Ana TRAIN kapsamı](p424_train_kapsam/) | Rapor | [İnceleme](p424_train_kapsam/KOSU-INCELEMESI.md) · [Yöntem](p424_train_kapsam/YONTEM.md) |
| [P425](p425_baglac_kapsami/SONUC.md) | [Bağlaç kapsamı](p425_baglac_kapsami/) | Rapor | [İnceleme](p425_baglac_kapsami/KOSU-INCELEMESI.md) · [Yöntem](p425_baglac_kapsami/YONTEM.md) |
| [P426](p426_icin_baglari/SONUC.md) | [“İçin” bağlantıları](p426_icin_baglari/) | Rapor | [İnceleme](p426_icin_baglari/KOSU-INCELEMESI.md) · [Yöntem](p426_icin_baglari/YONTEM.md) |
| [P427](p427_icin_kalan/SONUC.md) | [Kalan 30 “için” bağlantısı](p427_icin_kalan/) | Rapor | [İnceleme](p427_icin_kalan/KOSU-INCELEMESI.md) · [Yöntem](p427_icin_kalan/YONTEM.md) |
| [P428](p428_yuklem_kaniti/SONUC.md) | [Yüklem kanıtının güvenilirliği](p428_yuklem_kaniti/) | Rapor | [İnceleme](p428_yuklem_kaniti/KOSU-INCELEMESI.md) · [Yöntem](p428_yuklem_kaniti/YONTEM.md) |
| [P429](p429_sag_bas/SONUC.md) | [Sağ başın iyelikli ad olarak değerlendirilmesi](p429_sag_bas/) | Rapor | [İnceleme](p429_sag_bas/KOSU-INCELEMESI.md) · [Yöntem](p429_sag_bas/YONTEM.md) |
| [P430](p430_sag_bas_kapsami/SONUC.md) | [Sağ baş denetiminin TRAIN kapsamı](p430_sag_bas_kapsami/) | Rapor | [İnceleme](p430_sag_bas_kapsami/KOSU-INCELEMESI.md) · [Yöntem](p430_sag_bas_kapsami/YONTEM.md) |
| [P431](p431_iyelik_karsi_kanit/SONUC.md) | [İyelik için karşı kanıt](p431_iyelik_karsi_kanit/) | Rapor | [İnceleme](p431_iyelik_karsi_kanit/KOSU-INCELEMESI.md) · [Yöntem](p431_iyelik_karsi_kanit/YONTEM.md) |
| [P432](p432_adil_fiilimsi/SONUC.md) | [Adılın ötesindeki fiilimsi başı](p432_adil_fiilimsi/) | Rapor | [İnceleme](p432_adil_fiilimsi/KOSU-INCELEMESI.md) · [Yöntem](p432_adil_fiilimsi/YONTEM.md) |
| [P433](p433_niteleyici_obek/SONUC.md) | [İyelikli baş ile niteleyiciyi birlikte değerlendirme](p433_niteleyici_obek/) | Rapor | [İnceleme](p433_niteleyici_obek/KOSU-INCELEMESI.md) · [Yöntem](p433_niteleyici_obek/YONTEM.md) |
| [P434](p434_bag_ozeti/SONUC.md) | [Tamlayan ile olası baş arasındaki kanıtlar](p434_bag_ozeti/) | Rapor | [İnceleme](p434_bag_ozeti/KOSU-INCELEMESI.md) · [Yöntem](p434_bag_ozeti/YONTEM.md) |
| [P435](p435_train_aday_denetimi/SONUC.md) | [TRAIN referansı ve P21 adayları](p435_train_aday_denetimi/) | Rapor | [İnceleme](p435_train_aday_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p435_train_aday_denetimi/YONTEM.md) |
| [P436](p436_gorulmeyen_bicimler/SONUC.md) | [İç öğrenmede görülmeyen biçimler](p436_gorulmeyen_bicimler/) | Rapor | [İnceleme](p436_gorulmeyen_bicimler/KOSU-INCELEMESI.md) · [Yöntem](p436_gorulmeyen_bicimler/YONTEM.md) |
| [P437](p437_egitim_oncesi_archive/KARAR.md) | [Eğitim öncesi karar](p437_egitim_oncesi_archive/) | Karar | — |
| [P438](p438_dal_denetimi_archive/SONUC.md) | [Ortak kuralların kanıt durumu](p438_dal_denetimi_archive/) | Rapor | [Yöntem](p438_dal_denetimi_archive/YONTEM.md) |
| [P439](p439_iyelik_kisi/SONUC.md) | [K04.2 ve iyelik kişisi](p439_iyelik_kisi/) | Rapor | [İnceleme](p439_iyelik_kisi/KOSU-INCELEMESI.md) · [Yöntem](p439_iyelik_kisi/YONTEM.md) |
| [P440](p440_ozel_ad_iyelik/SONUC.md) | [Özel adlarda iyelik uyumu](p440_ozel_ad_iyelik/) | Rapor | [İnceleme](p440_ozel_ad_iyelik/KOSU-INCELEMESI.md) · [Yöntem](p440_ozel_ad_iyelik/YONTEM.md) |
| [P441](p441_ad_zamir_ayrimi/SONUC.md) | [Ad ve zamir ayrımı](p441_ad_zamir_ayrimi/) | Rapor | [İnceleme](p441_ad_zamir_ayrimi/KOSU-INCELEMESI.md) · [Yöntem](p441_ad_zamir_ayrimi/YONTEM.md) |
| [P442](p442_iyelik_hal_obek/SONUC.md) | [İyelik, dış hâl ve öbek sınırı](p442_iyelik_hal_obek/) | Rapor | [İnceleme](p442_iyelik_hal_obek/KOSU-INCELEMESI.md) · [Yöntem](p442_iyelik_hal_obek/YONTEM.md) |
| [P443](p443_sen_se_uzak_bas/SONUC.md) | [Sen / se ve uzak başlar](p443_sen_se_uzak_bas/) | Rapor | [İnceleme](p443_sen_se_uzak_bas/KOSU-INCELEMESI.md) · [Yöntem](p443_sen_se_uzak_bas/YONTEM.md) |
| [P444](p444_rakip_tamlayan/SONUC.md) | [Rakip tamlayan ve kişi uyumu](p444_rakip_tamlayan/) | Rapor | [İnceleme](p444_rakip_tamlayan/KOSU-INCELEMESI.md) · [Yöntem](p444_rakip_tamlayan/YONTEM.md) |
| [P445](p445_niteleyici_ad/SONUC.md) | [Niteleyici ile adın ortak bağı](p445_niteleyici_ad/) | Rapor | [İnceleme](p445_niteleyici_ad/KOSU-INCELEMESI.md) · [Yöntem](p445_niteleyici_ad/YONTEM.md) |
| [P446](p446_tarz_niteleme/SONUC.md) | [Eylemin tarzı ve adın niteliği](p446_tarz_niteleme/) | Rapor | [İnceleme](p446_tarz_niteleme/KOSU-INCELEMESI.md) · [Yöntem](p446_tarz_niteleme/YONTEM.md) |
| [P447](p447_eylem_basi/SONUC.md) | [İlk olası baş ve sonraki eylemler](p447_eylem_basi/) | Rapor | [İnceleme](p447_eylem_basi/KOSU-INCELEMESI.md) · [Yöntem](p447_eylem_basi/YONTEM.md) |
| [P448](p448_genis_zaman_ikileme/SONUC.md) | [Geniş zaman ikilemesinin iki üyesi](p448_genis_zaman_ikileme/) | Rapor | [İnceleme](p448_genis_zaman_ikileme/KOSU-INCELEMESI.md) · [Yöntem](p448_genis_zaman_ikileme/YONTEM.md) |
| [P449](p449_ikileme_yargi/SONUC.md) | [İkilemenin sağındaki yargı](p449_ikileme_yargi/) | Rapor | [İnceleme](p449_ikileme_yargi/KOSU-INCELEMESI.md) · [Yöntem](p449_ikileme_yargi/YONTEM.md) |
| [P450](p450_maksizin_eylem/SONUC.md) | [K13.6 · -maksızın ve -meksizin](p450_maksizin_eylem/) | Rapor | [İnceleme](p450_maksizin_eylem/KOSU-INCELEMESI.md) · [Yöntem](p450_maksizin_eylem/YONTEM.md) |
| [P451](p451_eylem_adi_emir/SONUC.md) | [Eylem adı, olumsuz emir ve olumsuz eylem adı](p451_eylem_adi_emir/) | Rapor | [İnceleme](p451_eylem_adi_emir/KOSU-INCELEMESI.md) · [Yöntem](p451_eylem_adi_emir/YONTEM.md) |
| [P452](p452_fiil_tabani/SONUC.md) | [İşlem adında fiil tabanı](p452_fiil_tabani/) | Rapor | [İnceleme](p452_fiil_tabani/KOSU-INCELEMESI.md) · [Yöntem](p452_fiil_tabani/YONTEM.md) |
| [P453](p453_arac_adi/SONUC.md) | [Fiilden türemiş araç adları](p453_arac_adi/) | Rapor | [İnceleme](p453_arac_adi/KOSU-INCELEMESI.md) · [Yöntem](p453_arac_adi/YONTEM.md) |
| [P454](p454_arac_baglami/SONUC.md) | [Araç adlarında sınır ve bağlam](p454_arac_baglami/) | Rapor | [İnceleme](p454_arac_baglami/KOSU-INCELEMESI.md) · [Yöntem](p454_arac_baglami/YONTEM.md) |
| [P455](p455_iyelik_belirtme/SONUC.md) | [İyelik ve belirtme](p455_iyelik_belirtme/) | Rapor | [İnceleme](p455_iyelik_belirtme/KOSU-INCELEMESI.md) · [Yöntem](p455_iyelik_belirtme/YONTEM.md) |
| [P456](p456_nesne_hali/SONUC.md) | [Nesne görevi ve dış hâl](p456_nesne_hali/) | Rapor | [İnceleme](p456_nesne_hali/KOSU-INCELEMESI.md) · [Yöntem](p456_nesne_hali/YONTEM.md) |
| [P457](p457_ad_sahip_sayisi/SONUC.md) | [Adın ve sahibin sayısı](p457_ad_sahip_sayisi/) | Rapor | [İnceleme](p457_ad_sahip_sayisi/KOSU-INCELEMESI.md) · [Yöntem](p457_ad_sahip_sayisi/YONTEM.md) |
| [P458](p458_belirtisiz_tamlama/SONUC.md) | [Belirtisiz ad tamlaması](p458_belirtisiz_tamlama/) | Rapor | [İnceleme](p458_belirtisiz_tamlama/KOSU-INCELEMESI.md) · [Yöntem](p458_belirtisiz_tamlama/YONTEM.md) |
| [P459](p459_sifat_tamlama/SONUC.md) | [Sıfat nitelemesi ve belirtisiz ad tamlaması](p459_sifat_tamlama/) | Rapor | [İnceleme](p459_sifat_tamlama/KOSU-INCELEMESI.md) · [Yöntem](p459_sifat_tamlama/YONTEM.md) |
| [P460](p460_gunluk_anlam/SONUC.md) | [Sıklık, teknik kayıt ve ölçü](p460_gunluk_anlam/) | Rapor | [İnceleme](p460_gunluk_anlam/KOSU-INCELEMESI.md) · [Yöntem](p460_gunluk_anlam/YONTEM.md) |
| [P461](p461_paylasilan_bas/SONUC.md) | [K18.2 paylaşılan baş](p461_paylasilan_bas/) | Rapor | [İnceleme](p461_paylasilan_bas/KOSU-INCELEMESI.md) · [Yöntem](p461_paylasilan_bas/YONTEM.md) |
| [P462](p462_ettirgen_ilgec/SONUC.md) | [Ettirgen eylem ve ortak ilgeç](p462_ettirgen_ilgec/) | Rapor | [İnceleme](p462_ettirgen_ilgec/KOSU-INCELEMESI.md) · [Yöntem](p462_ettirgen_ilgec/YONTEM.md) |
| [P463](p463_yerel_bag/SONUC.md) | [Yerel bağ ve olumsuz çekim](p463_yerel_bag/) | Rapor | [İnceleme](p463_yerel_bag/KOSU-INCELEMESI.md) · [Yöntem](p463_yerel_bag/YONTEM.md) |
| [P464](p464_eylem_adi_yerel_bag/SONUC.md) | [Eylem adı, olumsuz emir ve yerel bağ](p464_eylem_adi_yerel_bag/) | Rapor | [İnceleme](p464_eylem_adi_yerel_bag/KOSU-INCELEMESI.md) · [Yöntem](p464_eylem_adi_yerel_bag/YONTEM.md) |
| [P465](p465_eylem_adi_tamlama/SONUC.md) | [Eylem adı ve belirtisiz ad tamlaması](p465_eylem_adi_tamlama/) | Rapor | [İnceleme](p465_eylem_adi_tamlama/KOSU-INCELEMESI.md) · [Yöntem](p465_eylem_adi_tamlama/YONTEM.md) |
| [P466](p466_arayuz_baglari/SONUC.md) | [Arayüz adları ve yönergeler](p466_arayuz_baglari/) | Rapor | [İnceleme](p466_arayuz_baglari/KOSU-INCELEMESI.md) · [Yöntem](p466_arayuz_baglari/YONTEM.md) |
| [P467](p467_kisi_istek_iyelik/SONUC.md) | [İstek, ad yüklemi ve kişi iyeliği](p467_kisi_istek_iyelik/) | Rapor | [İnceleme](p467_kisi_istek_iyelik/KOSU-INCELEMESI.md) · [Yöntem](p467_kisi_istek_iyelik/YONTEM.md) |
| [P468](p468_zaman_eylem_zinciri/SONUC.md) | [Zaman, eylem zinciri ve ad öbeği](p468_zaman_eylem_zinciri/) | Rapor | [İnceleme](p468_zaman_eylem_zinciri/KOSU-INCELEMESI.md) · [Yöntem](p468_zaman_eylem_zinciri/YONTEM.md) |
| [P469](p469_madan_zaman_kosul/SONUC.md) | [Ayrılma, zaman ve koşul](p469_madan_zaman_kosul/) | Rapor | [İnceleme](p469_madan_zaman_kosul/KOSU-INCELEMESI.md) · [Yöntem](p469_madan_zaman_kosul/YONTEM.md) |
| [P470](p470_kosul_birlesik_yuklem/SONUC.md) | [Koşul ve birleşik yüklem](p470_kosul_birlesik_yuklem/) | Rapor | [İnceleme](p470_kosul_birlesik_yuklem/KOSU-INCELEMESI.md) · [Yöntem](p470_kosul_birlesik_yuklem/YONTEM.md) |
| [P471](p471_derece_kapsam/SONUC.md) | [Derece, karşılaştırma ve kapsam](p471_derece_kapsam/) | Rapor | [İnceleme](p471_derece_kapsam/KOSU-INCELEMESI.md) · [Yöntem](p471_derece_kapsam/YONTEM.md) |
| [P472](p472_yuklem_niteleme/SONUC.md) | [Yüklem ve niteleme](p472_yuklem_niteleme/) | Rapor | [İnceleme](p472_yuklem_niteleme/KOSU-INCELEMESI.md) · [Yöntem](p472_yuklem_niteleme/YONTEM.md) |
| [P473](p473_gecmis_ve_cati/SONUC.md) | [Geçmiş olay ve çatı](p473_gecmis_ve_cati/) | Rapor | [İnceleme](p473_gecmis_ve_cati/KOSU-INCELEMESI.md) · [Yöntem](p473_gecmis_ve_cati/YONTEM.md) |
| [P474](p474_gonderge_ve_parca/SONUC.md) | [Gönderge ve parça](p474_gonderge_ve_parca/) | Rapor | [İnceleme](p474_gonderge_ve_parca/KOSU-INCELEMESI.md) · [Yöntem](p474_gonderge_ve_parca/YONTEM.md) |
| [P475](p475_toplu_dal_denetimi_archive/SONUC.md) | [62 kural dalının toplu incelemesi](p475_toplu_dal_denetimi_archive/) | Rapor | [Yöntem](p475_toplu_dal_denetimi_archive/YONTEM.md) |

[Dönemlere dön](#donemler)

<a id="p476"></a>

## P476–P541 · TRAIN taramaları, sözlük ve hata denetimi

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P476](p476_ken_eylem_bagi/SONUC.md) | [-ken ve eylem bağı](p476_ken_eylem_bagi/) | Rapor | [İnceleme](p476_ken_eylem_bagi/KOSU-INCELEMESI.md) · [Yöntem](p476_ken_eylem_bagi/YONTEM.md) · [Yöntem](p476_ken_eylem_bagi/revisions/solda_aktarim/YONTEM.md) |
| [P477](p477_ken_yargi_siniri/SONUC.md) | [-ken ve yargı sınırı](p477_ken_yargi_siniri/) | Rapor | [İnceleme](p477_ken_yargi_siniri/KOSU-INCELEMESI.md) · [Yöntem](p477_ken_yargi_siniri/YONTEM.md) |
| [P478](p478_madan_uzak_bag/SONUC.md) | [Uzak eylem bağı](p478_madan_uzak_bag/) | Rapor | [İnceleme](p478_madan_uzak_bag/KOSU-INCELEMESI.md) · [Yöntem](p478_madan_uzak_bag/YONTEM.md) |
| [P479](p479_ortak_fiziksel_yol/SONUC.md) | [İki görevde ortak fiziksel yol](p479_ortak_fiziksel_yol/) | Rapor | [İnceleme](p479_ortak_fiziksel_yol/KOSU-INCELEMESI.md) · [Yöntem](p479_ortak_fiziksel_yol/YONTEM.md) |
| [P480](p480_coklu_yol_kaniti/SONUC.md) | [Çoklu yollarda gövde ve bağlam](p480_coklu_yol_kaniti/) | Rapor | [İnceleme](p480_coklu_yol_kaniti/KOSU-INCELEMESI.md) · [Yöntem](p480_coklu_yol_kaniti/YONTEM.md) |
| [P481](p481_cati_ve_ad_rakibi/SONUC.md) | [Çatı ve ad rakipleri](p481_cati_ve_ad_rakibi/) | Rapor | [İnceleme](p481_cati_ve_ad_rakibi/KOSU-INCELEMESI.md) · [Yöntem](p481_cati_ve_ad_rakibi/YONTEM.md) |
| [P482](p482_kok_ve_gorev/SONUC.md) | [Kök türü, çatı, emir ve ek sırası](p482_kok_ve_gorev/) | Rapor | [İnceleme](p482_kok_ve_gorev/KOSU-INCELEMESI.md) · [Yöntem](p482_kok_ve_gorev/YONTEM.md) |
| [P483](p483_kok_taniklari/SONUC.md) | [Kök türü tanıkları](p483_kok_taniklari/) | Rapor | [İnceleme](p483_kok_taniklari/KOSU-INCELEMESI.md) · [Yöntem](p483_kok_taniklari/YONTEM.md) |
| [P484](p484_alti_cift/SONUC.md) | [Altı çift ve kaynak desteği](p484_alti_cift/) | Rapor | [İnceleme](p484_alti_cift/KOSU-INCELEMESI.md) · [Yöntem](p484_alti_cift/YONTEM.md) |
| [P485](p485_baglam_kaniti/SONUC.md) | [Bağlam kanıtı](p485_baglam_kaniti/) | Rapor | [İnceleme](p485_baglam_kaniti/KOSU-INCELEMESI.md) · [Yöntem](p485_baglam_kaniti/YONTEM.md) |
| [P486](p486_yakin_bag/SONUC.md) | [Yakın bağ ve öbek sınırı](p486_yakin_bag/) | Rapor | [İnceleme](p486_yakin_bag/KOSU-INCELEMESI.md) · [Yöntem](p486_yakin_bag/YONTEM.md) |
| [P487](p487_ken_obek_siniri/SONUC.md) | [Öbek sınırı ve -ken gösterimleri](p487_ken_obek_siniri/) | Rapor | [İnceleme](p487_ken_obek_siniri/KOSU-INCELEMESI.md) · [Yöntem](p487_ken_obek_siniri/YONTEM.md) |
| [P488](p488_ken_aktarim/SONUC.md) | [Sağ öbek ve alıntı aktarımı](p488_ken_aktarim/) | Rapor | [İnceleme](p488_ken_aktarim/KOSU-INCELEMESI.md) · [Yöntem](p488_ken_aktarim/YONTEM.md) |
| [P489](p489_dort_baglam/SONUC.md) | [Dört grupta 20 kaynak farkı](p489_dort_baglam/) | Rapor | [İnceleme](p489_dort_baglam/KOSU-INCELEMESI.md) · [Yöntem](p489_dort_baglam/YONTEM.md) |
| [P490](p490_varlik_hareket/SONUC.md) | [Varlık yüklemi ve varmak](p490_varlik_hareket/) | Rapor | [İnceleme](p490_varlik_hareket/KOSU-INCELEMESI.md) · [Yöntem](p490_varlik_hareket/YONTEM.md) |
| [P491](p491_varlik_baglari/SONUC.md) | [Dört grupta varlık ve hareket](p491_varlik_baglari/) | Rapor | [İnceleme](p491_varlik_baglari/KOSU-INCELEMESI.md) · [Yöntem](p491_varlik_baglari/YONTEM.md) |
| [P492](p492_varlik_kapsami/SONUC.md) | [Yönelmenin kapsamı ve uzak bağlar](p492_varlik_kapsami/) | Rapor | [İnceleme](p492_varlik_kapsami/KOSU-INCELEMESI.md) · [Yöntem](p492_varlik_kapsami/YONTEM.md) |
| [P493](p493_ortak_karar/SONUC.md) | [Ortak karar denetimi](p493_ortak_karar/) | Rapor | [İnceleme](p493_ortak_karar/KOSU-INCELEMESI.md) · [Yöntem](p493_ortak_karar/YONTEM.md) |
| [P494](p494_ken_son_etiket/SONUC.md) | [Geniş zamandan sonra -ken](p494_ken_son_etiket/) | Rapor | [İnceleme](p494_ken_son_etiket/KOSU-INCELEMESI.md) · [Yöntem](p494_ken_son_etiket/YONTEM.md) |
| [P495](p495_var_kok_turu/SONUC.md) | [Varlık yükleminde kök türü](p495_var_kok_turu/) | Rapor | [İnceleme](p495_var_kok_turu/KOSU-INCELEMESI.md) · [Yöntem](p495_var_kok_turu/YONTEM.md) |
| [P496](p496_kalan_yollar/SONUC.md) | [Kalan 12 adreste bağlam ve biçim](p496_kalan_yollar/) | Rapor | [İnceleme](p496_kalan_yollar/KOSU-INCELEMESI.md) · [Yöntem](p496_kalan_yollar/YONTEM.md) |
| [P497](p497_ortak_dal_denetimi/SONUC.md) | [26 eski dalın ortak denetimi](p497_ortak_dal_denetimi/) | Rapor | [İnceleme](p497_ortak_dal_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p497_ortak_dal_denetimi/YONTEM.md) |
| [P498](p498_eylem_adi_ve_bas/SONUC.md) | [Eylem adı, eksiz ad ve tamlama başı](p498_eylem_adi_ve_bas/) | Rapor | [İnceleme](p498_eylem_adi_ve_bas/KOSU-INCELEMESI.md) · [Yöntem](p498_eylem_adi_ve_bas/YONTEM.md) |
| [P499](p499_tamlayan_ve_sayi/SONUC.md) | [Tamlayan çoğulken adın ve sahibin sayısı](p499_tamlayan_ve_sayi/) | Rapor | [İnceleme](p499_tamlayan_ve_sayi/KOSU-INCELEMESI.md) · [Yöntem](p499_tamlayan_ve_sayi/YONTEM.md) |
| [P500](p500_cogul_tamlayan_okumalari/SONUC.md) | [Çoğul tamlayan ve alternatif okumalar](p500_cogul_tamlayan_okumalari/) | Rapor | [İnceleme](p500_cogul_tamlayan_okumalari/KOSU-INCELEMESI.md) · [Yöntem](p500_cogul_tamlayan_okumalari/YONTEM.md) |
| [P501](p501_isaret_erisimi/SONUC.md) | [TRAIN ve A3 işaret erişimi](p501_isaret_erisimi/) | Rapor | [İnceleme](p501_isaret_erisimi/KOSU-INCELEMESI.md) · [Yöntem](p501_isaret_erisimi/YONTEM.md) |
| [P502](p502_ortak_isaret_maliyeti/SONUC.md) | [Ortak işaretler ve maliyet](p502_ortak_isaret_maliyeti/) | Rapor | [İnceleme](p502_ortak_isaret_maliyeti/KOSU-INCELEMESI.md) · [Yöntem](p502_ortak_isaret_maliyeti/YONTEM.md) |
| [P503](p503_gorulmeyen_ve_karar/SONUC.md) | [Görülmemiş sözcükler ve eğitim kararı](p503_gorulmeyen_ve_karar/) | Rapor | [İnceleme](p503_gorulmeyen_ve_karar/KOSU-INCELEMESI.md) · [Yöntem](p503_gorulmeyen_ve_karar/YONTEM.md) |
| [P504](p504_tdk_on_sozluk_istem/SONUC.md) | [TDK ön sözlük ve fiil istemleri](p504_tdk_on_sozluk_istem/) | Rapor | [İnceleme](p504_tdk_on_sozluk_istem/KOSU-INCELEMESI.md) · [Yöntem](p504_tdk_on_sozluk_istem/YONTEM.md) |
| [P505](p505_tdk_toplu_denetim/SONUC.md) | [Mevlevihane, Melami ve toplu sözlük denetimi](p505_tdk_toplu_denetim/) | Rapor | [İnceleme](p505_tdk_toplu_denetim/KOSU-INCELEMESI.md) · [Yöntem](p505_tdk_toplu_denetim/YONTEM.md) |
| [P506](p506_kok_turetme_siniri/SONUC.md) | [Kök ile türetme sınırı](p506_kok_turetme_siniri/) | Rapor | [İnceleme](p506_kok_turetme_siniri/KOSU-INCELEMESI.md) · [Yöntem](p506_kok_turetme_siniri/YONTEM.md) |
| [P507](p507_lik_yumusamasi/SONUC.md) | [-lık, -lik, -luk ve -lük yumuşaması](p507_lik_yumusamasi/) | Rapor | [İnceleme](p507_lik_yumusamasi/KOSU-INCELEMESI.md) · [Yöntem](p507_lik_yumusamasi/YONTEM.md) |
| [P508](p508_train_lik_aktarimi/SONUC.md) | [TRAIN üzerinde -lık / -lik / -luk / -lük yumuşaması](p508_train_lik_aktarimi/) | Rapor | [İnceleme](p508_train_lik_aktarimi/KOSU-INCELEMESI.md) · [Yöntem](p508_train_lik_aktarimi/YONTEM.md) |
| [P509](p509_tdk_ad_denetimi/SONUC.md) | [318 ad önerisi ve 807 TRAIN konumu](p509_tdk_ad_denetimi/) | Rapor | [İnceleme](p509_tdk_ad_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p509_tdk_ad_denetimi/YONTEM.md) |
| [P510](p510_kok_siniri_cekim/SONUC.md) | [Kök sınırı ve çekim](p510_kok_siniri_cekim/) | Rapor | [İnceleme](p510_kok_siniri_cekim/KOSU-INCELEMESI.md) · [Yöntem](p510_kok_siniri_cekim/YONTEM.md) |
| [P511](p511_bulunma_iyelik/SONUC.md) | [Bulunma hâlinde iyelik kişisi](p511_bulunma_iyelik/) | Rapor | [İnceleme](p511_bulunma_iyelik/KOSU-INCELEMESI.md) · [Yöntem](p511_bulunma_iyelik/YONTEM.md) |
| [P512](p512_tamlayan_zarf_bagi/SONUC.md) | [Tamlayan, zarf ve fiilimsi](p512_tamlayan_zarf_bagi/) | Rapor | [İnceleme](p512_tamlayan_zarf_bagi/KOSU-INCELEMESI.md) · [Yöntem](p512_tamlayan_zarf_bagi/YONTEM.md) |
| [P513](p513_iyelik_bag_kaniti/SONUC.md) | [İyelik için ek bağlam](p513_iyelik_bag_kaniti/) | Rapor | [İnceleme](p513_iyelik_bag_kaniti/KOSU-INCELEMESI.md) · [Yöntem](p513_iyelik_bag_kaniti/YONTEM.md) |
| [P514](p514_iyelik_train_aktarimi/SONUC.md) | [TRAIN üzerinde tekil iyelik](p514_iyelik_train_aktarimi/) | Rapor | [İnceleme](p514_iyelik_train_aktarimi/KOSU-INCELEMESI.md) · [Yöntem](p514_iyelik_train_aktarimi/YONTEM.md) |
| [P515](p515_iyelik_uzak_bag/SONUC.md) | [İkinci tekil iyelik ve uzak bağ](p515_iyelik_uzak_bag/) | Rapor | [İnceleme](p515_iyelik_uzak_bag/KOSU-INCELEMESI.md) · [Yöntem](p515_iyelik_uzak_bag/YONTEM.md) |
| [P516](p516_iyelik_obek_siniri/SONUC.md) | [İyelik ve öbek sınırı](p516_iyelik_obek_siniri/) | Rapor | [İnceleme](p516_iyelik_obek_siniri/KOSU-INCELEMESI.md) · [Yöntem](p516_iyelik_obek_siniri/YONTEM.md) |
| [P517](p517_tamlayan_tek_yol/SONUC.md) | [Tamlayanın kökü, türü ve ilgi eki](p517_tamlayan_tek_yol/) | Rapor | [İnceleme](p517_tamlayan_tek_yol/KOSU-INCELEMESI.md) · [Yöntem](p517_tamlayan_tek_yol/YONTEM.md) |
| [P518](p518_iyelik_zarf_ayrimi/SONUC.md) | [İyelikli ad ve eksiz zarf](p518_iyelik_zarf_ayrimi/) | Rapor | [İnceleme](p518_iyelik_zarf_ayrimi/KOSU-INCELEMESI.md) · [Yöntem](p518_iyelik_zarf_ayrimi/YONTEM.md) |
| [P519](p519_obek_yuklem_bagi/SONUC.md) | [Öbek sınırı ve yüklem bağlantısı](p519_obek_yuklem_bagi/) | Rapor | [İnceleme](p519_obek_yuklem_bagi/KOSU-INCELEMESI.md) · [Yöntem](p519_obek_yuklem_bagi/YONTEM.md) |
| [P520](p520_yinelemeli_denetim/SONUC.md) | [Yinelemeli morfolojik hata denetimi](p520_yinelemeli_denetim/) | Rapor | [İnceleme](p520_yinelemeli_denetim/KOSU-INCELEMESI.md) · [Yöntem](p520_yinelemeli_denetim/YONTEM.md) |
| [P521](p521_dort_dal_uyumu/SONUC.md) | [Dört dalda kök, tür, ek ve bağlam](p521_dort_dal_uyumu/) | Rapor | [İnceleme](p521_dort_dal_uyumu/KOSU-INCELEMESI.md) · [Yöntem](p521_dort_dal_uyumu/YONTEM.md) |
| [P522](p522_dar_baglam_denetimi/SONUC.md) | [Dar koşulun 1.036 değişikliği](p522_dar_baglam_denetimi/) | Rapor | [İnceleme](p522_dar_baglam_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p522_dar_baglam_denetimi/YONTEM.md) |
| [P523](p523_kayip_ve_koruma/SONUC.md) | [45 uyuşmazlık ve 991 eşleşme](p523_kayip_ve_koruma/) | Rapor | [İnceleme](p523_kayip_ve_koruma/KOSU-INCELEMESI.md) · [Yöntem](p523_kayip_ve_koruma/YONTEM.md) |
| [P524](p524_baglam_ve_kaynak/SONUC.md) | [Yedi uyuşmazlık ve yedi “tarihi” kullanımı](p524_baglam_ve_kaynak/) | Rapor | [İnceleme](p524_baglam_ve_kaynak/KOSU-INCELEMESI.md) · [Yöntem](p524_baglam_ve_kaynak/YONTEM.md) |
| [P525](p525_dort_dal_koruma/SONUC.md) | [Dört dalda uyuşmazlık ve doğru önerilerin korunması](p525_dort_dal_koruma/) | Rapor | [İnceleme](p525_dort_dal_koruma/KOSU-INCELEMESI.md) · [Yöntem](p525_dort_dal_koruma/YONTEM.md) |
| [P526](p526_obek_ve_rakip_yol/SONUC.md) | [Öbek sınırı ve rakip çözümleme yolları](p526_obek_ve_rakip_yol/) | Rapor | [İnceleme](p526_obek_ve_rakip_yol/KOSU-INCELEMESI.md) · [Yöntem](p526_obek_ve_rakip_yol/YONTEM.md) |
| [P527](p527_gelecek_sifat_fiil/SONUC.md) | [Gelecek zaman, sıfat-fiil ve adlaşma](p527_gelecek_sifat_fiil/) | Rapor | [İnceleme](p527_gelecek_sifat_fiil/KOSU-INCELEMESI.md) · [Yöntem](p527_gelecek_sifat_fiil/YONTEM.md) |
| [P528](p528_gelecek_yol_denetimi/SONUC.md) | [Değişen gelecek zamanı ve sıfat-fiil kararları](p528_gelecek_yol_denetimi/) | Rapor | [İnceleme](p528_gelecek_yol_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p528_gelecek_yol_denetimi/YONTEM.md) |
| [P529](p529_gelecek_obek_bagi/SONUC.md) | [Gelecek biçimlerinde öbek ve yargı bağı](p529_gelecek_obek_bagi/) | Rapor | [İnceleme](p529_gelecek_obek_bagi/KOSU-INCELEMESI.md) · [Yöntem](p529_gelecek_obek_bagi/YONTEM.md) |
| [P530](p530_gelecek_bas_siniri/SONUC.md) | [Dört kuralda sağ ad öbeği ve fiilimsi sınırı](p530_gelecek_bas_siniri/) | Rapor | [İnceleme](p530_gelecek_bas_siniri/KOSU-INCELEMESI.md) · [Yöntem](p530_gelecek_bas_siniri/YONTEM.md) |
| [P531](p531_gelecek_kaynak_ayrimi/SONUC.md) | [Gelecek biçimlerinde dört grup ve kaynak incelemesi](p531_gelecek_kaynak_ayrimi/) | Rapor | [İnceleme](p531_gelecek_kaynak_ayrimi/KOSU-INCELEMESI.md) · [Yöntem](p531_gelecek_kaynak_ayrimi/YONTEM.md) |
| [P532](p532_gelecek_karar_denetimi/SONUC.md) | [Başlık tekrarı ve yan cümle bağları](p532_gelecek_karar_denetimi/) | Rapor | [İnceleme](p532_gelecek_karar_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p532_gelecek_karar_denetimi/YONTEM.md) |
| [P533](p533_kok_tur_ve_hal/SONUC.md) | [Kök, sözcük türü ve hâl](p533_kok_tur_ve_hal/) | Rapor | [İnceleme](p533_kok_tur_ve_hal/KOSU-INCELEMESI.md) · [Yöntem](p533_kok_tur_ve_hal/YONTEM.md) |
| [P534](p534_kok_ve_bag_secimi/SONUC.md) | [Kök ve bağ seçimi](p534_kok_ve_bag_secimi/) | Rapor | [İnceleme](p534_kok_ve_bag_secimi/KOSU-INCELEMESI.md) · [Yöntem](p534_kok_ve_bag_secimi/YONTEM.md) |
| [P535](p535_aday_yolu_ve_baglam/SONUC.md) | [Aday yolu ve bağlam](p535_aday_yolu_ve_baglam/) | Rapor | [İnceleme](p535_aday_yolu_ve_baglam/KOSU-INCELEMESI.md) · [Yöntem](p535_aday_yolu_ve_baglam/YONTEM.md) |
| [P536](p536_dort_grup_aday_secimi/SONUC.md) | [Dört grupta aday seçimi](p536_dort_grup_aday_secimi/) | Rapor | [İnceleme](p536_dort_grup_aday_secimi/KOSU-INCELEMESI.md) · [Yöntem](p536_dort_grup_aday_secimi/YONTEM.md) |
| [P537](p537_kok_siniri_ve_ek_fiil/SONUC.md) | [Kök sınırı ve ek fiil](p537_kok_siniri_ve_ek_fiil/) | Rapor | [İnceleme](p537_kok_siniri_ve_ek_fiil/KOSU-INCELEMESI.md) · [Yöntem](p537_kok_siniri_ve_ek_fiil/YONTEM.md) |
| [P538](p538_dort_grup_kaynak_denetimi/SONUC.md) | [Dört grupta aday seçimi ve kaynak denetimi](p538_dort_grup_kaynak_denetimi/) | Rapor | [İnceleme](p538_dort_grup_kaynak_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p538_dort_grup_kaynak_denetimi/YONTEM.md) |
| [P539](p539_karar_ve_erteleme/SONUC.md) | [Dört grupta karar ve erteleme maliyeti](p539_karar_ve_erteleme/) | Rapor | [İnceleme](p539_karar_ve_erteleme/KOSU-INCELEMESI.md) · [Yöntem](p539_karar_ve_erteleme/YONTEM.md) |
| [P540](p540_gelecek_riski_ve_bpe/SONUC.md) | [Gelecek zamanı, sıfat-fiil ve erteleme maliyeti](p540_gelecek_riski_ve_bpe/) | Rapor | [İnceleme](p540_gelecek_riski_ve_bpe/KOSU-INCELEMESI.md) · [Yöntem](p540_gelecek_riski_ve_bpe/YONTEM.md) |
| [P541](p541_gelecek_ve_kapanis/SONUC.md) | [Morfolojik kuralların kapanış denetimi](p541_gelecek_ve_kapanis/) | Rapor | [Kapanış](p541_gelecek_ve_kapanis/KAPANIS.md) · [İnceleme](p541_gelecek_ve_kapanis/KOSU-INCELEMESI.md) · [Yöntem](p541_gelecek_ve_kapanis/YONTEM.md) |

[Dönemlere dön](#donemler)

<a id="p542"></a>

## P542–P573 · A3 eğitimleri, A2 kalibrasyonu ve RC1

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P542](p542_a3_girdi_denetimi/SONUC.md) | [A3 girdi ve eğitim verisi denetimi](p542_a3_girdi_denetimi/) | Rapor | [İnceleme](p542_a3_girdi_denetimi/KOSU-INCELEMESI.md) · [Yöntem](p542_a3_girdi_denetimi/YONTEM.md) |
| [P543](p543_kontrollu_a3/SONUC.md) | [İki A3 kolunun iç değerlendirmesi](p543_kontrollu_a3/) | Rapor | [İnceleme](p543_kontrollu_a3/KOSU-INCELEMESI.md) |
| [P544](p544_a3_katki_ayrimi/SONUC.md) | [Ortak ağırlıklar ve ek sütunlar](p544_a3_katki_ayrimi/) | Rapor | [İnceleme](p544_a3_katki_ayrimi/KOSU-INCELEMESI.md) |
| [P545](p545_p185_kabul_denetimi/SONUC.md) | [P185’in yeni kabulleri](p545_p185_kabul_denetimi/) | Rapor | [İnceleme](p545_p185_kabul_denetimi/KOSU-INCELEMESI.md) |
| [P546](p546_ortak_baglam/SONUC.md) | [Ortak bağlam ve P185 önerileri](p546_ortak_baglam/) | Rapor | [İnceleme](p546_ortak_baglam/KOSU-INCELEMESI.md) |
| [P547](p547_uc_desen_train/SONUC.md) | [Üç sabit desenin TRAIN denetimi](p547_uc_desen_train/) | Rapor | [İnceleme](p547_uc_desen_train/KOSU-INCELEMESI.md) |
| [P548](p548_dik_iki_yon/SONUC.md) | [-DIK için iki yönlü karşılaştırma](p548_dik_iki_yon/) | Rapor | [İnceleme](p548_dik_iki_yon/KOSU-INCELEMESI.md) |
| [P549](p549_kok_ve_yan_cumle/SONUC.md) | [Kök, niteleme, adlaşma ve yan cümle](p549_kok_ve_yan_cumle/) | Rapor | [İnceleme](p549_kok_ve_yan_cumle/KOSU-INCELEMESI.md) |
| [P550](p550_bildirim_ve_ortak_bas/SONUC.md) | [Bildirim, çoğul ad ve ortak baş](p550_bildirim_ve_ortak_bas/) | Rapor | [İnceleme](p550_bildirim_ve_ortak_bas/KOSU-INCELEMESI.md) |
| [P551](p551_sayi_obegi_ve_yuklem/SONUC.md) | [Sayı öbeği ve yüklem](p551_sayi_obegi_ve_yuklem/) | Rapor | [İnceleme](p551_sayi_obegi_ve_yuklem/KOSU-INCELEMESI.md) |
| [P552](p552_takdirde_bag_ve_tur/SONUC.md) | [Koşul, yüklem ve tür](p552_takdirde_bag_ve_tur/) | Rapor | [İnceleme](p552_takdirde_bag_ve_tur/KOSU-INCELEMESI.md) |
| [P553](p553_kosul_kaniti_ve_tur/SONUC.md) | [Üç yüklem ve 13 virgülsüz tür kararı](p553_kosul_kaniti_ve_tur/) | Rapor | [İnceleme](p553_kosul_kaniti_ve_tur/KOSU-INCELEMESI.md) |
| [P554](p554_yerel_kanit_ve_karsitlar/SONUC.md) | [İki tür kararı ve karşıt örnekler](p554_yerel_kanit_ve_karsitlar/) | Rapor | [İnceleme](p554_yerel_kanit_ve_karsitlar/KOSU-INCELEMESI.md) |
| [P555](p555_soru_parcacigi_ve_yuklem/SONUC.md) | [Soru parçacığı ve yüklem](p555_soru_parcacigi_ve_yuklem/) | Rapor | [İnceleme](p555_soru_parcacigi_ve_yuklem/KOSU-INCELEMESI.md) |
| [P556](p556_kosul_kisi_ve_obek/SONUC.md) | [Üç koşul yapısında iyelik, öbek sınırı ve yüklem](p556_kosul_kisi_ve_obek/) | Rapor | [İnceleme](p556_kosul_kisi_ve_obek/KOSU-INCELEMESI.md) |
| [P557](p557_eylem_adi_ve_yuklem/SONUC.md) | [Eylem adı, çoğul, iyelik ve yüklem](p557_eylem_adi_ve_yuklem/) | Rapor | [İnceleme](p557_eylem_adi_ve_yuklem/KOSU-INCELEMESI.md) |
| [P558](p558_genel_egitim_hazirligi/SONUC.md) | [Genel eğitim hazırlığı](p558_genel_egitim_hazirligi/) | Rapor | [İnceleme](p558_genel_egitim_hazirligi/KOSU-INCELEMESI.md) |
| [P559](p559_cogul_ve_yuklem/SONUC.md) | [Adın sayısı, iyelik ve yüklem](p559_cogul_ve_yuklem/) | Rapor | [İnceleme](p559_cogul_ve_yuklem/KOSU-INCELEMESI.md) |
| [P560](p560_iki_a3_ve_a2_plani/README.md) | [İki A3 kolu ve A2 kalibrasyon planı](p560_iki_a3_ve_a2_plani/) | Plan | — |
| [P561](p561_iki_a3_9_3/SONUC.md) | [İki A3 kolu ve 9/3 erken durdurma](p561_iki_a3_9_3/) | Rapor | [İnceleme](p561_iki_a3_9_3/KOSU-INCELEMESI.md) |
| [P562](p562_iki_a2_kalibrasyon/SONUC.md) | [İki A3 için ayrı A2 kalibrasyonu](p562_iki_a2_kalibrasyon/) | Rapor | [İnceleme](p562_iki_a2_kalibrasyon/KOSU-INCELEMESI.md) |
| [P563](p563_uc_sistem_dev_web/SONUC.md) | [P185 ile iki A3 ve A2 çiftinin karşılaştırması](p563_uc_sistem_dev_web/) | Rapor | [İnceleme](p563_uc_sistem_dev_web/KOSU-INCELEMESI.md) |
| [P564](p564_kabul_ve_ret/SONUC.md) | [P185’in kabul kararlarının incelenmesi](p564_kabul_ve_ret/) | Rapor | [İnceleme](p564_kabul_ve_ret/KOSU-INCELEMESI.md) |
| [P565](p565_baglam_kaniti/SONUC.md) | [P185 ve P564 kararlarının karşılaştırması](p565_baglam_kaniti/) | Rapor | [İnceleme](p565_baglam_kaniti/KOSU-INCELEMESI.md) |
| [P566](p566_turemis_tamlayan/SONUC.md) | [Türemiş tamlayan ve eylem adı](p566_turemis_tamlayan/) | Rapor | [İnceleme](p566_turemis_tamlayan/KOSU-INCELEMESI.md) |
| [P567](p567_dort_grup_kabul/SONUC.md) | [Dört grupta 398 yanlış kabul](p567_dort_grup_kabul/) | Rapor | [İnceleme](p567_dort_grup_kabul/KOSU-INCELEMESI.md) |
| [P568](p568_ikileme_ve_ozel_ad/SONUC.md) | [İkilemeler ve özel adlar](p568_ikileme_ve_ozel_ad/) | Rapor | [İnceleme](p568_ikileme_ve_ozel_ad/KOSU-INCELEMESI.md) |
| [P569](p569_kaynak_ve_gorev/SONUC.md) | [Kaynak etiketleri ve öbeklerin dilbilgisel görevi](p569_kaynak_ve_gorev/) | Rapor | [İnceleme](p569_kaynak_ve_gorev/KOSU-INCELEMESI.md) |
| [P570](p570_iyelik_ve_belirtme/SONUC.md) | [İyelik ve belirtme](p570_iyelik_ve_belirtme/) | Rapor | [İnceleme](p570_iyelik_ve_belirtme/KOSU-INCELEMESI.md) |
| [P571](p571_ortak_motor/SONUC.md) | [P185 ve P568 ortak motoru](p571_ortak_motor/) | Rapor | [İnceleme](p571_ortak_motor/KOSU-INCELEMESI.md) |
| [P572](p572_bagimsiz_paket/SONUC.md) | [P571 bağımsız kurulum denetimi](p572_bagimsiz_paket/) | Rapor | — |
| [P573](p573_github_yayini/SONUC.md) | [RC1 yayını ve 388 yanlış kabul](p573_github_yayini/) | RC1 | [Sürüm notları](p573_github_yayini/SURUM-NOTLARI.md) |

[Dönemlere dön](#donemler)

<a id="p574"></a>

## P574–P609 · Bağlam kuralları, Rust RC2 ve BPE karşılaştırması

| Rapor | Çalışma klasörü | Kayıt | Ek inceleme |
|---|---|---|---|
| [P574](p574_yanlis_kabul/SONUC.md) | [Yanlış kabuller için aday karşılaştırması](p574_yanlis_kabul/) | Rapor | — |
| [P575](p575_iyelik_ve_ek_kararlar/SONUC.md) | [İyelik kolundan başlayan 12 karar](p575_iyelik_ve_ek_kararlar/) | Rapor | — |
| [P576](p576_yirmi_alternatif/SONUC.md) | [Kalan 20 alternatif](p576_yirmi_alternatif/) | Rapor | — |
| [P577](p577_ek_karar_ve_ikileme/SONUC.md) | [Ek kararlar ve ayrı ikileme kontrolü](p577_ek_karar_ve_ikileme/) | Rapor | — |
| [P578](p578_tum_adaylar/SONUC.md) | [Tüm adaylar ve dört grup](p578_tum_adaylar/) | Rapor | — |
| [P579](p579_baglam_ve_koruma/SONUC.md) | [Bağlam ve koruma](p579_baglam_ve_koruma/) | Rapor | — |
| [P580](p580_zayif_kanit/SONUC.md) | [Zayıf kanıt ve ek bağlam](p580_zayif_kanit/) | Rapor | — |
| [P581](p581_yuklem_ve_kosul/SONUC.md) | [Koşul ve son yüklem](p581_yuklem_ve_kosul/) | Rapor | — |
| [P582](p582_esit_adaylar/SONUC.md) | [İlk sırayı paylaşan adaylar](p582_esit_adaylar/) | Rapor | — |
| [P583](p583_yer_zamiri_ve_koruma/SONUC.md) | [Yer zamiri ve önceki doğrular](p583_yer_zamiri_ve_koruma/) | Rapor | — |
| [P584](p584_iki_aday/SONUC.md) | [İlk sırayı paylaşan iki aday](p584_iki_aday/) | Rapor | — |
| [P585](p585_esit_liderler/SONUC.md) | [İki ve daha çok adayın ilk sırayı paylaştığı konumlar](p585_esit_liderler/) | Rapor | — |
| [P586](p586_ne_ve_kalip/SONUC.md) | [Ne, her ne kadar ve bağlaçlar](p586_ne_ve_kalip/) | Rapor | — |
| [P587](p587_dort_grup/SONUC.md) | [Dört gruptaki 147 karar](p587_dort_grup/) | Rapor | — |
| [P588](p588_ile_ve_ozel_ad/SONUC.md) | [109 “ile” konumunda ilgeç ve bağlaç](p588_ile_ve_ozel_ad/) | Rapor | — |
| [P589](p589_dort_grup_baglam/SONUC.md) | [Dört grupta 81 aday karşılaştırması](p589_dort_grup_baglam/) | Rapor | — |
| [P590](p590_fiil_ve_token/SONUC.md) | [Fiillerde çözümleme ve token dizisi](p590_fiil_ve_token/) | Rapor | — |
| [P591](p591_sabit_dizi_tur/SONUC.md) | [Aynı token dizisinde morfolojik tür ayrımı](p591_sabit_dizi_tur/) | Rapor | — |
| [P592](p592_dort_grup_kaynak/SONUC.md) | [Dört grupta bağlam ve kaynak denetimi](p592_dort_grup_kaynak/) | Rapor | — |
| [P593](p593_baglam_ve_ucuncu_okuma/SONUC.md) | [Bağlam ve üçüncü okuma denetimi](p593_baglam_ve_ucuncu_okuma/) | Rapor | — |
| [P594](p594_karsit_baglam/SONUC.md) | [Sekiz konumda karşıt bağlam denetimi](p594_karsit_baglam/) | Rapor | — |
| [P595](p595_ad_ve_sahip_cogulu/SONUC.md) | [Adın ve sahibin sayısı](p595_ad_ve_sahip_cogulu/) | Rapor | — |
| [P596](p596_iyelik_ve_yuklem/SONUC.md) | [İyelik ipucu ve sağdaki yüklem](p596_iyelik_ve_yuklem/) | Rapor | — |
| [P597](p597_coklu_fiziksel_yol/SONUC.md) | [Birden fazla token yolu olan dokuz DEV konumu](p597_coklu_fiziksel_yol/) | Rapor | — |
| [P598](p598_kaynak_ve_baglam/SONUC.md) | [Kaynak etiketi ve bağlam kanıtı](p598_kaynak_ve_baglam/) | Rapor | — |
| [P599](p599_hakkinda_iyelik_ilgec/SONUC.md) | [Hakkında, iyelik kişisi ve ilgeç işlevi](p599_hakkinda_iyelik_ilgec/) | Rapor | — |
| [P600](p600_genel_kapanis/SONUC.md) | [Genel kapanış denetimi](p600_genel_kapanis/) | Rapor | — |
| [P601](p601_canli_genis/SONUC.md) | [Ham metinden P597 geniş karşılaştırması](p601_canli_genis/) | Rapor | — |
| [P602](p602_bagimsiz_rc2/SONUC.md) | [TürkTokenizer P601 · v0.2.0-rc.2](p602_bagimsiz_rc2/) | Rapor | — |
| [P603](p603_rust_mimari/SONUC.md) | [Rust çekirdeği ile P601’in mimari karşılaştırması](p603_rust_mimari/) | Rapor | — |
| [P604](p604_rust_uc_kol/SONUC.md) | [Üç Rust kolunun P563 karşılaştırması](p604_rust_uc_kol/) | Rapor | — |
| [P605](p605_rust_ortak_kabul/SONUC.md) | [P571 ortak kabul motorunun Rust karşılaştırması](p605_rust_ortak_kabul/) | Rapor | — |
| [P606](p606_rust_baglam/SONUC.md) | [Rust ve P601 karşılaştırması](p606_rust_baglam/) | Rapor | — |
| [P607](p607_bagimsiz_rust_rc2/SONUC.md) | [TürkTokenizer v0.2.0-rc.2 · Windows x64 Rust](p607_bagimsiz_rust_rc2/) | Rapor | — |
| [P608](p608_github_rust_rc2/SONUC.md) | [RC2 ön sürümünün GitHub yayını](p608_github_rust_rc2/) | RC2 | [Sürüm notları](p608_github_rust_rc2/SURUM-NOTLARI.md) |
| [P609](p609_rust_bpe/SONUC.md) | [Rust RC2 ile iki BPE karşılaştırması](p609_rust_bpe/) | Sonuç | [İnceleme ve yöntem](p609_rust_bpe/README.md) · [Ölçümler](p609_rust_bpe/olcumler.json) |

[Dönemlere dön](#donemler)
