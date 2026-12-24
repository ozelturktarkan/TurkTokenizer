# P150 — Başlık düzeltmesi ve tam yol denetimi

**Deney tamamlandı; kararlı seçim P21. Otomatik terfi yok.**

## Ölçüm değişikliği

P149 kayıtları eski ve yeni eşleştirmeyle tekrar okundu. Bu ölçüm değişikliği model başarısı değildir. Tam kök, kök türü, sıralı ek/türetim olayları ve son tür eşleşir. ADJ/PROPN karşılaştırması yalnız aynı köklü eksiz sözlük türü çifti için açık istisnadır.

```json
{
  "cases": 28,
  "cases_with_extra_partial_matches": 7,
  "extra_partial_candidate_paths": 29,
  "cases_with_unavailable_exact_expectation": 0
}
```

## Aynı doğal DEV referansıyla karşılaştırma

| Ölçüm | P21 | P150 |
|---|---:|---:|
| selected_correct | 21073 | 21073 |
| accepted_correct | 19295 | 19293 |
| accepted_mismatch | 174 | 173 |
| accepted_unknown | 3 | 3 |
| accepted | 19472 | 19469 |

Payda: 23119 çalışma birimi. Eski yarı otomatik etiketler değişmedi; bunlar bağımsız test sonucu değildir.

## Ayrı tam yol tanıları

```json
{
  "cases": 36,
  "usable_clear_cases": 29,
  "selection_gains": 2,
  "selection_regressions": 2,
  "cases_with_exact_reading_gap": 0
}
```

36 ajan taslağı eğitimde veya eşik seçiminde kullanılmadı. Eksik aday ve belirsiz/şema kayıtları ayrı tutuldu. Regresyonlar diagnostics.json ve comparison.json içinde saklandı.

## Kalibrasyon desteği

Aynı 24 fit/17 eşik belgesinde yeni A2 fit edildi. Eşik: 0.8816065475185488. Değişmiş puan desteği: {'fit_score_changed': 1, 'threshold_score_changed': 1}. Az/sıfır destek yeni düzeltmenin güveninin gösterildiği anlamına gelmez.

Adaylar/ID’ler, fiziksel kök/ek yolu ve ham metin değişmedi. Yalnız başlık içindeki eksiz ADJ/PROPN çiftinin puanları, başlık harf özelliklerinin nötrleştirildiği ikinci skorla 0,5 oranında karıştırıldı. Başka aday kazanacaksa değişiklik iptal edildi. P147/P148 değişiklikleri birleştirilmedi. Kapalı TEST ve 84 metin kullanılmadı.

SONUC.md ve receipt.json hazır. Kullanıcı sonucu bildirdiğinde dosyalardan inceleme yapılabilir; koşuyu yeniden çalıştırmak gerekmez.