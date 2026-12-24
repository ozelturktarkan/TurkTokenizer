# P473 · Koşu incelemesi

[Sonuç](SONUC.md) · Ana konumlar (yerel kayıt) · Kontroller (yerel kayıt) · P472 (yerel kayıt) · 62 dal (yerel kayıt) · [İnceleme ve P474 planı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

**30 ana TRAIN konumunda 26 ilişki uyumu, üç uyuşmazlık ve bir erteleme var.** İlişki ile tercih edilen hedef yolu 25 konumda birlikte uydu. 22 konumda tek desteklenen yol kaldı. 23 eşleşmede adreslerin her birinde en az bir aday vardı. Bu son sayı dayanakların çözümünü doğrulamaz.

| Dal | İlişki | İlişki ve tercih | Tek hedef yolu |
|---|---:|---:|---:|
| K09.4 geçmiş eylem | 6/6 | 6 | 6 |
| K17.1 ettirgen | 7/8 | 7 | 7 |
| K17.2 edilgen | 8/8 | 8 | 5 |
| K17.3 dönüşlü | 5/8 | 4 | 4 |

## Zaman ve çatı

Geçmiş zaman 21/21 konumda önerildi. Tercih edilen geçmiş yoluyla 20 eşleşme var. Çatı ve geçmiş zamanın örtüştüğü 15 konumun 14’ünde aynı tercih yolunda iki karar ve ilişki uydu. Bu 15 konum ana toplamın içinde. Üç “duydun” örneğinde P298’in fiil tercihi desteklendi. Arşivdeki ek-fiil yolu ayrı tutuldu. Kalan dokuz ana konumda geçmiş önerisi yok.

- 3.49.91/3 “arttırdım” için P21’de yalnız “arttır” köküyle geçmiş zaman var. Beklenen “art + ettirgen” yolu yok. Zaman doğru, ettirgen bağı kurulamadı.
- 1.15.122/19 “hazırlanıyorum” ertelendi. 3.207.39/3 “hazırlanıyoruz” sözcüğü “Biz”e, 3.49.43/5 “hazırlanmıştım” ise “iyi”ye edilgen olarak bağlandı. İkincisinde “iyi” zarf görevinde. Üçünde de dönüşlü yol eksik. Edilgen rakip ile sıfat kökünden durum değişimini anlatan yol mevcut.
- 1.15.155/16 “kıpırdanmaksızın” ve “yattı” bağlamı uydu. Mevcut yol edilgen ve zarf-fiil taşıyor. Dönüşlü yol eksik olduğundan bu konum fiziksel başarıya girmedi.
- Beş konumda da aday araması tamamlanmış. Dört uyuşmayan veya ertelenen ilişki bu grubun içinde. Eksik yollar seçici hatası sayılmadı. “Mozglyakov”, “Aleksandrovna” ve “Loisel” adresleri bulundu, üçünde de ad adayı eksik.
- Üç gelecek sıfat-fiilli edilgen içerikte tercih desteklendi, yol tekilleşmedi. “Düşürüleceği” örneğinde dış çatı edilgen.

## Kontroller ve sonraki adım

On karşı örnekte öneri çıkmadı. Hedef dışında 17 öneri var. “Yardım ister misin?” içinde “Yardım” için “yar + geçmiş + birinci tekil” önerisi ayrıca incelenmeli. Bu konum P474’te ortak ad grubunda. Hedef dışı öneriler ana başarı sayısına katılmadı.

P472’nin 31 eşleşmesi korundu. “Karşılanmadığı” ve “vicdansız” için “ortamlar” ve “insanlar” bulundu. Toplam 33/34. K16.2’de “karşılanamayacağı” da “ortamlar”a bağlandı ve sonuç 9/9 oldu. Altı karşı örnekte öneri çıkmadı. İki çoğul adın kendisine yapılan öneriler kalktı, ek öneri sayısı 28’den 26’ya indi. “Euro'nun” yüzeyindeki ilgi işareti fiziksel aday sağlamadı, “artacağı” bağı kısmi kaldı.

P438 ölçütleriyle 62 dalın 58’inde kısmi kanıt var. P465 planının son dörtlüsü K02.1, K02.2, K06.1 ve K06.2 ilk doğrudan sınamayı bekliyor. P474 için 36 ana konum, iki açık tamlayan ve sekiz karşı örnek ayrıldı. Belge dışı gönderge aktarılmayacak.

1.761 kaynak, 17 paket dosyası, 10 çıktı, 41 yapay sınama kaydı, 469 yeni birim ve 723 eski birim mevcut kayıtlardan doğrulandı. Bu çalışma bilinen TRAIN örnekleri ve ajan taslaklarıyla sınırlı. Bağımsız değerlendirme, eğitim, kalibrasyon, üretime uygulama veya kapalı TEST yok.
