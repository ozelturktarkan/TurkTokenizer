# P262 · -IncA sonrasında yönelme neden üretilemiyor?

15 Aralık 2026 · [Sonuç](SONUC.md) · Kayıtlar (yerel kayıt) · Fiziksel adaylar (yerel kayıt)

**Yapısal engel fiil kökünden sonra oluşuyor.** P21’de -IncA bir zarf-fiil oluşturup aramayı o dalda bitiriyor. Hedef sözcükte ise -ya veya -ye hâlâ okunmamış durumda. Kodun bu yola izin vermediğini sabit kaynaklar gösteriyor. İnceleme, arşiv kayıtlarına ve kod okumasına dayanıyor. Canlı aramanın hangi düğümleri gerçekten ziyaret ettiğine ilişkin çalışma zamanı izi alınmadı.

## 1. Kaynak ve fiziksel yüzey

| P260 | Cümle / birim | Kök kaydı | Kaynağın gerektirdiği fiziksel parçalar | Yerli analiz | Kanonik aday |
|---|---|---|---|---:|---:|
| 23 | 1.18.31 / 14 | ZL:8638 | getir + ince + ye | 0 | 0 |
| 639 | 3.308.18 / 6 | ZL:8638 | getir + ince + ye | 0 | 0 |
| 767 | 3.363.14 / 32 | ZL:20555 | sarar + ınca + ya | 0 | 0 |

Üçünün de araması tamamlanmış. P260 sözlük tanıkları (yerel kayıt) doğru fiil kökünün bulunup ilk girişe izin verildiğini gösteriyor. P21 güncelleme arşivinde iki ham yazılışın da yerli analiz sayısı sıfır. Kayıp adayların A3 tarafından puanlanmasına sıra gelmiyor.

Kaynak zinciri **VERB → CONV_INCA / ADV → ZERO_NOUN / NOUN → CASE_DAT**. Sıfırla adlaşma, kaynak gösterimindeki tür değişimidir. Ham metinde bu adıma karşılık gelen ek harf yok. Bu yüzden fiziksel olarak “getir + ince + ye” beklenir. Kaynaktaki son tür NOUN, bütün öbeğin cümledeki zaman işleviyle karıştırılmamalı.

## 2. Kilitli kurallardan çıkarılabilen sonuç

| Aşama | Kayıt ve kural | Bu örneklerdeki sonuç |
|---|---|---|
| Ek envanteri | [S05 kayıtları](../../registry/s05-v0.3.1.json) içinde flE0063 “ince”, flE0062 “ınca”, hlE0016 “ye” ve hlE0015 “ya” var. | Kaynak zincirinin görünen ek parçaları ayrı ayrı kayıtlı. “Getirince” fiil yolu da arşivde flE0063 ile doğrulanıyor. |
| Zarf-fiil geçişi | R5 motoru (yerel kayıt) 233–241. satırlarda flE sınıfındaki CONV_ geçişini ADV ve END durumuna götürüyor. [R1](../early/shared/r1_analyzer.py) 18–35. satırlarda özellikleri aktarırken bu durumu koruyor. | “getirince” veya “sararınca” oluşturulsa bile bu dalda izleyen yönelme ekine geçiş kalmıyor. |
| Tam yüzey koşulu | [Arama](../early/P011/surface_search_p11.py) 29. satırda yalnız hedefle tam aynı yüzeyi kabul ediyor. Devamlar 44. satırdan itibaren izin verilen sınıflardan geliyor. Motorun 79–91. satırlarında END boş liste döndürüyor. | “getirince” ile “getirinceye” farklı. Kalan iki harf tüketilemiyor. “sararınca” için de aynı engel var. |
| Yönelme koşulu | Motor (yerel kayıt) 15–16 ve 175–177. satırlarda ad çekimine izin verilen tür ve aşamaları belirliyor. ADV bunların içinde yok. | Yalnız END durumunu açmak yeterli olmaz. Uygun adlaşma geçişi de gerekir. |
| Kanonik yol | [Yol kurucu](../early/P021/projection_paths_p21.py) 27–28 ve 39–40, [tür denetimi](../early/P021/typed_candidates_p21.py) 61–70. satırlarda örtük ZERO_NOUN ekleme koşulunu ADJ ve NUM ile sınırlıyor. | Yeni bir sürümde fiziksel arama ile iki gösterim katmanı aynı geçişi tanımalı. Mevcut üç kayıtta ilk engel aramada. |
| Sonraki aşamalar | [Aday sağlayıcı](../early/P021/surface_candidates_p21.py) 110–152 ve [öneri zinciri](../early/P021/pipeline_p21.py) 10–16. | A1’de olmayan yol A3 veya A2 değişikliğiyle geri getirilemez. |

P21’in [birleşik gövde](../early/P021/surface_candidates_p21.py), [zaman sözcüğü](../early/P010/grammar_p10.py), [özel fiil ve ad durumları](../early/shared/r2_analyzer.py), [benzetme](../early/shared/analyzer_s05.py) ve [sıfat + CA](../early/P021/grammar_p21.py) eklemelerinde bu fiil zarfından yönelmeye izin veren bir devam bulunmuyor.

## 3. Projeye sabitlenmiş morfoloji kaynağındaki ayrım

TurkishMorphotactics.java (yerel kayıt) içinde bu iki zarf-fiil ayrı durumlara gidiyor.

- 2284 ve 2303. satırlarda **When** ile oluşan biçim advNounRoot_ST durumuna bağlanıyor. 1566–1584. satırlarda bu durum hem bitişe izin veriyor hem de avZero_S, avNounAfterAdvRoot_ST, avA3sg_S ve avPnon_S üzerinden +yA ile yönelmeye ulaşıyor. Bağlantı 404. satırda kuruluyor.
- 2291 ve 2301. satırlarda **WithoutHavingDoneSo** olağan advRoot_ST durumuna gidiyor. Bu kayıt, bütün zarflara veya bütün zarf-fiillere ad çekimini açmak için dayanak sağlamıyor.

Bunlar yerel kaynak dosyasındaki tanımlar. Java kodu çalıştırılmadı. P21’in yürüttüğü Python kuralları ayrıca incelendi.

## 4. Hata saklayabilen karşı örnekler

- **Getirince** için TRAIN 3.193.17 / 9’da getir fiili + CONV_INCA adayı var. Arşivde ayrıca getiri adına dayalı bir yol var. **Getirinceye** için aday yok. “Sararınca” için ayrı bir yalın biçim tanığına dayanılmadı.
- **Gelince** için 3.152.15 / 4’te seçili yol gel fiili + CONV_INCA. **Gelinceye** için TRAIN 2.1.3739 / 5 ve 3.362.29 / 15’te tek kanonik aday gelin NOUN + DERIV_SIMILAR_CA + ZERO_NOUN + CASE_DAT. Fiziksel iz gelin + ce + ye. “Muhallebi kıvamına gelinceye” bağlamında beklenen gel fiili yok. Yönelme ekinin kendisi kullanılabiliyor.
- **Bitinceye ve kahve içilinceye kadar** örneğinde ilk sözcüğün hemen sağında “ve” var. **Ölünceye dek** örneğinde sağdaki sözcük “dek”. Yalnız hemen ardından “kadar” gelmesini şart koşmak bu yolları dışarıda bırakır.
- **Düşünceye daldı** ve **inceden inceye** ad ve sıfat kaynaklı karşı örnekler. Son harflere bakarak her örneğe zarf-fiil atama. Bu biçimlerin arşivde bulunan yolları korunmalı.

## 5. İleride ayrı bir sürüm için sınanacak öneri

1. Yalın zarf-fiil bitişini koru. Yalnız gerçek CONV_INCA geçişinden sonra kaynağın tarif ettiği adlaşma ve yönelme dalını ayrıca dene. Bütün ADV türüne ad çekimi açma.
2. Kökün ses olaylarını, ünlü uyumunu ve kaynaştırma y’sini mevcut fiziksel parçalarla doğrula. Eklenmiş bir harf veya yeni bir sıfır ek kimliği varsayma. Tür denetimiyle kanonik yol üretimini birlikte karşılaştır.
3. Yeni adayın erişilebilirliğini, fiziksel kimliklerle kodlanmasını ve kayıpsız dönüşünü ayrı denetle. Önceden doğru olan yolların korunmasını ve ek yanlış adayları say. “Kadar”, “dek” ve bağlaçlı karşılıkları bağlam kanıtı olarak izle.
4. Bu belgeler geliştirme örneğidir. Öneri A1’i değiştirmeyi gerektireceği için P21’e uygulanmadı. Yeni sürümün getirisi veya yan etkisi henüz ölçülmedi.
