# P122 — Morfolojik öğretmen ile küçük nedensel dil modeli

P119 yalnız eğitimde yardımcı morfoloji hedefleri üretti. Bütün kollar aynı Türkçe BPE girdisini ve aynı dil modeli çekirdeğini kullandı. Değerlendirmede TürkTokenizer ve yardımcı başlık çalışmadı.

Bu deney doğrudan hibrit tokenizer, QA veya insan morfoloji doğruluğu karşılaştırması değildir. Küçük model mekanizma pilotudur.

Ön kayıtlı mekanizma eşiği: False. Genel BPE üstünlüğü ve 12B/27B eşdeğerliği gösterilmedi.

## Yeni dış değerlendirme

{"documents": 271, "title_groups": 72, "content_bytes": 168980, "content_tokens": 40750, "minimum_group_count": 30, "minimum_group_gate_passed": true, "metric": "total content token NLL / ln(2) / exact original UTF-8 bytes; EOS excluded", "context": "Independent paragraphs, contiguous nonoverlap 256-target windows with last previous token as first input; context resets at windows."}

## Sonuçlar

| Kol | Ortalama bit/bayt ↓ | Sonraki BPE tokenı top-1 | Ortalama eğitim sn |
|---|---:|---:|---:|
| plain | 2.915448 | 5.410% | 117.7 |
| morph | 2.902633 | 5.411% | 117.4 |
| surface | 2.904400 | 5.393% | 116.8 |
| shuffle | 2.914153 | 5.404% | 117.3 |

## Eşlenmiş karşılaştırmalar

Pozitif değer morfoloji lehine hata azalmasıdır. Başlık kümeleriyle bootstrap; %98,333 aralıklar üç sabit eğitim tohumuna koşulludur.

- morph_vs_plain: 0.4396%; aralık [0.3692%, 0.5188%]; üç tohum da olumlu=True; eşik=False.
- morph_vs_surface: 0.0608%; aralık [-0.0011%, 0.1242%]; üç tohum da olumlu=False; eşik=False.
- morph_vs_shuffle: 0.3953%; aralık [0.3196%, 0.4502%]; üç tohum da olumlu=True; eşik=False.

## Maliyet ve doğrulama

Öğretmen etiket üretimi 204.97 saniye. 12090 TRAIN metni, 122459 kabul edilen sözcük, 90 yardımcı etiket.
Parametreler: {"total": 7017498, "core": 7000128, "auxiliary": 17370, "tied_embedding": true}. Plain kolun yardımcı başlığı ayrılmış fakat eğitilmeyen kapasitedir. Eşit örnek/adım, eşit toplam FLOP anlamına gelmez.
Kayıpsız BPE, hedef-token sayımı, nedensellik, etiketlerin girdiden ayrılması, ağırlık/örnek sırası eşitliği ve model/veri hash denetimleri PASS. Bu P122 koşusunda kapalı iç TEST açılmadı; P121 hazırlığındaki yanlış ham metin erişimi INVALIDATED.json ile kayıtlıdır.

## Sınırlar

- Tiny TRAIN corpus and model; no general Turkish understanding or SLM-scale claim.
- Known-data overlap audit cannot prove no influence through lexicon or unavailable provenance.
- TQuAD science-history domain only, public external development data consumed once in this pilot.
- Auxiliary labels are P119 pseudo-labels, not gold; auxiliary agreement is not quality outcome.
- Training steps/examples/core capacity matched, not total training FLOPs; timings and teacher cost explicit.
- Overlap audit has only the pre-isolated inner TrMor TRAIN subset, not all teacher-training documents. P121 mistakenly read the mixed source; that preparation was invalidated.
