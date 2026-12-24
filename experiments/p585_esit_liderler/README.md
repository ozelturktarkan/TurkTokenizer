# P585 · İlk sıradaki adayları bağlamla karşılaştırma

`BASLAT.cmd` yerel CPU'da iki kolu aynı koşuda karşılaştırır. P584 geniş kolunun kayıtlı kararlarını kullanır. Hazırlık makbuzları, donmuş P21 sözleşmesi, eski kontroller ve yeni karşıt örnekler başlangıçta denetlenir.

## Hedefler

P584'teki 267 yanlış kabulün 114'ünde kaynak çözümlemesi ilk sırayı başka adaylarla paylaşıyor. Bunlar 109 cümlede 48 DEV ve 66 P225 konumu. P584'ün kontrolündeki 92 konum P585'te ikinci hedef grubuna geçti.

| İlk sıradaki aday sayısı | Konum | İncelenecek aday |
|---|---:|---:|
| İki | 22 | 44 |
| Üç ile 28 arasında | 92 | 643 |
| Toplam | 114 | 687 |

İlk fark 40 kökte, 36 kök türünde, 33 ek zincirinde ve beş son türde. 107 konumda mevcut diziden farklı, tekil ve ikileme kilidi olmayan kaynak yolu var. Üç kaynakta birden fazla fiziksel yol bulunuyor. İki kaynak mevcut kimlikleri paylaşıyor. İki “şimdi” konumu ikileme kontrolünde kalıyor. Bu ayrımlar ölçümde kullanılır. Adres ve kaynak etiketleri karar işlevine girmez.

## Karar ve karşılaştırma

- 2.497 cümlede 13.374 eşitlik ve 50.240 ilk sıra adayı kayıtlı. Bütün liderler ve mevcut seçim aynı komşularla puanlanır. Adayların sırası kazananı belirlemez. Önceki seçimleri değiştiren öneriler bağlama geri beslenmez.
- Fiil çatısı ve çekim zinciri, ad öbeği, kişi uyumu, bağlaç, belirleyici ve zarf görevleri değerlendirilir. Önceki müdahaleler, kilitler ve temel puanı değişen konumlar korunur. Birincilik paylaşılırsa, taban desteği aşılmazsa ya da yeni yol tekil ve farklı değilse karar değişmez.
- Dar kol, tek güçlü ipucu grubuna karşı rakip ve taban desteği bulunmadığında ve başka bir lider aynı yeni token dizisini paylaşmadığında önerir. Geniş kol diğer adaylarla tabanı aşan zayıf desteği de değerlendirir. İki kolun geri çözümü ham metinle karşılaştırılır.
- Kararlar kapatıldıktan sonra 28.450 konumda durum, seçilen çözümleme ve kimlik dizileri P584 geniş koluyla karşılaştırılır. 22.142 doğru, 27 engel, 489 tarihsel eşleşme ve son 30 kazanım ayrı izlenir. Bu gruplar kesişir. Kayıplar, farklı yanlışlar, belirsiz konumlardaki değişimler ve hedef dışı etkiler de raporlanır.
- “Marka” için P584'te işaretlenen örnek ayrıca saklanır. Olası kaynak uyuşmazlıkları yalnız inceleme amacıyla raporlanır. Etiket ve sayaçlar değiştirilmez. 98 A1 aday eksikliği ayrı kalır.

## Çıktılar

`status.json` ilerlemeyi gösterir. Koşu başlayınca `runs/<koşu>/run.log` yazılır. Ölçüm kesilirse aynı başlatıcı, makbuzu geçerli karar izlerinden devam eder. Tamamlanmış sonuçların özetleri yeniden açılışta doğrulanır.

`SONUC.md` iki kolu karşılaştırır. Koşu klasöründe `ikili_22.tsv`, `coklu_92.tsv`, `inceleme_114.tsv`, `adaylar_687.tsv`, `kaynak_inceleme.tsv`, `degisimler.tsv`, `kayiplar.tsv` ve koruma listeleri bulunur. `sonuclar.json` sayımları, `receipt.json` çıktı özetlerini içerir.

Kuralların geliştirilmesinde bu örnekler incelendi. Sonuçlar DEV ve P225 üzerinde regresyon denetimi içindir. Bağımsız değerlendirme, kapalı TEST, eğitim, kalibrasyon ve yayın işlemi yoktur. Hiçbir öneri üretime otomatik uygulanmaz.
