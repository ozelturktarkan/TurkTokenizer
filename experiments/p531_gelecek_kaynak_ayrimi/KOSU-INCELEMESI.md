# P531 · Denetim düzeltmesi ve dört grubun sonuçları

**Ek koşul 14 uyuşmazlığı düzeltti, üç eski eşleşmeyi kaybetti. Net artış 11 ve yeni toplam 6.764.** Önceki 6.753 eşleşmenin 6.750’si korundu. Tam koruma hedefi karşılanmadı. Kaynaklar, öneriler ve puanlar ilk koşudaki hâliyle saklandı.

[Koşu raporu](SONUC.md) · 17 değişim (yerel kayıt) · Üç kayıp (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

## Hata ve doğrulama

İlk koşu (yerel kayıt) 79 yapay sınamayı, taramayı, kaynak ölçümünü ve 32 çıktıyı tamamladı. Son denetimde “diğer ana” grubunun tamamında sıfır değişim bekleniyordu. Bu grupta iki etkin kök eksiği de bulunuyor. Gevşek karşılaştırmada “beni yatıracakları yer” örneğindeki 1.6.293/12 konumu sıfat-fiilden adlaşmış yola geçti. Kaynak kökü eksik olduğundan her iki yol da ölçüm dışı. “Dayanılacak” değişmedi.

Düzeltilen [denetim](kosu_denetimi.py), diğer ana gruptaki değişimlerin yalnız iki kök eksiğinin adresleriyle sınırlı olduğunu ve bu adreslerin hiçbirine doğru, yanlış, kazanç veya kayıp yazılmadığını doğruluyor. Gevşek koşulun 422 değişimi 169 kazanım, 249 kayıp, üç farklı yanlış ve bir ölçüm dışı değişime ayrılıyor. Diğer koşullarda ölçüm dışı değişim yok.

İlk hazırlık ve hata kaydı (yerel kayıt) ile ilk makbuz (yerel kayıt) korundu. Düzeltilmiş denetim kaydı (yerel kayıt) ilk koşuya bağlıdır. 32 çıktı tek tek aynı SHA-256 özetini taşıyor. Deney, yapay sınamalar ve kaynak ölçümü yeniden çalıştırılmadı. Düzeltilmiş denetim geçti ve durum COMPLETE oldu.

## Beş koşul

| Koşul | Düzeldi | Korundu / 6.753 | Kayıp | Farklı yanlış | Puan dışı değişim | Net | Toplam | Gelecekte açık |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P530 ek | 0 | 6.753 | 0 | 0 | 0 | 0 | 6.753 | 386 |
| Başlık | 4 | 6.752 | 1 | 0 | 0 | +3 | 6.756 | 383 |
| Dar | 5 | 6.750 | 3 | 0 | 0 | +2 | 6.755 | 384 |
| Ek | 14 | 6.750 | 3 | 0 | 0 | +11 | 6.764 | 375 |
| Gevşek karşılaştırma | 169 | 6.504 | 249 | 3 | 1 | −80 | 6.673 | 466 |

Ek koşulda yalın gelecek grubunda dört kazanım ve bir kayıp, sağ başta beş kazanım ve iki kayıp, zaman ve tarzda beş kazanım görüldü. Sözlük ve diğer rakipler grubunda değişim olmadı. 386 eski uyuşmazlığın 372’si kaldı. Üç yeni kayıpla 375 açık konum (yerel kayıt) ve 238 farklı yazım var. Gelecek grubundaki 1.014 konumun 637’si eşleşiyor, ikisinde kök eksik. 549 etkin korumanın 546’sı, 6.204 sabit korumanın tamamı ve 77 ayrı kontrolün tamamı korundu.

## Kaynak incelemesi

- Aynı başlığın iki kullanımı (yerel kayıt) 3.231.1/6 ve 3.231.1/15 adreslerinde “sevgili dostlarına şimdi kim bakacak” dizisini içeriyor. Kaynak ilkinde çekimli fiil, ikincisinde sıfat-fiil veriyor. İkisinde de soru yüklemi okuması güçlü. Ek koşul ikisini de çekimli fiil seçti. İkincisi kayıp olarak sayıldı.
- “Gizli olacağı anlamına gelir” ve “karşı çıkacağı şeklinde özetlenebilir” örneklerinde kaynak sıfat-fiil, ek koşul adlaşmış yol veriyor. Bunları yan cümle bağlantısı, aktarım ve kaynakta kullanılan etiketleme ölçütleriyle birlikte incelemek gerekir. İkisi de kayıp olarak sayıldı.
- Beş “duruma gelmek” kazanımı kaynakta çekimli fiile dayanıyor. “Oynayacak duruma geldi” iki konumda aynı kısa bağlamla yer alıyor. Bu beş eşleşmeyi bağımsız dilbilimsel doğrulama saymamak gerekir.
- Olası kaynak sorunları (yerel kayıt) listesinde başlangıçta 60 uyuşmazlık ve 17 eşleşme vardı. Ek koşulda dokuz kazanım ve iki kayıpla 53 uyuşmazlık kaldı. Bu 77 konum ile 77 ayrı kontrol yalnız iki adreste örtüşüyor. “Çıkacağı” otomatik işaretler dışında kaldı. Üç kaybın tamamı inceleme önerisidir. Hiçbir etiket değiştirilmedi.

## Tam tarama

P530 temeli 27.512 cümlede 295.907 uygun TRAIN konumunda yeniden üretildi. 284.294 dış konumda değişiklik yok. 100 çelişki aynı kaldı. Dört daldaki 7.632 puanlanabilir tek öneride kaynak uyumu %88,48’den %88,63’e çıktı. Tüm taramada puanlanabilen 8.817 tek önerinin 7.603’ü eşleşti (%86,23). 1.834 kişi kontrolünde kayıp yok. 41 zarf kontrolündeki 10 fark ve 257 seçici eşleşmesindeki iki eski risk sürüyor. Eğitim, kalibrasyon, kapalı TEST veya üretime aktarım yapılmadı. Bunlar daha önce incelenmiş TRAIN sonuçlarıdır.

## P532 önerisi

Ek koşulun değiştirdiği 17 kararı birlikte inceleyelim. Üç kaybı 14 kazanımla aynı kurallarda sınayalım. Tekrarlanan başlığın ilk “bakacak” konumunu ayrıca kontrol edelim. İki benzer soruyu yalnız kaynakla eşleşmek için yapay biçimde ayrıştırmayalım. Başlık tekrarı, yan cümle ve aktarım bağlantısını etiket tutarlılığından ayrı raporlayalım. 6.764 eşleşmeyi (yerel kayıt) ve 295.907 uygun konumu yeniden denetleyelim.
