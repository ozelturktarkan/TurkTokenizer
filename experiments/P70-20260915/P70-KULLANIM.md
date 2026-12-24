# P70 deney adayını aynı bütçeyle kullanma

P70 bağımsız dağıtım paketi değildir; mevcut C: kaynaklarını ve V: üzerindeki doğrulanmış tablo dosyasını kullanır. Kararlı genel giriş P21 olarak kalır.

Ölçülen P70 bütçesi açıkça verilmelidir. Parametresiz yükleme farklı, daha büyük önbellek bütçeleri kullanır.

```python
import sys
sys.dont_write_bytecode = True
sys.path[:0] = [
    r"C:/TurkTokenizer",
    r"V:\TurkTokenizer\Deneyler\P70-20260915\scripts",
]
from optimized_p70 import load, CacheLimits, FeatureCacheLimits

with load(
    limits=CacheLimits(entries=128, candidate_bytes=262144, raw_bytes=65536),
    feature_limits=FeatureCacheLimits(identity=128, descriptors=128, hash_feature=0),
) as tokenizer:
    text = "Çocuklar evlerimizden çıktılar."
    result = tokenizer.analyze_sentence(text)
    assert tokenizer.decode(result["input_ids"]) == text
    print(result["input_ids"])
```

Deneyde Python 3.11.9 ve donmuş kaynakların yüklediği NumPy 1.26.4 kullanıldı. Betiği -B ile çalıştır; yeni günlük/geçici çıktıları V: üzerinde tut.

P70-BELLEK-RAPORU.md içindeki değerler belirtilen ölçüm iş yüküne aittir. 10 MiB toplam RAM hedefine ulaşıldığı iddia edilmez.

