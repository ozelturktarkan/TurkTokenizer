# P290 · Kaynak ve doğrulama kaydı

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P289](../p289_comma_archive/SONUC.md)

Bu aktarımda kayıtlı metin, komşu konum, kaynak etiketi, aday anahtarı ve kodlanmış parçalar karşılaştırıldı. Model çağrısı yapılmadı.

| Döküm | Kapsam |
|---|---|
| Yönelme (yerel kayıt) | Aynı cümlede iki kullanım. İlkinde yayımlanan parça dizisi, ikincisinde aday ve kabul geçmişi de var. |
| Eğitim (yerel kayıt) ve kökler (yerel kayıt) | Beş TRAIN konumu, P21 tam ve iç sayımları, P12 şablonu ve karşılaştırma yolları. |
| İç seçim (yerel kayıt) | Beş eğitim konumundan ikisinin P259 geçmişi. İki yeni adres olarak sayılmadı. |
| DEV (yerel kayıt) | Üç kaynak konumu ve bunlara ait model kararları. |
| Dış etiketler (yerel kayıt) | BOUN’da üç türetim örneği, IMST’de ayrı bir iyelik okuması. |
| Karşılaştırma (yerel kayıt) ve aynı cümle (yerel kayıt) | 23 TRAIN karşılaştırması. İki iç kaydın ek geçmişi ile P260’ın “sorumluluğun” adayları. |

## Adres ve sayım ilkeleri

1. Ana kaynakta cümle kimliğinden sonraki / sayısı sözcük dizinidir. @ sayısı karakter başlangıcını gösterir. İkisi de sıfırdan başlar. Vikipedi ve UD dosyalarındaki kaynak satırları birden sayıldı. D35, D33 ve P260’tan gelen konumlarla P289’un ikinci “yükümlüye” adresi korundu.
2. P177 kaynak özeti (yerel kayıt) ile eşleşen Vikipedi dosyasının (yerel kayıt) yalnız P244’e kayıtlı cümlesi alındı. 3241947 satırındaki özgün metin, 3241956 ve 3241965 satırlarındaki iki sözle eşleştirildi. P289 panelindeki (yerel kayıt) P243 ve P244 tam dizileri kilitli sözlüğün (yerel kayıt) yüzey baytlarıyla birebir çözüldü. Başlangıç ve bitişler ID sınırlarına denk geliyor. İlk kullanım için puan veya sıfır işlemi varsayılmadı.
3. P15 TRAIN (yerel kayıt), P21 tam sayımları (yerel kayıt), iç sayımlar (yerel kayıt), belge ayrımı (yerel kayıt) ve karşıt aday üstverisi (yerel kayıt) karşılaştırıldı. Kaynak etiketinin P12 ve P15 biçimleri saklandı. [Desen kayıtları](DESENLER.md) bağlantısı P12 şablonuna (yerel kayıt) dayanıyor. Temel sözlük (yerel kayıt) ile sözlükteki kimlik, yüzey ve kanonik başlangıç ayrı kaydedildi.
4. P21 iç seçimleri (yerel kayıt) ile P259’un birimleri cümle, sözcük, metin, konum ve tam yol üzerinden karşılaştırıldı. [P259 tanımı](../p259_unseen_forms/material.py) desen sayımında başlangıç türünü, her işlemi ve son türü kullanıyor. Kök bu karşılaştırmadan çıkarılıyor. Beş ana kayıt içinde iki konum iç eğitimden ayrıldı. İki kayıt için işlem ve ID karşılıkları mevcut önerinin parçalarından bulundu. A2 kabulü çıkarılmadı.
5. P21 DEV seçimi (yerel kayıt) ve canlı karar arşivinde (yerel kayıt) seçilen anahtar ile kabul ayrı karşılaştırıldı. P21’in CALIB kaynak kayıtlarında (yerel kayıt) yüküm ile başlayan bir biçim bulunmadı. P250–P255 karşılaştırmalarında aynı üç DEV konumunun seçimi, rotası ve ID dizileri kontrol edildi. Önceden görülen DEV ve iç kayıtlar geliştirme verisidir.
6. BOUN TRAIN (yerel kayıt) ile IMST TRAIN (yerel kayıt) kaynaklarında sözcük biçimi ve özellik alanları özgün satırlardan alındı. BOUN kaydında belge kimliği varsayılmadı. Bağlam açıklamaları ajan değerlendirmesidir. Eski otomatik etiketlere yeni insan doğrulaması atfedilmedi.

## Koşular

| Aşama | Ölçüm | Çıktılar |
|---|---|---|
| P244 | Sonuç (yerel kayıt) · [Özet](../p244_comma_boundary/runs/20261212T104741643777Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p244_comma_boundary/runs/20261212T104741643777Z/receipt.json) |
| P250 | Sonuç (yerel kayıt) · [Özet](../p250_regression/runs/20261215T024930610319Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) · [Özet](../p251_scoped_pairs/runs/20261215T034803953856Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |
| P252 | Sonuç (yerel kayıt) · [Özet](../p252_agreement_gate/runs/20261215T041314634584Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p252_agreement_gate/runs/20261215T041314634584Z/receipt.json) |
| P253 | Sonuç (yerel kayıt) · [Özet](../p253_cok_context/runs/20261215T050239990404Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p253_cok_context/runs/20261215T050239990404Z/receipt.json) |
| P254 | Sonuç (yerel kayıt) · [Özet](../p254_cok_crossfit/runs/20261215T053740284876Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p254_cok_crossfit/runs/20261215T053740284876Z/receipt.json) |
| P255 | Sonuç (yerel kayıt) · [Özet](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/receipt.json) |
| P259 | Sonuç (yerel kayıt) · [Özet](../p259_unseen_forms/runs/20261215T091030921930Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p259_unseen_forms/runs/20261215T091030921930Z/receipt.json) |
| P260 | Sonuç (yerel kayıt) · [Özet](../p260_missing_paths/runs/20261215T094459542674Z/result.json) | Kayıt (yerel kayıt) · [Makbuz](../p260_missing_paths/runs/20261215T094459542674Z/receipt.json) |

P21 kilidi (yerel kayıt) ve deney makbuzu (yerel kayıt) korundu. Yeni arşiv makbuzu kullanılan girdiler ile üretilen dosyaların SHA-256 özetlerini içerir.
