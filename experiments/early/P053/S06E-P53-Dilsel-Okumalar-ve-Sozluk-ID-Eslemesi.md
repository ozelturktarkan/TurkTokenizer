# P53 — 778 sözcüklük ilk okuma ve sözlük ID önerileri

Kaynak hazırlığına dönmeden gerçek metinlerin morfoloji çalışması ilerletildi. Sabit sırada her alanın ilk metni işlendi; P52'nin 33 sözcüklük pilotuyla birlikte **8 belge, 778 sözcük** için AI taslağı var. Bu belgeler iş sırasıyla seçildi; model sonucuna göre seçilmedi ve ayrı bir başarım örneklemi oluşturulmadı.

Çalışma ekranı: agent-readings.html (yerel kayıt). Yapılandırılmış kayıt: agent-readings.json (yerel kayıt). Bu ekran AI taslağıdır; Tarkan ve Batuhan'ın kişisel dosyaları değiştirilmedi.

| Alan | İşlenen belge | Sözcük | Okuma önerisi | Morfoloji dışı önerisi | Belirsiz |
|---|---:|---:|---:|---:|---:|
| Kod/URL | 1 | 146 | 145 | 0 | 1 |
| Teknik | 1 | 61 | 55 | 5 | 1 |
| Sıradan Türkçe | 1 | 103 | 103 | 0 | 0 |
| Özel ad/marka | 1 | 113 | 111 | 2 | 0 |
| Sohbet | 2 | 118 | 87 | 30 | 1 |
| Bileşik sözcükler | 1 | 82 | 82 | 0 | 0 |
| Yabancı sözcükler | 1 | 155 | 155 | 0 | 0 |
| **Toplam** | **8** | **778** | **738** | **37** | **3** |

Bütün karakterler sözcük, korunan aralık veya noktalama/boşluk olarak kapsandı. Dört korunan aralık kod/komut bloğu, teknik tanımlayıcı veya dil etiketi içeriyor. 34 birleşik/çok sözcüklü ad/eylem grubu önerisi var; bunların sözlükselleşmesi ve alt türleri henüz kesinleşmiş değil. Grup üyeleri ana sözcük sayısına tekrar eklenmiyor.

Tablodaki “okuma önerisi”, doğru kabul veya insan onayı anlamına gelmiyor. Kök/gövde derinliği ve bağlama bağlı alternatifler denetlenmeye devam edecek. Türkçeye yerleşmiş veya Türkçe ek taşıyan yabancı kökenli sözcükler otomatik olarak morfoloji dışı sayılmadı. Tam İngilizce pasajdaki sözcükler ile bazı İngilizce terimler ayrı işaretlendi; bu etiketler de incelemeye açık.

## Somut düzeltmeler

Kaynağın `anlatılacakdır`, `sözkonusudur` ve `LibreOffice’si` biçimleri normalize edilmedi. Bu üç biçim gerekçesiyle belirsiz bırakıldı. `Ağı‘na` içindeki U+2018 ve `çağı’nda` içindeki kapanış işareti özgün karakterleriyle tutuldu. Kaynak metindeki komutlar çalıştırılmadı.

P52 pilotundaki **Teşekkürler**, **olasılıkla**, **yerine** için son biçimbilimsel tür NOUN olarak ayrıldı; ünlem, zarf veya ilgeç görevi kullanım notunda tutuldu. “video algılama eklentisi” üretken bir ad öbeği de olabileceğinden kesinleşmemiş birleşik grup önerisi kaldırıldı. Önceki dosya korunuyor; değişiklikler pilot-corrections.json (yerel kayıt) içinde.

## İlk ID eşlemesi

Sabit sözlüğün bütün **345.127 ID'si** yalnız JSON dosyalarından okundu. A1 aday motoru, seçici veya tokenizer çağrılmadı. P21'deki son 32 ek ID'sinin kayıtları da kilitli üretim tarifine göre denetlendi; sözlük ve kilit değiştirilmedi.

Pilotun 33 sözcüğünden **30'u için fiziksel ID yolu önerisi** oluşturuldu. Hepsi özgün sözcüğü bayt düzeyinde eksiksiz geri veriyor. `scratch` için önerilen kök/tür/yüzey bileşimine ait ID bulunmadı. `mı` sözcüğünün soru parçacığı ve sıfır olay eşlemesi ile `onun` sözcüğündeki zamir n'sinin fiziksel sahipliği açık bırakıldı.

| Sözcük | Dilsel yüzey parçaları | Sözlükte önerilen fiziksel parçalar | Sıralı ID'ler |
|---|---|---|---|
| sürümünde | sürüm / ü / n / de | sürüm / ü / nde | 55632, 224060, 223512 |
| göremedim | gör / e / me / di / m | gör / e / me / di / m | 218403, 224018, 223891, 224152, 223806 |
| kaydet | kaydet | kaydet / ∅ / ∅ | 17294, 224146, 223829 |
| algılama | algı / la / ma | algı / la / ma | 213567, 223566, 223150 |

`kaydet` için boş yüzeyli emir ve ikinci tekil kişi ID'leri korunuyor. `göremedim` içindeki `m` için geçmiş zaman kişi kaydı seçildi; aynı yazılıştaki olumsuz geniş zaman kişi kaydı kullanılmadı. Yalnız sözcüğü geri oluşturmak, ek işlevinin doğru seçildiğini kanıtlamaz.

Ayrı kayıt pilot-id-proposals.json (yerel kayıt), kanonik işlev anahtarı, fiziksel parçalar, ID'ler ve ek kayıtlarının yan koşullarını birlikte taşıyor. Bunlar **eşleme önerileri**: bütün morfotaktik koşulların sağlandığı, A1'in yolu ürettiği veya insan referansının tamamlandığı iddia edilmiyor. Etiket dosyalarındaki `gold_paths` hâlâ boş.

Bütün okumaların ilk fiziksel kök parçası da ayrı denetlendi: 738 önerinin 659'unda birebir kök ID kaydı var, 79'unda yok. Bu 79 kayıt; yanlış kök/gövde sınırı, tür seçimi, yazım varyantı, birleşik yapı veya sözlük eksiği açısından incelenecek. Bu sayılar tam sözcük kapsamı değildir; ID ararken okumalar otomatik değiştirilmedi.

## Doğrulama ve devam

Yedi test geçti: gerçek metinlerde eksiksiz karakter kapsamı, ham metin ve incelemeci bağı, yazım/işaretlerin korunması, işlev-fiziksel parça ayrımı, sıfır ek ID'leri, aynı yüzeyli farklı işlevler ve açık kalan eşlemeler. JavaScript doğrulayıcı da yeni HTML içine gömülü paketi kabul etti. Önceki makbuzlar ve P21 kilidi denetlendi. Gerçek tarayıcıda görsel doğrulama bu fazda yapılmadı.

84 metnin ham içeriği sabit; **76 belgenin ilk dilsel okuması hâlâ yapılacak**. İnsan tarafından doğrulanmış referans sayısı 0. Model çıkarımı/eğitimi ve yeni doğruluk ölçümü yok; kapalı TEST açılmadı. Sonraki çalışma, kalan gerçek okumalarla birlikte belirsiz kök ve ID eşlemelerini çözmek. Yeni kaynak veya lisans bekleme aşaması yok.
