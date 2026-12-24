# TürkTokenizer — P21 kararlı sürüm

Güncel seçilen sürüm **S06E-P21-Stable-v1.0.0**. Kullanıcı kararıyla P21 sabitlendi; A1 aday motorunun optimizasyon döngüsü kapandı. Yeni geliştirme A2 güven kapısı ve A3 bağlamsal seçici üzerinde yapılacak.

```python
from turktokenizer import load_selected

tokenizer = load_selected()
text = "Çocuklar sessizce geldiler."
result = tokenizer.analyze_sentence(text)
assert tokenizer.decode(result["input_ids"]) == text
```

Proje kökünde Python 3.11 ile:

```powershell
python -X utf8 turktokenizer.py "Çocuklar sessizce geldiler."
python -X utf8 turktokenizer.py --file metin.txt
```

Bu giriş noktası seçili sürüm kaydını ve kilitli kaynak/model/sözlük/BPE dosyalarının SHA-256 özetlerini doğrular. Bir dosya değişmişse yüklemeyi durdurur. Mevcut yerel bağımlılık düzenini kullanır; bu çalışma bağımsız bir pip paketi yayımlamadı.

`releases/selected.json` güncel seçimi, `releases/p21-stable/lock.json` sabit dosyaları, `releases/p21-stable/validation.json` doğrulama sonucunu içerir. Eski `s06e_p6.load_selected` ve sürüm numaralı girişler tarihsel deneylerin yeniden üretimi içindir. Eski `README.md` önceki deney makbuzlarında özetlendiğinden korunmuştur; güncel kullanım bu dosyadadır.

Kararlılık, ölçülmüş davranışın sabitlenmesidir. Aynı geliştirme referansında 23.478 sözcüğün 19.293'ü doğru tam morfolojik yolla kabul ediliyor (%82,17); 174 kabul referansla uyuşmuyor, 3 kabulün referansı belirsiz. Bu, bağımsız insan değerlendirmesi veya hatasızlık garantisi değildir.

Yeni katmanların çalışan başlangıcı:

```python
from a23.runtime import Tokenizer

experiment = Tokenizer()  # Başlangıç A2/A3 bileşenleri P21 ile aynı çıktıyı verir.
```

Yeni A3 `Scorer` sözleşmesiyle yalnız mevcut adayları puanlar. Yeni A2 `BoundGate` ile o A3 modeline bağlanır. Deney bileşenleri kararlı sürümün seçimini değiştirmez.

Ayrıntılar: [P24 sonuç ve geliştirme planı](../P024/S06E-P24-P21-Kararli-Surum-ve-A2-A3-Gecisi.md), devam noktası (yerel kayıt), katman protokolü (yerel kayıt).
