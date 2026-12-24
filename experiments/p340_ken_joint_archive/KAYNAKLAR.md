# P340 · Kaynaklar ve sayım yöntemi

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [17 biçim](KARSILASTIRMA.md) · [Dizin](DIZIN.md) · [Makbuz](receipt.json)

Bu arşiv var olan TRAIN kararlarını yeniden düzenliyor. Yeni insan incelemesi, aday üretimi, model eğitimi veya puanlama yapılmadı. Kapalı TEST açılmadı. Etiketler, P21 ve önceki aşama dosyaları korundu.

## Birleştirme sırası

1. [P339 makbuzu](../p339_ucarken_archive/receipt.json) üzerinden P322’ye kadar önceki makbuz özetleri ve P21 sözleşmesi (yerel kayıt) karşılaştırıldı. Kullanılan girdi ve çıktı dosyalarının SHA-256 özetleri P340 makbuzunda.
2. P322 taramasında (yerel kayıt) 723 tekil adres var. noun_zero 120, other 19, aor_while 584. Son grubun alt alanı geniş zamanlı seçenekleri içeriyor. Tam aday listesini bu alandan çıkarmadım. 139 hedefte kaynak etiketi ve geniş zamanlı seçenek, saklanan P8 ve P15 kayıtlarıyla doğrulandı.
3. P336 (yerel kayıt) sırasındaki 120 adres ile P339 sıfat dizinindeki (yerel kayıt) 19 adres kesişmiyor. Birleşim P339 listesinin (yerel kayıt) sırasıyla aynı. Her anahtar cümle kimliği ve sıfır tabanlı sözcük sırasından oluşuyor. Öbek bitişi aralığa dahil değil.
4. P322–P335 ve P337–P339 kararlarındaki kaynak, öneri, öbek ve eylem bağlantısı korundu. P336 birincil ipuçları ilk 120 konuma aynen taşındı. Son 19 için eşleme aşağıda. Ana gruplar tek seçimli. İkincil ipuçları sayıya tekrar eklenmiyor.
5. Tam cümle metinleri karakter karakter eşlendi. Farklı belgelerdeki benzer içerik ayrıca araştırılmadı. Tekil metin tablolarında ilk görülen adres bırakıldı. Sözcük biçimi sayımı için Türkçe küçük harf ve NFC kullanıldı. Özgün yüzey aday doğrulamasında değiştirilmedi.

| Önceki sınıf | P340 baskın ipucu | Konum |
|---|---|---|
| time | Geçen zaman veya devre | 2 |
| route_abl | Önünden, yanından veya bir noktadan geçiş | 8 |
| route_subject | Hareketi açıklayan olay veya özne | 3 |
| coordinated | Belirtili nesne okuması | 1 |
| speech | Belirtisiz nesne okuması | 1 |
| participle | Belirtili nesne okuması | 1 |
| bird | Hareketi açıklayan olay veya özne | 1 |
| towards | Hedef veya yönelme | 1 |
| over | Bulunma ve yön sözü | 1 |

Ortak ve ayrı özne kararları aynı kategoriye taşındı. P339’daki örtük deneyimleyen ayrıca gösterildi. P336’daki üç özel bağlantı ile açık yazım ve sonraki cümledeki üç bağlantı, cümle içi uzaklık tablosunda yok. Sol komşu etiketi kaynağın son alanı. Ek durumunun ve nesnenin kesin doğruluğu varsayılmadı.

## Kararların izi

| Aşama | Özgün kayıt | Konum | Önceki fiil önerisi |
|---|---|---|---|
| P322 | İnceleme (yerel kayıt) · [Makbuz](../p322_giderken_archive/receipt.json) | 23 | 22 |
| P323 | İnceleme (yerel kayıt) · [Makbuz](../p323_gelirken_archive/receipt.json) | 5 | 5 |
| P324 | İnceleme (yerel kayıt) · [Makbuz](../p324_cikarken_archive/receipt.json) | 25 | 25 |
| P325 | İnceleme (yerel kayıt) · [Makbuz](../p325_ederken_archive/receipt.json) | 21 | 21 |
| P326 | İnceleme (yerel kayıt) · [Makbuz](../p326_okurken_archive/receipt.json) | 10 | 10 |
| P327 | İnceleme (yerel kayıt) · [Makbuz](../p327_yerken_archive/receipt.json) | 7 | 7 |
| P328 | İnceleme (yerel kayıt) · [Makbuz](../p328_dusunurken_archive/receipt.json) | 6 | 6 |
| P329 | İnceleme (yerel kayıt) · [Makbuz](../p329_yazarken_archive/receipt.json) | 4 | 4 |
| P330 | İnceleme (yerel kayıt) · [Makbuz](../p330_cizerken_archive/receipt.json) | 4 | 4 |
| P331 | İnceleme (yerel kayıt) · [Makbuz](../p331_tutarken_archive/receipt.json) | 4 | 4 |
| P332 | İnceleme (yerel kayıt) · [Makbuz](../p332_donerken_archive/receipt.json) | 4 | 4 |
| P333 | İnceleme (yerel kayıt) · [Makbuz](../p333_batarken_archive/receipt.json) | 3 | 3 |
| P334 | İnceleme (yerel kayıt) · [Makbuz](../p334_cekerken_archive/receipt.json) | 3 | 3 |
| P335 | İnceleme (yerel kayıt) · [Makbuz](../p335_koyarken_archive/receipt.json) | 1 | 1 |
| P337 | İnceleme (yerel kayıt) · [Makbuz](../p337_gecerken_archive/receipt.json) | 13 | 13 |
| P338 | İnceleme (yerel kayıt) · [Makbuz](../p338_acarken_archive/receipt.json) | 3 | 3 |
| P339 | İnceleme (yerel kayıt) · [Makbuz](../p339_ucarken_archive/receipt.json) | 3 | 3 |

## Aday yolları

P336–P339’dan 139 sözcük için etiket, aday üstverisi veya boşluk kaydı ve 21 özgün yazım için 178 fiziksel yol bir araya getirildi. P11 üst önbelleği ve etkilenen dört yazımın P21 değişiklik satırları önceki aşamalarda çıkarıldığı şekliyle kullanıldı. İlgili kaynak satırları [karşılaştırmada](KARSILASTIRMA.md) bulunuyor.

Her hedef için kaynak anahtarının bulunması, TAM_AOR + CONV_KEN taşıyan adayın bulunması ve bu adayın daha önce önerilmiş olması ayrı alanlar. Açarken için kaynak yokken fiil adayı var. 2.1.6106/8 için git- adayı var ama yazım açık. Bu yüzden fiil adayının 139 konumda bulunması, 139 doğru çözüm anlamına gelmiyor.

13 iç değerlendirme konumundaki eski ilk seçim kaynak anahtarıyla uyuşuyor. Bu 13 kayıt 139 içinde zaten var. Önceki önerilerle uyuşmazlıklarından yeni bir seçici hata oranı türetilmedi. Veriler geliştirme ve regresyon amaçlı.

## Dosyalar

| Dosya | İçerik |
|---|---|
| İnceleme (yerel kayıt) | 139 satır. Bağ, özne, kaynak, fiziksel yol ve önceki karar. |
| Sayımlar (yerel kayıt) | Kök türüne ve tam metin tekrarlarına göre dökümler, sol etiket ve uzaklık kontrolleri. |
| [Özet](summary.json) | Sınıf toplamları, eski kapsamlar, kartlar ve sonraki adresler. |
| P8 (yerel kayıt) · P15 (yerel kayıt) · P21 (yerel kayıt) | Aynı sırada 139 kayıt. Özgün incelemelerin arşivlenmiş dilimleri. |
| Önbellek (yerel kayıt) · Fiziksel yollar (yerel kayıt) · Kanıt (yerel kayıt) | 21 yazım ve özgün kaynağa giden dosya adları. |
| Karşılaştırmalar (yerel kayıt) | Ana sayım dışında 15 kayıt. |
| Sonraki adresler (yerel kayıt) | Sekiz iç eğitim örneği ve bir eski değerlendirme konumu. |
| [Kartlar](desenler.json) · [Desen kayıtları](DESENLER.md) | D560–D569. 163 adresin tamamı önceki arşivde vardı. |

Bir adres birden çok kartta bulunabilir. Önceki 559 kart saklandı. 569 kartın ve 634 hızlı filtrenin kayıt sayıları ile 163 sözcüğün UTF-16 vurguları denetlendi.

Sıradaki düşünmeden kayıtları P339 yan dökümünden (yerel kayıt) alındı. P262 (yerel kayıt) içindeki 3.158.29/30 birim adresi ile P263 (yerel kayıt) karşılaştırmasında kullanılan sözcük/birim ayrımını koru. P340 sözcük adresi 3.158.29/15.
