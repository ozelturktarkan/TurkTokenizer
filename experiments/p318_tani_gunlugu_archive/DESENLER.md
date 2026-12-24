# P318 · Tanı günlüğü adının yazımı ve çekimi

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

D340’taki üç konum ana incelemedir. Aynı adres başka kartlarda da görünebilir. Köşeli ayraçlar incelenen sözcüğü gösteriyor. Adresten sonraki sözcük indisi sıfırdan başlıyor. Öneriler uygulanmamış ajan taslağıdır.

## D340 · Tanı günlüğü’nü ve Tanı Günlüğü’nü

[İnceleme](SONUC.md) · 3 konum

**İkinci sözcüğün ilk harfi değişince hangi görevler korunuyor?**

Üç kayıtta da tıklanacak öğenin adı Tanı günlüğü. İkinci sözcük üçüncü tekil iyelik ve belirtme eki taşıyor. -ü adı tamamlıyor, kesmeden sonraki -nü nesneyi gösteriyor.

Kaynağın iki günlük adı ve bir özel ad okumasını koruduk. Üç öneri ilk sözcük olan Tanı için. Özgün yazımı ve kesmeyi değiştirmedik.

Adın iki sözcüğünü ayrı değerlendir. Son sözcüğün hâlini, ilk sözcüğün kökünü ve adayın bulunmasını birlikte raporla.

| Adres | Sözcük | P8 satırı | Kaynak | İlk çözümleme | Son yol | Tekil anahtar | P21 kaydı |
|---|---|---|---|---|---|---|---|
| 2.1.3645/10 | günlüğü'nü | 167188 | günlük+Noun+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.4361/7 | günlüğü'nü | 178330 | günlük+Noun+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.4362/7 | Günlüğü'nü | 178342 | Günlük+Noun+Prop+A3sg+P3sg+Acc | 8 | 2 | 1 | Üstveri ve boşluk kaydı yok |

| Öbek | Parçalar | Bağlanan komut | Anahtarın kaynağı | Son sözcük |
|---|---|---|---|---|
| Tanı günlüğü | günlüğ + ü + ’ + nü | tıklatın · 2.1.3645/11 | Boşluk kaydı | Etiket korundu |
| Tanı günlüğü | günlüğ + ü + ’ + nü | tıklatın · 2.1.4361/8 | Boşluk kaydı | Etiket korundu |
| Tanı Günlüğü | Günlüğ + ü + ’ + nü | tıklatın · 2.1.4362/8 | Tam ve iç sözcük sayımları | Etiket korundu |

Yol bulunmayan iki satırda parçalar kaynak etiketinin yorumudur. İnceleme (yerel kayıt) içinde rows üç son sözcüğü, first_words üç Tanı önerisini içerir. İlk kayıtlar (yerel kayıt) özgün kesme karakterlerini korur.

## D341 · Aynı komutta tek harf farkı

[İnceleme](SONUC.md) · 18 konum

**2.1.4361 ile 2.1.4362 arasında g/G dışında bir fark var mı?**

Ardışık TRAIN satırlarında yalnızca sıfır tabanlı 58. konum değişiyor. Küçük g ile ilk çözümleme ve son yol yok. Büyük G ile sekiz ilk çözümleme, iki fiziksel yol, bir anahtar var.

Bu iki cümle aynı yönergenin iki yazımı. Kayıtlar hangi yazımın arayüzde kullanıldığını göstermiyor. Büyük harf yalnız aday üretilmesine kanıt sağlar.

Cümleleri ham biçimleriyle karşılaştır. Aramada eşleştirilmiş metni çözümleme verisinin üzerine yazma.

**2.1.4361/7**

> İşlemler'in ardından Bağlanma ve Raporlama bölümünde Tanı [günlüğü'nü] tıklatın .

İşlemler’in ardından sırayı, Bağlanma ve Raporlama bölümünde yeri gösteriyor. Son komutun nesnesi Tanı günlüğü. Sonraki cümlede aynı sınır ve aynı çekim var.

**2.1.4362/7**

> İşlemler'in ardından Bağlanma ve Raporlama bölümünde Tanı [Günlüğü'nü] tıklatın .

Önceki yönergeyle tek karakter farkı var. Büyük G ile özel ad okuması mevcut. Belirtme, yine tamlamanın iyelik ekinden sonra geliyor. Kaynaktaki özel ad etiketini korudum.

| Adres | P15 TRAIN satırı | Karakter aralığı | Kök türü | P21 anahtarı |
|---|---|---|---|---|
| 2.1.4361/7 | 11557 | 58–59 | NOUN | günlük/NOUN + POSS_3_SING + CASE_ACC → NOUN |
| 2.1.4362/7 | 11558 | 58–59 | PROPN | günlük/PROPN + POSS_3_SING + CASE_ACC → PROPN |

Aralığın sonu hariç. İki cümlenin aynı uzunlukta olduğu ve tek değişimin g → G olduğu karakter karakter kontrol edildi.

## D342 · İşlemler’i ve Tanı günlüğü’nü tıklatın

[İnceleme](SONUC.md) · 12 konum

**İlk yönergede hangi tıklatın hedefe bağlı?**

2.1.3645’te İşlemler’i ilk komutun nesnesi. Sonra sözcüğünü izleyen bölüm adı yer gösteriyor. İkinci tıklatın komutunun nesnesi Tanı günlüğü’nü.

Günlüğe Kaydetme ve Raporlama içindeki Günlüğe aynı cümlede başka bir kullanım. Son iki kayıtta bölümün adı Bağlanma ve Raporlama.

Aynı yüklem iki kez geçtiğinde önce işlem sırasını belirle. Her nesneyi kendi eylemine bağla.

**2.1.3645/10**

> İşlemler'i tıklatın ve sonra Günlüğe Kaydetme ve Raporlama bölümünde Tanı [günlüğü'nü] tıklatın .

İlk tıklatın İşlemler’e bağlı. Günlüğe Kaydetme ve Raporlama bölümünde konumu belirtiyor. İkinci tıklatın eyleminin nesnesi Tanı günlüğü. Önceki Günlüğe farklı öbeğe ait.

| Adres | Bağlam | P15 kaynak etiketi | P21 kaydı |
|---|---|---|---|
| 2.1.3645/0 | [İşlemler'i] tıklatın ve sonra Günlüğe Kay | İşlem+Noun+A3pl+Pnon+Prop+Acc | Aday üstverisi |
| 2.1.3645/1 | İşlemler'i [tıklatın] ve sonra Günlüğe Kaydetme ve  | tıklat+Verb+Pos+Imp+A2pl | Aday üstverisi |
| 2.1.3645/4 | İşlemler'i tıklatın ve sonra [Günlüğe] Kaydetme ve Raporlama bölümün | gün+Noun+A3sg+Pnon+Nom^DB+Noun+Ness+A3sg+Pnon+Dat | Aday üstverisi |
| 2.1.3645/9 | ydetme ve Raporlama bölümünde [Tanı] günlüğü'nü tıklatın . | tan+Noun+A3sg+P3sg+Nom | Aday üstverisi |
| 2.1.3645/10 | e ve Raporlama bölümünde Tanı [günlüğü'nü] tıklatın . | günlük+Noun+A3sg+P3sg+Acc | NO_NATIVE_PATH |
| 2.1.3645/11 | ama bölümünde Tanı günlüğü'nü [tıklatın] . | tıklat+Verb+Pos+Imp+A2pl | Aday üstverisi |

## D343 · Tanı sözcüğünün kökü

[İnceleme](SONUC.md) · 9 konum

**Tanı içindeki ı kökün parçası mı?**

Kaynak üç başlıkta tan + ı iyelik yolunu veriyor. Günlüğün türünü belirten yalın tanı adı bağlama uyuyor. 2.1.5853’te tanı koyabilirsiniz ve CALIB’de spesifik tanı konulabilir aynı anlama destek veriyor.

CALIB 3.116.14/5 için kayıtlı model kararı kaynakla aynı. Her ikisi tan + ı. İki karşılaştırmayı üç öneriye eklemedik ve ölçümü değiştirmedik.

Tanı adını, tan adının çekimini ve tanı- fiilini ayrı adaylar olarak ele al. Büyük harf tek başına özel ad kararı vermeye yetmez.

| Adres | P8 satırı | Kaynak | Öneri veya karşılaştırma | Kapsam |
|---|---|---|---|---|
| 2.1.3645/9 | 167187 | tan+Noun+A3sg+P3sg+Nom | tanı+Noun+A3sg+Pnon+Nom | Başlık önerisi |
| 2.1.4361/6 | 178329 | tan+Noun+A3sg+P3sg+Nom | tanı+Noun+A3sg+Pnon+Nom | Başlık önerisi |
| 2.1.4362/6 | 178341 | tan+Noun+A3sg+P3sg+Nom | tanı+Noun+A3sg+Pnon+Nom | Başlık önerisi |
| 2.1.5853/8 | 200987 | tan+Noun+A3sg+P3sg+Nom | tanı+Noun+A3sg+Pnon+Nom | Ayrı TRAIN karşılaştırması |

| Tanı için aday | Yüzeyler | Parça kimlikleri |
|---|---|---|
| tanı/NOUN → NOUN | Tanı | [59054] |
| tanı/PROPN → PROPN | Tanı | [322478] |
| tan/NOUN + CASE_ACC → NOUN | Tan + ı | [59003, 223448] |
| tan/NOUN + POSS_3_SING → NOUN | Tan + ı | [59003, 224054] |
| tanı/VERB + TAM_IMP + AGR_2_SING → VERB | Tanı + ∅ + ∅ | [59089, 224146, 223829] |

Tıklatın cümlenin emri. İlk sözcükte tanı- fiilinin ikinci tekil emir okumasını destekleyen başka bir komut yok. “Tanı” günlüğün türünü belirtiyor. Bütün etiket bir arayüz adı olarak kullanılsa da ilk sözcüğe ayrıca özel ad türü vermek için bağımsız kanıt bulamadım.

**TRAIN · 2.1.5853/8**

> Her iletinin olaylarıyla bağıntı kurarak sorunlara daha etkili [tanı] koyabilirsiniz .

**CALIB · 3.116.14/5**

> Enzim neticelerine bakarak nadiren spesifik [tanı] konulabilir .

CALIB’de kaynak anahtarı ve kayıtlı P21 seçimi aynı. İkisi de tan/NOUN + POSS_3_SING → NOUN. “Spesifik tanı” için ad okuması daha uygun. Bu gözlem ayrı kayıtta (yerel kayıt) korundu. Kaynak etiketine göre ölçülmüş başarı yeniden hesaplanmadı.

## D344 · Adı kuran iki farklı görev

[İnceleme](SONUC.md) · 6 konum

**İki sözcüğün sonunda da ünlü var. Hangisi iyelik?**

Tanı için 59003 + 224054 yerine tek parça 59054 öneriliyor. İkinci sözcükte günlüğ + ü üzerine -nü geliyor. İyelik ikinci sözcükte kalıyor.

İlk sözcüğün ad kökü P21’de üç konumda da var. Bu seçim ikinci sözcüğün küçük harfli biçimindeki boşluğu kapatmıyor.

Kök sınırını birinci sözcükte, tamlanan ile hâl sınırını ikinci sözcükte işaretle. Düzeltme sayısını her adres için ayrı tut.

| Tanı konumu | Kaynak yolu | Öneri | İkinci sözcük | İkinci sözcükte yol |
|---|---|---|---|---|
| 2.1.3645/9 | Tan + ı · [59003, 224054] | Tanı · [59054] | 2.1.3645/10 | Yol yok |
| 2.1.4361/6 | Tan + ı · [59003, 224054] | Tanı · [59054] | 2.1.4361/7 | Yol yok |
| 2.1.4362/6 | Tan + ı · [59003, 224054] | Tanı · [59054] | 2.1.4362/7 | 2 yol, 1 anahtar |

## D345 · Günlüğünü ve günlüğü’nü

[İnceleme](SONUC.md) · 15 konum

**Küçük harfli çekim, kesmesiz biçimde kurulabiliyor mu?**

12 kesmesiz günlüğünü konumunda günlük/NOUN + POSS_3_SING + CASE_ACC adayı var. İki kesmeli küçük harfli konum aynı anahtarı bekliyor ve son yol bulamıyor.

12 örneğin 11’i P316’da incelendi. Aynı anahtarın sunulması kaynakta mutlaka o kökün seçildiği anlamına gelmiyor. Adresler farklı cümlelerden geliyor.

Kayıtlı kesmesiz yolları çekim karşılaştırması için kullan. Ham metinden kesme silme veya yeni aday üretme.

| Konum | Bağlam | Kaynak anahtarı | Küçük harfli hedef aday mı? |
|---|---|---|---|
| 2.1.904/14 | in Olay Görüntüleyicisi'ndeki güvenlik [günlüğünü] görüntüleyin . | günlük/ADJ + ZERO_NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.2850/7 | da , filtre uygulamak istediğiniz olay [günlüğünü] seçin . | günlük/NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.2924/9 |  istediğiniz Analitik ve Hata Ayıklama [günlüğünü] bulun ve seçin . | günlük/ADJ + ZERO_NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.2928/15 | meti hataları ve uyarıları için sistem [günlüğünü] denetlemek üzere Olay Görüntüleyicisi' | günlük/ADJ + ZERO_NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.5523/4 | Olay Görüntüleyicisi'ni , sistem [günlüğünü] açıp , sık gerçekleşen sistemi yeniden | günlük/ADJ + ZERO_NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.6048/6 | l ağacında , yönetmek istediğiniz olay [günlüğünü] bulun ve seçin . | günlük/NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.6062/2 | Bir olay [günlüğünü] görüntülerken , görüntülenen olaylar i | günlük/ADJ + ZERO_NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.6080/6 | ağacında , temizlemek istediğiniz olay [günlüğünü] bulun . | günlük/NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.6081/1 | Olay [günlüğünü] temizleyebileceğiniz gibi , günlüğün b | günlük/ADJ + ZERO_NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.6085/6 |  ağacında ; sıralamak istediğiniz olay [günlüğünü] , özel görünümü veya kaydedilmiş günlü | günlük/NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.6636/1 | Güvenlik [günlüğünü] Olay Görüntüleyicisi ile görüntüleyebi | gün/NOUN + N_NESS_PLACE + POSS_3_SING + CASE_ACC → NOUN | Evet |
| 2.1.6664/5 | Bu olayları görüntülemek için Güvenlik [günlüğünü] açın . | günlük/ADJ + ZERO_NOUN + POSS_3_SING + CASE_ACC → NOUN | Evet |

“günlüğünü” için ortak karşılaştırma yolu günlüğ + ü + nü. Kimlikler [219528, 224060, 223478]. 2.1.2924/9 Analitik ve Hata Ayıklama günlüğü. Bu kayıt P316’nın 48 tamlama ve komşuluk örneği dışında.

## D346 · İki yol nasıl tek anahtar oluyor?

[İnceleme](SONUC.md) · 20 konum

**Günlüğü’nü için üstveri satırı neden tek başına yeterli değil?**

Büyük harfli biçimde günlük sıfatı ile günlük adı iki ayrı başlık okumasına kaynak oluyor. İki yol da günlük/PROPN, üçüncü tekil iyelik ve belirtme anahtarına ulaşıyor. Fiziksel kök kimlikleri 278491 ve 293607.

P21 tam ve iç sayımlarında tek anahtar var. Karşıt adaylı eğitim üstverisinde bu konum yok. İki fiziksel yolu iki farklı seçici kararı saymadık.

Her yazılış için ilk çözümleme, fiziksel yol, tekil anahtar ve hedefin varlığını ayrı kontrol et.

| Sözlük satırı | Kaynak türü | Başlık türü | Kök ID | İyelik ID | Belirtme ID | Kanonik anahtar |
|---|---|---|---|---|---|---|
| 27923 | ADJ | INFLECTED_TITLE | 278491 | 224060 | 223478 | günlük/PROPN + POSS_3_SING + CASE_ACC → PROPN |
| 9163 | NOUN | INFLECTED_TITLE | 293607 | 224060 | 223478 | günlük/PROPN + POSS_3_SING + CASE_ACC → PROPN |

İki yolun da bölümlemesi Günlüğ + ü + kesme + nü. Kesme LAYOUT olarak saklanıyor. Kaynak sayımında bir kullanım var. İki kimlikten birini seçilmiş fiziksel yol olarak işaretlemedim.

## D347 · Küçük harfle başlayan kesmeli nesneler

[İnceleme](SONUC.md) · 15 konum

**Aynı örüntü başka tıklatın komutlarında da var mı?**

Aynı belgede Birden çok metin satırı’nı iki kez, Tanı günlüğü’nü iki kez ve Araç çubuğu’nu bir kez geçiyor. Beşinde de son yol yok.

Arama yalnız kesmeden sonra nı, ni, nu veya nü gelen ve hemen ardından tıklatın bulunan sözcükleri kapsıyor. Bunlar kayıtlı boşluklar.

Küçük harfle başlayan son sözcüğü tek başına incelemenin yanında bütün arayüz adını da sakla. Kendiliğinden büyük harfe çevirmeye çalışma.

| Adres | Bağlam | P15 kaynak etiketi | P21 kaydı |
|---|---|---|---|
| 2.1.1088/13 | de değilse , Birden çok metin [satırı'nı] tıklatın . | satır+Noun+A3sg+P3sg+Acc | NO_NATIVE_PATH |
| 2.1.3341/13 |  ve ardından Birden çok metin [satırı'nı] tıklatın . | satır+Noun+A3sg+P3sg+Acc | NO_NATIVE_PATH |
| 2.1.3645/10 | e ve Raporlama bölümünde Tanı [günlüğü'nü] tıklatın . | günlük+Noun+A3sg+P3sg+Acc | NO_NATIVE_PATH |
| 2.1.4361/7 | a ve Raporlama bölümünde Tanı [günlüğü'nü] tıklatın . | günlük+Noun+A3sg+P3sg+Acc | NO_NATIVE_PATH |
| 2.1.5026/7 | ından kısayol menüsünden Araç [çubuğu'nu] tıklatın . | çubuk+Noun+A3sg+P3sg+Acc | NO_NATIVE_PATH |

## D348 · Tıklatın öncesinde 20 kesmeli biçim

[İnceleme](SONUC.md) · 60 konum

**Büyük harf her kesmeli biçimde bir yol sağlıyor mu?**

15 büyük harfli konumun altısında tek anahtar, altısında birden fazla anahtar var. Üçünde yol yok. Beş küçük harfli konumun tamamında yol yok.

Tek belgede Önceki’ni, Hiçbiri’ni ve Yöneticisi’ni büyük harfle başlayıp yol bulunmayan üç örnek. Küçük ve büyük yazımlar eşleşmiş örnekler olarak yalnız 2.1.4361 ve 2.1.4362’de karşılaştırıldı.

Genel sayımı eşleşen cümle çiftinden ayır. Farklı sözcüklerde başka etkenler de bulunabilir.

| Başlangıç | Sıfır yol | Tek anahtar | Çoklu anahtar | Konum |
|---|---|---|---|---|
| Küçük | 5 | 0 | 0 | 5 |
| Büyük | 3 | 6 | 6 | 15 |

| Adres | Sözcük | P8 satırı | Kaynak | İlk çözümleme | Son yol | Tekil anahtar | P21 kaydı |
|---|---|---|---|---|---|---|---|
| 2.1.95/17 | Bölmesi'ni | 113132 | Bölme+Noun+Prop+A3sg+P3sg+Acc | 1 | 1 | 1 | Üstveri ve boşluk kaydı yok |
| 2.1.678/6 | Genişliği'ni | 122553 | Genişlik+Noun+Prop+A3sg+P3sg+Acc | 6 | 1 | 1 | Üstveri ve boşluk kaydı yok |
| 2.1.1088/13 | satırı'nı | 128577 | satır+Noun+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.1094/8 | Ayarları'nı | 128669 | Ayar+Noun+Prop+A3pl+P3sg+Acc | 6 | 3 | 3 | Aday üstverisi |
| 2.1.1095/5 | Ayarları'nı | 128679 | Ayar+Noun+Prop+A3pl+P3sg+Acc | 6 | 3 | 3 | Aday üstverisi |
| 2.1.2346/13 | Önceki'ni | 147209 | Önceki+Noun+Prop+A3sg+P2sg+Acc | 3 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.2708/7 | Ayarları'nı | 152730 | Ayar+Noun+Prop+A3pl+P3sg+Acc | 6 | 3 | 3 | Aday üstverisi |
| 2.1.2782/7 | Hiçbiri'ni | 153895 | Hiçbir+Noun+Prop+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.3186/9 | Bölmesi'ni | 159982 | Bölme+Noun+Prop+A3sg+P3sg+Acc | 1 | 1 | 1 | Üstveri ve boşluk kaydı yok |
| 2.1.3341/13 | satırı'nı | 162284 | satır+Noun+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.3379/5 | Ayarları'nı | 162941 | Ayar+Noun+Prop+A3pl+P3sg+Acc | 6 | 3 | 3 | Aday üstverisi |
| 2.1.3387/14 | Sihirbazı'nı | 163103 | Sihirbaz+Noun+Prop+A3sg+P3sg+Acc | 2 | 1 | 1 | Üstveri ve boşluk kaydı yok |
| 2.1.3508/7 | Seçenekleri'ni | 164963 | Seçenek+Noun+Prop+A3sg+P3pl+Acc | 6 | 3 | 3 | Aday üstverisi |
| 2.1.3645/10 | günlüğü'nü | 167188 | günlük+Noun+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.4153/10 | Listesi'ni | 175190 | Liste+Noun+Prop+A3sg+P3sg+Acc | 1 | 1 | 1 | Üstveri ve boşluk kaydı yok |
| 2.1.4361/7 | günlüğü'nü | 178330 | günlük+Noun+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.4362/7 | Günlüğü'nü | 178342 | Günlük+Noun+Prop+A3sg+P3sg+Acc | 8 | 2 | 1 | Üstveri ve boşluk kaydı yok |
| 2.1.5018/8 | Alanları'nı | 188208 | Alan+Noun+Prop+A3sg+P3pl+Acc | 6 | 3 | 3 | Aday üstverisi |
| 2.1.5026/7 | çubuğu'nu | 188340 | çubuk+Noun+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |
| 2.1.6172/4 | Yöneticisi'ni | 205721 | Yönetici+Noun+Prop+A3sg+P3sg+Acc | 0 | 0 | 0 | NO_NATIVE_PATH |

## D349 · Uyarıları sözcüğüyle beş bağlam

[İnceleme](SONUC.md) · 25 konum

**P317’de görülen iki uyarıları kaydı başka hangi bağlamlarla karşılaştırılabilir?**

TRAIN’de beş uyarıları var. İkisi teknik belgede. Diğer üçünde dikkate almadan, vardır ve dinlemez çevreleri bulunuyor. 3.346.16/18 P23’te 230 numaralı incelemeye girmiş.

P23’te kaynak belirtme etiketi doğru bulunmuş ve iyelik önerisi reddedilmiş. Bu konum önceden incelenmiş kontrol olarak ayrıldı. P318’de uyarıları için öneri sayılmadı.

Dört ek bağlamı daha önceki kontrolle karşılaştır. Özellikle açık tamlayan, ilgeç ve geçişli yüklem arasındaki farkı gözet.

| Adres | Bağlam | P15 etiketi | İnceleme kapsamı |
|---|---|---|---|
| 2.1.2928/12 | arını gösteren Küme hizmeti hataları ve [uyarıları] için sistem günlüğünü denetlemek üzere  | uyarı+Noun+A3pl+P3sg+Nom | Ek inceleme |
| 2.1.5941/16 |  performans sayaçlarını , günlükleri ve [uyarıları] hem yerel , hem de uzaktaki istemcilerd | uyarı+Noun+A3pl+P3sg+Nom | Ek inceleme |
| 3.41.13/8 | ıtlar Kurulu'nun cevabını beklemeden ve [uyarıları] dikkate almadan onarımı tamamladı . | uyarı+Noun+A3pl+P3sg+Nom | Ek inceleme |
| 3.131.139/4 | Önemli hatalarımda Hande'nin önceden [uyarıları] vardır aslında . | uyarı+Noun+A3pl+P3sg+Nom | Ek inceleme |
| 3.346.16/18 | en gelen , kendi bürokratlarından gelen [uyarıları] bile dinlemez olmuşlardı . | uyarı+Noun+A3pl+Pnon+Acc | P23 kontrolü |

[Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json) · [Sonuç](SONUC.md)
