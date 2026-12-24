# P314 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P313](../p313_olay_goruntuleyicisi_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 17 hedef dahil 72 P8 TRAIN konumunda seçim, satır numarası ve aday kümesi. |
| Tarama (yerel kayıt) | İki araç adı, cümle içi bağlantılar ve karşılaştırma adresleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 268 TRAIN adresi, P15 etiketleri, mevcut P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 46 cümle, gerekçeli 17 karar ve üç ad karşılaştırması. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 35 yazılış, 227 fiziksel yol, sözlük kimlikleri ve ilgili kod satırları. |
| Geçmiş (yerel kayıt) | P299’daki 16 Olayı, P313’teki üç Görüntüleyicisi ve BOUN sözcük eşleşmesi. |
| Hizalama taraması (yerel kayıt) | İç, CALIB, DEV, BOUN ve IMST TRAIN karşılaştırması. |
| [Kartlar](desenler.json) | D300–D309 ve bağlantılı adresler. |

## Yöntem

1. [P313 makbuzu](../p313_olay_goruntuleyicisi_archive/receipt.json) ile D299’un 17 hedefi doğrulandı. Karttaki 2.1.5543/2 P313 kontrolü karşılaştırma olarak kaldı. P8 veri makbuzu (yerel kayıt) 2.1 belgesini TRAIN olarak gösteriyor. İlk kaynaktan (yerel kayıt) ad içi sözcükler, bağlantılar ve karşılaştırmalar dahil 72 satırın alanları denetlendi. P8 okuyucusunun (yerel kayıt) kullandığı seçim alanı ve tekilleştirilen aday kümesi P15 ile karşılaştırıldı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda Türkçe küçük harf, NFC ve iki kesme türü eşlenerek izleyici başlangıcı tarandı. 54 konumun 48’i aynı teknik belgede. Hedefler önceki iki sözcüğü Kapanma Olayı veya önceki sözcüğü Olay olan konumlarla doğrulandı. Her hedefin iki yanından ikişer kayıt ve 2.1.5510–2.1.5548 aralığı tekilleştirilerek saklandı. Sözcük ve karakter indisleri sıfır tabanlı. Unicode aralıklarında bitiş hariç. HTML vurguları UTF-16 birimleriyle denetlendi.
3. Araç adlarının geçtiği cümlelerde bağlantı olarak 137 ayrı konum seçildi. Aynı belgedeki “kullanma”, “girmesi”, “uyaracağını”, “kaydetmesi”, “etkinleştirildiğinde”, “etkinleştirildiği” örnekleri ve diğer İzleyicisi adları eklendi. Bu kümeler örtüşüyor. Tekilleştirilmiş 268 adresin P23 (yerel kayıt) ile kesişimi yok. P299 (yerel kayıt) ve P313 (yerel kayıt) makbuzla doğrulandı. Eski okumalar yeniden sayılmadı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kuralı](../early/P021/grammar_p21.py) doğrultusunda 35 yazılışın 34’ü P11 önbelleğinden alındı. “Uyaracağını” için P21 değişiklik dosyasının 3700. satırı kullanıldı. Üst önbelleğin 55705. satırındaki dört yolun anahtar ve parçalarıyla eşleşti. [P11](../early/P011/candidates_p11.py) ve [P21](../early/P021/surface_candidates_p21.py) özel ad kökünü ve kesme yerini denetliyor. [Tür denetimi](../early/P011/typed_candidates_p11.py) sonunda kaydedilen yollar sözlük kimlikleriyle eşleştirildi. Kesme bir yerleşim parçası. Fiziksel yollar ile tekilleştirilmiş anahtar sayısı farklı olabilir.
7. [P11](../early/P011/morphology_p11.py) ile [P12](../early/P012/morphology_p12.py) kaynak yolları ve eşleme listesi (yerel kayıt) okundu. İzle, izleyici ve kapanma için ayrı şablon yok. Boşluk kaydı (yerel kayıt) ve üstveri hazırlığı (yerel kayıt) aday ve etiket ayrımında kullanıldı. “Girmesi” ve “kaydetmesi” için tek önbellek yolu tam sıklık anahtarıyla karşılaştırıldı. Kayıtlı model seçimi varsayılmadı.
8. İzleyici ile başlayan iç (yerel kayıt) bir, CALIB (yerel kayıt) bir, DEV (yerel kayıt) iki, BOUN TRAIN (yerel kayıt) beş ve IMST TRAIN (yerel kayıt) bir örnek bulundu. UD parçaları birleştirilmedi. Hedef yazılışla küçük harf eşleşmesi BOUN 7821. satırda “izleyicisi”. Cümlede bir siyasi partinin izleyicisi anlatılıyor. Bu kaydı teknik araç adı örneği saymadık. Kapalı TEST açılmadı.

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
