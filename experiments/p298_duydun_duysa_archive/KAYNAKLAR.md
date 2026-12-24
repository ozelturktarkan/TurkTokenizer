# P298 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P297](../p297_tadayim_duyayim_archive/SONUC.md)

## Çıktılar

| Dosya | İçerik |
|---|---|
| Kaynak (yerel kayıt) | 1.296 P15 TRAIN konumu. Özgün etiket, adaylar, eşleşen kök, kişi, kip, komşular ve inceleme grupları. |
| Adaylar (yerel kayıt) | Aynı adreslerde P21 adayları, varsa boşluk ve kurtarma kaydı, ham yazılış sayımı ve iç grup. |
| Bağlam (yerel kayıt) ve diyalog (yerel kayıt) | Altı hedefin önceki ve sonraki cümleleriyle 18 kayıt ve 1.2.555–571 aralığında 16 ardışık satır. Ortak cümleler iki kere sayılmadı. |
| Nesneler (yerel kayıt) | İki “olayı” ve bir “Gregor’u” için P15, P21 ve tam frekans. |
| İnceleme (yerel kayıt) | Altı eski fiil önerisi, iki yeni nesne önerisi ve yedi çekim için sözlükte karşılaştırılan ad ve fiil yolları. |
| Hizalama (yerel kayıt) | Beş kayıtlı seçim. Kaynak, karar, fiziksel parçalar ve varsa P259 veya canlı DEV tanığı. |
| Dış TRAIN (yerel kayıt) | 18 basit yüzey ve bir “duyduysanız” karşılaştırması. |
| [Kartlar](desenler.json) | D140–D149. Aynı adres birden çok kartta görünebilir. |

## Kaynak ve yöntem

1. [P297 makbuzu](../p297_tadayim_duyayim_archive/receipt.json), [Desen kayıtları](DESENLER.md), TRAIN (yerel kayıt) ve altı fiil önerisi (yerel kayıt) doğrulandı. Hedef konumlar cümle kimliği ve sıfır tabanlı sözcük indisiyle eşlendi. Cümle içi karakter başlangıcı Python dizini, arşiv vurgusu UTF-16 birimi olarak tutuldu.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum tarandı. Ad için yalnız Noun+A3sg+Pnon+Nom^DB+Verb+Zero ardından Past veya Cond ve bir kişi etiketi, fiil için Verb+Pos ardından Past, Desr veya Cond ve kişi arandı. Desr ile Cond bu taramada biçim karşılaştırması için aynı gruba alındı. Kök yazımı ve kişi aynıysa ad ve fiil aday çifti bir kez sayıldı. Yalın geçmiş ile birleşik zamanlar ayrı. Yüzeylerde NFC ve Türkçe küçük harf dönüşümü yapıldı. Aday karşılaştırmasında özgün kök yazımı kullanıldı.
3. Aday çiftine ek olarak üç hedefin kip ve kişisinde yalın ad bildirmesi, sıfır bildirmeyle ikinci tekil geçmiş, hedef yazılışları, duy çekimleri ve belirtilen kişi ve kiplerden sonra mı / mi / mu / mü, bile veya ne olur dizisi tarandı. 1.216 çift, 58 ad karşılaştırması, yedi ikinci tekil geçmiş bildirmesi, 43 sağ bağlam ve 36 duy kaydı kesişiyor. Birleşim 1.296 adres. P23 (yerel kayıt) ile bu adreslerde ve üç nesnede eşleşme yok.
4. P21 metadata (yerel kayıt), boşluklar (yerel kayıt), kurtarma (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) frekanslar ayrı kaydedildi. Bir sözcüğün tek kayıtlı tam yolundan aday adedi çıkarılmadı. P21’de çift için aynı kökte COP_PAST ve TAM_PAST veya COP_COND ve TAM_COND ile aynı kişi aranıyor. “Etti.” ve “düşündü.” kayıtlarında adaylar nokta ayrılan birime ait. Kilit (yerel kayıt) kapsamındaki sözlük parçalarıyla her iki yolun küçük harfli biçimi verdiği denetlendi.
5. P297 hizalaması (yerel kayıt) ve kayıtlı seçimler (yerel kayıt) kullanıldı. P21’de kaynak veya seçilen yolun yalın duy çekimi olduğu veya yazılışın yedi biçime uyduğu konumlar alındı. P297’nin CALIB (yerel kayıt), DEV (yerel kayıt), iç (yerel kayıt) ve canlı DEV (yerel kayıt) girdileri ile ilgili koşuların özetleri makbuzla karşılaştırıldı. [Puan farkı tanımı](../early/P018/context_evidence_p18.py) yalnız aynı rakip olduğunda bileşen toplamına izin veriyor. Yeni model puanlaması yok.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) için P297 kayıtlarından (yerel kayıt) yedi yüzey ile “duyduysanız” seçildi. Birden çok birimi olan sözcükler tek adres. “Duydunuz” için bir BOUN yazımında öncesinde boşluk yok. Harf ve rakam temelli cümle karşılaştırmasında seçilen ana ve dış örnekler arasında birebir eşleşme yok. Bu dar denetim bağımsızlık kanıtı sayılmadı.
7. Arama adresleri 1.296 TRAIN konumu, üç ayrı nesne, “duymuştu”, dört CALIB ve DEV adresi ve 19 dış tanıktan oluşuyor. P259 iç değerlendirme konumu TRAIN’de zaten var. Önceki kartların 63 adresi yeniden kullanıldı. 1.260 yeni adres eklendi.

## Kayıtlı koşular

| Aşama | Rapor | Veri | Makbuz |
|---|---|---|
| P250 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |
| P252 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p252_agreement_gate/runs/20261215T041314634584Z/receipt.json) |
| P253 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p253_cok_context/runs/20261215T050239990404Z/receipt.json) |
| P254 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p254_cok_crossfit/runs/20261215T053740284876Z/receipt.json) |
| P255 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/receipt.json) |
| P259 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p259_unseen_forms/runs/20261215T091030921930Z/receipt.json) |

Bütün yorumlar ajan taslağıdır. Yeni model çalıştırılmadı. Kayıtlı sonuçların ve çıktıların SHA-256 özetleri makbuzda saklandı.
