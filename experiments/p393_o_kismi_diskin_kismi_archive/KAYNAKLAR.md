# P393 · Kaynaklar ve adaylar

[Sonuç](SONUC.md) · Öbekler (yerel kayıt) · Aday kanıtları (yerel kayıt) · Eğitim izleri (yerel kayıt) · [Makbuz](receipt.json)

[Desen kayıtları](DESENLER.md) üç hedefi 50 kaynak konumuyla devretti. P8 izleri (yerel kayıt) ve P15 TRAIN (yerel kayıt) kayıtlarında üçü de `kısım+Noun+A3sg+Pnon+Acc`. P12 işaretleri de aynı. Üç adresin kaynak adayları arasında `kısım+Noun+A3sg+P3sg+Nom` da bulunuyor.

| Adres | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | Kaynak dizini | Tercih dizini |
|---|---:|---:|---:|---:|---:|---:|
| 1.6.552/1 | 43994 | 3469 | 20151 | 2 | 81522 | 81522 |
| 2.1.3413/17 | 163477 | 10609 | 77507 | 34 | 351895 | 351896 |
| 2.1.3446/17 | 163991 | 10642 | 77794 | 34 | 353231 | 353232 |

Satırlar birden, sözcük, karakter, birim ve aday dizinleri sıfırdan başlıyor. P21 yollarında (yerel kayıt) kısım kökü yüzeye kısm olarak çıkıyor. Belirtme 19507 + 223448, üçüncü tekil iyelik 19507 + 224054. Fiziksel diziler 345.127 ID’lik sözlükten doğrulandı. Kilit yeniden üretilmedi.

## Aynı metin, ayrı kaynak kayıtları

Disk kayıtlarında hedef sözcük dizini 17 ve karakter başlangıcı 114. Cümle metni ve P21 bağlam imzası aynı. P15 satır numaraları ve aday dizinleri farklı. Beşer cümlelik karşılaştırma (yerel kayıt) hedeflerden önceki iki kaydın farklı olduğunu, sonraki iki kaydın ise aynı sırada tekrarlandığını gösteriyor. İkinci adresin ilkine bağlantısı inceleme dosyasında duplicate_of alanında.

## Komşu okumaları

| Sözcük | Kaynak | Bağlam okuması | İlk kayıtta kaynak → aday | İkinci kayıtta kaynak → aday |
|---|---|---|---:|---:|
| çizik | Sıfat | Ad görevinde özne | 351877 → 351878 | 353213 → 353214 |
| engeller | Çoğul ad | engelle- köklü geniş zaman | 351887 → 351890 | 353223 → 353226 |

“Çizik” için P15’te yalnız sıfat adayı var. P21 ad adayını da sunuyor. “Engeller” için P21’de engel + le + r yolunun dizinleri 351886 ve 353222. Çekimli fiil yorumunu destekleyen bu iki yolun kök ayrımı açık tutuldu. “Bozulmaz” için kaynakta boz- kökünden edilgen, olumsuz geniş zaman yolu var. P21’de bozul- köklü çekimli yol da var. Özne kararı bu iki kökten birini seçmeyi gerektirmiyor. “Kimse” için kaynakta ad, P21’de ayrıca zamir yolu var. [Karşılaştırma notlarının](karsilastirma.json) hiçbiri uygulanmadı.

## Kapsam

P392 taramasından (yerel kayıt) gelen 22 “kısmı” konumu aynı adreslerle korundu. Üç hedef için yakın bağlam (yerel kayıt) 15 kayıtta 196 sözcük ve işaret konumu içeriyor. Karşılaştırmalarla birlikte 17 belgede 34 cümle kaydı, 31 metin ve 487 konum var.

Aday dökümündeki (yerel kayıt) 62 konumun 53’ü üstveriden, dokuzu tek adaylı sıklık kayıtlarından geliyor. 23 yazımın 75 yolu saklandı. İki yazımın önceki adayları (yerel kayıt) ayrıca tutuldu. Hedeflerin kaynak ve tercih anahtarları mevcut.

İç eğitimde (yerel kayıt) bu yazım için üç belirtme, 14 iyelik işareti var. Beş eski iç seçim (yerel kayıt) diğer konumlara ait. Üç yeni hedefin kayıtlı iç tahmini yok. Kaynak ve tercih alanları model çıktısı sayılmadı.

Arşivde 353 konum yeniden kullanıldı. 134 adres ve on kart eklendi. Toplam 78.986 adres ve 1.099 kart var. Sabit açık işler (yerel kayıt) 13 konum ve dokuz yazım olarak korundu.
