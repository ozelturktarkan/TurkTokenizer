# P312 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P311](../p311_yoneticisi_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | İki hedef ve dört kontrol için P8 satır numaraları, seçimler ve adaylar. |
| Tarama (yerel kayıt) | İki hedef, 18 aile kaydı ve örtüşen karşılaştırma kümeleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 110 TRAIN adresi, P15 etiketleri, mevcut P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 37 cümle, iki ana karar, ilgi eklerinin bağlandığı sözcükler ve ad sınırları. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 20 yazılış, 105 kayıtlı yolun parçaları, kök kimlikleri ve kural satırları. |
| Hizalama taraması (yerel kayıt) ve kök karşılaştırması (yerel kayıt) | Okuyucu ailesi için iç, CALIB, DEV, BOUN ve IMST TRAIN kayıtları. Kesmesiz 15 TRAIN konumundaki yol çiftleri. |
| [Kartlar](desenler.json) | D280–D289 ile adresleri. |

## Yöntem

1. [P311 makbuzu](../p311_yoneticisi_archive/receipt.json) ve D279’daki iki adres doğrulandı. P8 veri makbuzunda (yerel kayıt) 2.1 belgesi TRAIN’e ait. İlk kaynağın (yerel kayıt) 192935 ve 193859. satırlarıyla dört kontrol satırının alanları denetlendi. P8 okuyucusunun (yerel kayıt) seçim için kullandığı ikinci alan ve tekilleştirilmiş aday kümesi P15 ile karşılaştırıldı. Aday sırası tercih sırası sayılmadı.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda Türkçe küçük harf, NFC ve iki kesme türü eşlenerek okuyucu başlangıcı arandı. 18 konumun üçünde önceki sözcük Ekran. Bunlardan ikisi hedef yazılış. İki hedefin iki yanından aynı belgedeki beşer TRAIN satırı ve tüm aile cümleleri saklandı. Ortak satırlar tekilleştirildi. Sözcük ve karakter indisleri sıfır tabanlı. Unicode aralıklarında bitiş hariç. HTML vurguları UTF-16 birimleriyle doğrulandı.
3. TRAIN genelinde okumasını ve kullandığı biçimleri ile kaynak etiketinde +Agt+, +Prop+, +P3sg+ bulunan ve etiketi +Gen ile biten kesmeli sözcükler tarandı. 2.1 belgesinde görüntüleyici ile başlayan 27 konum eklendi. Dört cümlede ilişkili sözcükler de saklandı. Kümeler örtüşüyor. Tekilleştirilmiş 110 adresin P23 (yerel kayıt) ile kesişimi yok. Cümle içi bağlantılar ajan yorumudur.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. P21 yükleyicisi (yerel kayıt) ve [kural](../early/P021/grammar_p21.py) üzerinden doğrulanan 20 yazılışın hiçbiri değişiklik listesinde yok. [P11](../early/P011/candidates_p11.py) ve [P21](../early/P021/surface_candidates_p21.py) kaynaklarında özel ad kökü ve kesmenin yeri ayrıca denetleniyor. [Tür denetimi](../early/P011/typed_candidates_p11.py) son adayları süzüyor. Başlangıçtaki analizlerin sayısı ve sonuçtaki yollar kayıtlı. Başlangıçtaki tüm izler saklanmadığından elenen her yol için özel bir açıklama çıkarılmadı. Fiziksel adayların kök ve ek yüzeyleri sözlük kimliklerinden doğrulandı. LAYOUT parçasındaki kesme için ayrı bir kök veya ek kimliği atanmadı.
7. [P11 kök ve tür işleme](../early/P011/morphology_p11.py), [P12 kaynak yolu](../early/P012/morphology_p12.py) ve eşleme listesi (yerel kayıt) incelendi. Listede oku ve okuyucu için şablon yok. S04 sözlüğündeki (yerel kayıt) 113. satır iki ayrı özel ad okumasına temel oluyor. Boşluk sınıfları (yerel kayıt) ve eğitim üstverisi (yerel kayıt) için ilgili kod satırları aday kanıtında. Tek yollu kontrollerde sözcüğe ait tam sıklık anahtarıyla eşleşme aranıyor. Konuma ait olmayan kayıtlar model seçimi sayılmadı.
8. Kesmesiz 15 örnekte mevcut hedef anahtarındaki oku/VERB ve ilk V_AGENT olayından sonraki olaylar okuyucu/NOUN yoluyla karşılaştırıldı. Son tür, köklerden sonraki yüzey ve dış ek kimlikleri denetlendi. Yedi konumda ek dizisi boş. İki kesmeli hedefte fiziksel kaynak yolu bulunmadığından bu karşılaştırma onlara uygulanmadı.
9. Okuyucu başlangıcına sahip iç (yerel kayıt) bir, CALIB (yerel kayıt) üç, DEV (yerel kayıt) iki, BOUN TRAIN (yerel kayıt) iki ve IMST TRAIN (yerel kayıt) iki konum bulundu. UD satırları birleştirilmedi. Hedef yazılış için tam eşleşme yok. BOUN 20201 ve 61792. satırlarda lemma ile DerivedFrom alanları birlikte incelendi. UD hâl etiketleri aktarılmadı. Kümeler bağımsız başarı ölçümü olarak kullanılmadı. Kapalı TEST açılmadı.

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
