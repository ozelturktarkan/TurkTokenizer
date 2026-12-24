# P289 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P288](../p288_aorist_archive/SONUC.md)

Dört tamamlanmış koşunun hazırlık ve çıktı dosyaları kendi makbuzlarıyla, makbuz özetleri P288 ile karşılaştırıldı. P288’deki 21.148 adres ve 60 kart taşındı. Önceki dosyalar yerinde korundu.

| Aşama | Belgeler | Doğrulama |
|---|---|---|
| P243 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) | [Özet](../p243_dative_witnesses/runs/20261212T102522287264Z/result.json) · [Makbuz](../p243_dative_witnesses/runs/20261212T102522287264Z/receipt.json) |
| P244 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) | [Özet](../p244_comma_boundary/runs/20261212T104741643777Z/result.json) · [Makbuz](../p244_comma_boundary/runs/20261212T104741643777Z/receipt.json) |
| P250 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · Eşlenmiş kayıtlar (yerel kayıt) | [Özet](../p250_regression/runs/20261215T024930610319Z/result.json) · [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) · Kararlar (yerel kayıt) · Eşlenmiş kayıtlar (yerel kayıt) | [Özet](../p251_scoped_pairs/runs/20261215T034803953856Z/result.json) · [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |

## Arşiv dosyaları

| Döküm | Satır | Birim |
|---|---:|---|
| Panel (yerel kayıt) | 16 | P244 özgün cümlesi, odak, eski ve yeni cümle dizileri, önceki karşılaştırma ve P250–P251 sonuçları |
| Sözcükler (yerel kayıt) | 43 | 41 doğrudan komşu ile “gelir” ve “gelmez” |
| Virgüller (yerel kayıt) | 45 | Metindeki virgül, iki ID dizisindeki sırası ve varsa komşu adresleri |
| Ek metinler (yerel kayıt) | 5 | P251’de aynı sınır kuralıyla yönlendirilen dört P246 kontrolü ve bir DEV cümlesi |
| Ek sözcükler (yerel kayıt) | 10 | Ek metinlerdeki virgülün sol ve sağ sözcükleri |

Sözcük adresi cümle kimliği, @ işareti ve özgün metindeki sıfır tabanlı karakter başlangıcından oluşur. BOUN’da belge kimliği yok. İki “damar” ayrı konumlar. İki virgüle komşu “klavye” tek adres. Dört ek “geri” adresi D08’de, “gelir” adresi D58 ve D59’da zaten vardı. Kartların toplamı tekil sözcük sayısı vermez.

## Karşılaştırma yöntemi

1. P243 incelemesindeki (yerel kayıt) yedi BOUN ve sekiz Vikipedi odağı metin, konum, aday, kaynak ve fiziksel ID ile eşleştirildi. P243’ün tek boşluk karşılaştırması ayrı saklandı. Ek cümle P288 Vikipedi kaydıyla (yerel kayıt) birebir eşleştirildi. Bunlar önceden seçilmiş geliştirme kayıtları.
2. P244’ün [sınır uygulaması](../p244_comma_boundary/model.py) ve [kayıt biçimi](../p244_comma_boundary/pilot.py) incelendi. Her virgülün başlangıcı ile [52] ID’si her iki cümle dizisinde aynı sırada bulundu. Her dizi tam olarak metindeki virgül sayısı kadar 52 içeriyor. Yalnız bu panelde, iki yanında harf bulunan 21 virgül P244’ün kayıtlı sınırlarıyla birebir eşleşiyor.
3. P251’in yönlendirme kayıtlarındaki sözcük başlangıçları ve özgün metin kullanılarak iki yan eşlendi. P243’ün değişim dökümünde olmayan komşularda P251’in P185 kolundaki BPE parça dizisi, iki eski cümle dizisinde virgüle bitişik dilimle karşılaştırıldı. P244’te değişen yerler için doğrudan kaydedilmiş eski ve yeni ID’ler kullanıldı. “Gelir gelmez” dizisi “göreve” sonrasındaki boşluk ID’leriyle hizalandı. Aralıklar ID dizisinde sıfırdan başlar, bitiş hariçtir. P243 dizilerinde yalnız kaydedilmiş 31 değişim yerlerine konduğunda 16 P244 dizisinin tamamı birebir elde edildi. Yeni model çıkarımı yapılmadı.
4. [P250 karşılaştırması](../p250_regression/compare.py) ve [P251 yönlendirmesi](../p251_scoped_pairs/model.py) incelendi. Odak eşleşmesi seçilen anahtarı, rotayı ve ID’leri kapsıyor. Cümle eşleşmesi tam ID dizisine ait kayıtlı sonuçtur. Diğer yerel konumlarda karşılaştırma yayımlanan ID’lere dayanır. Komşular için bulunmayan eski aday, puan veya ret gerekçesi tahmin edilmedi. P251 kayıtlarındaki before alanı P185 tabanına, after alanı P251 çıkışına aittir.
5. 23 ek kabul (yerel kayıt) cümle, sözcük, başlangıç, ID ve mevcut adaylar ile eşleştirildi. Geri vokal bağlamındaki (yerel kayıt) sıralama kaydıyla aynı konum doğrulandı. Otomatik kaynak etiketleri, adayların kullanılabilirliği ve ajan yorumları ayrı tutuldu.
6. P21 sıklık tablosu (yerel kayıt) P287 makbuzundaki dosya özetiyle doğrulandı. Kapsam P20_BOUNDARY_ELIGIBLE_KNOWN_NATURAL_FULL. Sözcük alanı yazılış sayımına, yol alanı tam kanonik anahtara ve kök ile başlangıç türünün sayımına temel oldu. Bu tablo tüm sözlük ve eğitim envanterini temsil etmiyor.

P289 yalnız yerel dosya ve veri yapısı denetimidir. P21 kilidi, model kimlikleri, kaynaklar, etiketler ve eski makbuzlar değişmedi. Kapalı TEST kullanılmadı.
