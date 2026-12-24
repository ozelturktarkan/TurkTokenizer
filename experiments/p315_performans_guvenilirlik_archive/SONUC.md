# P315 · Performans İzleyicisi ve Güvenilirlik İzleyicisi

[Desen kayıtları](DESENLER.md) · [Konum konum gerekçeler](DESENLER.md) · İnceleme (yerel kayıt) · [Dökümler](KAYNAKLAR.md) · [Makbuz](receipt.json)

**30 kullanımın hepsinde “İzleyicisi” üzerindeki -si, araç adını kuran üçüncü tekil iyelik eki.** Belirtme görevini iki örnekte bunun ardından gelen -ni üstleniyor. Son sözcükte 30 kaynak okumasını da korudum. İlk sözcükte bir olası yazım hatası açık kaldı.

| Araç adı | Yalın | Bulunma | Bulunma + ki | İlgi | Belirtme | Toplam |
|---|---|---|---|---|---|---|
| Performans İzleyicisi | 10 | 6 | 1 | 0 | 1 | 18 |
| Güvenilirlik İzleyicisi | 9 | 0 | 0 | 2 | 0 | 11 |
| Güvenlilirlik İzleyicisi | 0 | 0 | 0 | 0 | 1 | 1 |
| **Toplam** | **19** | **6** | **1** | **2** | **2** | **30** |

## Eki hangi sözcük taşıyor?

[Desen kayıtları](DESENLER.md) aynı ad iki kez geçiyor. 2.1.5619 ve 2.1.5623’te önce “Performans İzleyicisi’nde” ile görüntüleme ortamı belirtiliyor. Ardından “Performans İzleyicisi görüntüleme özelliklerini” öbeği geliyor. Değiştirilen şey özellikler. İkinci geçişte belirtme ekini **özelliklerini** taşıyor. Bu yüzden 28 cümle kaydı için 30 ayrı karar var.

- [Desen kayıtları](DESENLER.md) yalın kullanıldığında iki kez özne. Sekiz kez görünümü, grafiği, pencereleri veya görüntüleme özelliklerini belirtiyor.
- [Desen kayıtları](DESENLER.md) sekiz kez özne, bir kez “için” ilgecinin tamamlayıcısı. İki “İzleyicisi’nin” örneği veri dosyalarını ve grafiği araca bağlıyor.
- [Desen kayıtları](DESENLER.md) örneğinde -ki doğrudan araç adının bulunma eki üzerine geliyor. En yakın ad “veritabanıyla”. Nitelemenin devamındaki günlük dosyalarına veya verilerine kadar uzanıp uzanmadığı belirsiz. İki “İzleyicisi görünümündeki” örneğinde ise -ndeki, görünüm sözcüğünde.

## Bir cümlede iki ayrı sorun

> Güvenlilirlik İzleyicisi'ni kullanabilir .

[Desen kayıtları](DESENLER.md) ilk P8 TRAIN kaydında da **Güvenlilirlik** biçiminde. Satır 151176’daki kaynağın kökü “güvenlilir”. P21’de ilk çözümleme de son yol da sıfır. “Güven[l]ilirlik” içindeki işaretli harf çıkarıldığında 11 araç adındaki ilk sözcükle tam eşleşme sağlanıyor. Bu güçlü bir yazım şüphesi. Özgün metni korudum ve “güvenlilir” için yeni kök önermedim.

“Güvenilirlik” için sekiz adaydan kaynağın kullandığı yol **Güven + il + ir + lik**. “Güvenilir + lik” de var. Aradaki tercih, kaynak etiketiyle ilgili. İlk sözcüğü düzeltme varsayımı ikinci sözcüğün kesmeli yolunu açmıyor.

[Desen kayıtları](DESENLER.md) için **İzle + yici + si + ni** okumasını “kullanabilir” destekliyor. Özne belirtilmemiş. 2.1.2464/1’de “Performans İzleyicisini başlatın” aynı hedef anahtarını taşıyor. Kesmesiz biçimde eşleşen yolun kimlikleri `12715, 224312, 224066, 223472`. Kesmeli biçimde iki ilk çözümlemeden sonra son yol yok. P314’teki iki başka araç adı (yerel kayıt) da aynı kesmeli sonucu veriyor.

## Aday denetimi

[Desen kayıtları](DESENLER.md) kesmesiz 20 kullanımında altışar adaydan biri kaynak anahtarına uyuyor. On kesmeli kullanımın tamamında **NO_NATIVE_PATH** kayıtlı. İlk çözümleme sayısı -ndeki için dört, kalan dokuz konumda iki. İlk sözcükler de sayılınca 60 konumun 49’unda kaynak yolu var. Dokuz adda yalnız son sözcüğün, bir adda her iki sözcüğün yolu eksik.

[Kesme denetimi](../early/P021/surface_candidates_p21.py) özel ad kökü arıyor ve kesmeden önceki ekleri sayı ve iyelikle sınırlıyor. Kaynağın hedefi ise fiil kökünden **V_AGENT** ile türemiş ad. Bu kısıtlar, kesmesiz yolu olduğu gibi kesmeli biçime taşımayı engelliyor. Önbellek, elenen her ilk çözümlemenin tek tek izini vermiyor. **Seçici hatası sayılmadı.**

[Desen kayıtları](DESENLER.md) 26.866 adres ve 319 kart içeriyor. İncelenen 352 TRAIN adresinin 180’i arşive yeni eklendi. Bu çalışma tek belgedeki hedeflere dayanan bir geliştirme incelemesi ve ajan taslağıdır. P21, ham metin, etiketler ve üretim korunuyor. Eğitim veya deney çalıştırılmadı. Kapalı TEST açılmadı.

## P316 önerisi

[Desen kayıtları](DESENLER.md) 28 “olay”, 18 “güvenlik” ve iki “sistem” komşuluğunu inceleyelim. “Olay günlüğü” ile “bir olay günlüğe kaydedildiğinde” arasındaki öbek sınırını belirleyip ardından kök, çoğul ve iyelik seçimlerine bakalım.
