# P69 — V: üzerinde P68 uzun akış doğrulaması

P68 küçük bütçe uzun akış kontrolünü geçti. Son RSS **470.09 → 228.73 MiB**; bu eş koşul gözleminde **%51.34 azalma**.

## Konum ve sabit çalışma yolu

Deney kökü: `V:\TurkTokenizer\Deneyler\P69-20260915`. Betikler, günlükler, sonuçlar, rapor, makbuzlar ve geçici dizin V: altında. Kaynak proje `C:/TurkTokenizer` konumundan salt okunur kullanıldı. Python bytecode önbelleği kapalı; TEMP/TMP/TMPDIR bu deneyin `tmp` dizinine yönlendirildi. Python audit hook deney dışına yazmayı ve ağ erişimini reddetti. Uygulamanın kendi genel günlükleri bu deneyin denetim kapsamı değildir.

P68'in kabul edilmiş `identity=2048, descriptors=2048, hash_feature=0` bütçesi aynen kullanıldı. Kod, model, puan, aday, eşik, sözlük, ID, BPE veya ham metin sınırı değişmedi. P21 seçimi ve P67 ZIP'i korundu. Yeni wheel/ZIP üretilmedi.

## Protokol

- Daha önce kullanılan **84 P55 metni + 2.000 yorum = 2.084 geliştirme/regresyon metni**.
- Önce taze P66, sonra taze P68 süreci; her biri aynı sırada **3 tur / 6.252 çağrı**.
- Toplam **12.504 çağrıda** tam sonuç özeti, ID listesi ve UTF-8 geri dönüşü mühürlü referansla doğrulandı.
- Her 200 metinde ve tur sonunda, çıktı denetiminden sonra kontrol noktası diske boşaltıldı. Kol başına 34 kontrol noktası.
- Her iki motorun aynı Python 3.11.9, NumPy 1.26.4, hash tohumu 69 ve tek sayısal iş parçacığı düzeni kullanıldı. Gerçek import/çalışma yolları kol özetlerinde kayıtlıdır.
- P68'in 2.084 metin / 67.594 çağrılık tam aday ve bütün A3 puan izi denetimi önceki P68 kaydında tamamlandı. Kaynak aynı kaldığından bu kez bellek akışına aday izleme yükü eklenmedi. P69 için yeni tam aday izi iddiası yok.

Kapalı TEST açılmadı. Bu veri bağımsız değerlendirme değildir; yeni dilsel doğruluk iddiası yapılmaz.

## Üç turun süreç belleği

| Motor | Tur | Son RSS MiB | Son özel bellek MiB | Analiz süresi s | Doğrulama dahil tur s |
|---|---:|---:|---:|---:|---:|
| P66 | 1 | 467.43 | 435.72 | 717.95 | 728.46 |
| P66 | 2 | 468.70 | 441.34 | 1051.48 | 1071.12 |
| P66 | 3 | 470.09 | 442.52 | 1127.34 | 1148.00 |
| P68 | 1 | 228.66 | 196.73 | 729.91 | 741.15 |
| P68 | 2 | 233.53 | 201.19 | 723.10 | 734.32 |
| P68 | 3 | 228.73 | 201.63 | 721.89 | 733.18 |

Süreler bu iki akışın betimsel kaydıdır. Her kol yalnız bir taze uzun süreçte çalıştığı ve sıra dengelenmediği için yeni, tekrarlı bir hız yüzdesi sonucu çıkarılmaz. P68'deki üçer süreçlik 142 metin karşılaştırmasının hız sonucu kendi kaydında kalır.

Son P68 turundaki özel bellek artışı **0.441 MiB**. Önceden kaydedilmiş 8 MiB sonlu akış gözlem sınırı sonucu: **True**. En az %10 son RSS azalma gözlem hedefi sonucu: **True**. Bütçe veya eşik sonuç görüldükten sonra değiştirilmedi; uzun koşu tekrar edilmedi.

Bu bellek motoru, aynı girdileri, referans özetlerini ve denetim yardımcısını kapsar; IPC üst süreci ve tüketici modelin embedding tablosu dahil değildir. P67'nin farklı izleme yüklü sayılarıyla doğrudan kıyaslanmaz. Üç geçiş genel RAM tavanı veya her iş yükünde sızıntısızlık kanıtı değildir.

## Önbellek ve kapanış

| Motor | Özellik önbelleği | Son kayıt | Sınır | İsabet | Yeniden hesaplama |
|---|---|---:|---:|---:|---:|
| P66 | `identity` | 55,233 | 150,000 | 2,982,954 | 55,233 |
| P66 | `descriptors` | 54,922 | 150,000 | 527,009 | 54,922 |
| P66 | `hash_feature` | 400,000 | 400,000 | 33,391,983 | 7,222,671 |
| P68 | `identity` | 2,048 | 2,048 | 2,694,640 | 343,547 |
| P68 | `descriptors` | 2,048 | 2,048 | 241,577 | 340,354 |
| P68 | `hash_feature` | 0 | 0 | 0 | 40,614,654 |

Sağlayıcının kayıt/bayt bütçeleri ve kompakt arama sınırı bütün kontrol noktalarında korundu. Her iki sağlayıcı eski kayıtları atarak çalıştı. P68'in hash önbelleği sıfır kayıtla aynı CRC32 değerlerini yeniden hesapladı.

Her motor için mmap ve dosya tutamakları kapatılmadan önce saklandı; kapanış, tekrar kapanış ve kapalı çağrı reddi doğrulandı. P68'in örneğe ait üç özellik önbelleği kapatmada boşaldı. P66'nın modül düzeyindeki önbellekleri temizlenmiş gibi raporlanmaz.

## Ön kontrol ve koruma

İlk iki metinlik pilot, yeni betiğin dosya tutamacını `.file` yerine `.stream` alanından alması gerektiğini gösterdi. İlk betik ve pilot kaydı saklandı; düzeltilmiş iki pilot geçti. Bu düzeltme protokol dondurulmadan ve uzun akış başlamadan önce yapıldı; motor değiştirilmedi.

P68 ve daha eski kaynak/paket makbuzlarından **323 dosya** ölçüm öncesinde ve sonrasında doğrulandı. P69 betikleri ve girdileri `protocol.json` içinde sabitlendi. Kol günlükleri, tam çağrı kayıtları ve ham süre/bellek değerleri korunur.

## Devam

P68 küçük bütçeyi ayrı, V: altında hazırlanacak paket adayına almak sonraki ürün adımıdır. P67 paketini yerinde yeniden üretme.

Yeni deneylerin varsayılan yeri kullanıcı kararıyla `V:/TurkTokenizer/Deneyler`. Eski C: dosyalarını veya makbuzları silme/taşıma.

Makbuz: `release-receipt.json`.
