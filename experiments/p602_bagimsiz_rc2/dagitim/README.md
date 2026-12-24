# TürkTokenizer P601 · v0.2.0-rc.2

Bu arşiv, P601 motorunun Windows x64 ve CPython 3.11 için hazırlanmış yerel sürüm adayıdır. Python sürüm etiketi `0.2.0rc2`, içe aktarım adı `turktokenizer_p601`. Kararlı P21 seçimini değiştirmez. Tarkan Özel'in TürkTokenizer projesine aittir.

## Çevrimdışı kurulum

1. ZIP'in SHA-256 değerini paketten ayrı gelen `.sha256` kaydıyla karşılaştırın. Arşivi kısa ve boş bir dizine çıkarın.
2. Windows x64 için CPython 3.11'in venv ve ensurepip bileşenlerinin kurulu olması gerekir. `KUR.cmd` çalıştırın. Python başlatıcısı olmayan sistemlerde PATH üzerindeki Python 3.11 kullanılır. Alternatif olarak 3.11 çalıştırıcısıyla `python -I -B -X utf8 kur.py` komutunu kullanın.
3. Kurucu dosya özetlerini doğrular, dizinde yeni bir `.venv` oluşturur ve üç wheel dosyasını çevrimdışı kurar. Var olan ortamın üzerine yazmaz. Kurulumun ardından bu dizini taşımayın. Başka bir konum için arşivi yeniden çıkarın.

PowerShell veya Komut İstemi'nde arşivi çıkardığınız dizinde çalıştırın.

```bat
.\.venv\Scripts\python.exe -I -X utf8 -m turktokenizer_p601 "İzmir’deki öğrenciler geldi."
```

## Python

Aynı ortamda motoru bir kez yükleyin. Her çağrı bir cümleyi işler. Bir işlem içinde başka TürkTokenizer sürümleri yüklemeyin. Motorun eski modülleri genel adlar kullandığından ayrı sanal ortam önerilir.

```python
from turktokenizer_p601 import load

motor = load()
metin = "İzmir’deki öğrenciler geldi."
sonuc = motor.analyze_sentence(metin)
assert motor.decode(sonuc["input_ids"]) == metin
for parca in sonuc["spans"]:
    print(parca["raw"], parca["route"], parca["input_ids"])
```

`motor.encode(metin)` kimlik dizisini, `motor.decode(kimlikler)` özgün metni döndürür. Metin sınırları Python karakter konumlarıdır. MORPH yolu seçilmiş morfolojik çözümlemeyi, BPE yolu alt birimlere dönüşü gösterir.

## İçerik ve sınırlar

- `paket.json` çekirdek dosyalarının SHA-256 değerlerini ve sabit A1, A3, A2 kimliklerini içerir. `SHA256SUMS.txt` arşiv içi bütünlük kontrolü sağlar. Arşivin bütünlüğünü ayrıca dağıtılan özetle denetleyin.
- P21 kilidi, 345.127 kimlik ve BPE korunur. P571 kabul kararları P185 ve P561 A/B modelleri ile bunlara bağlı kapılardan gelir. P601, P597 geniş kolunun bağlam kurallarını mevcut adaylara uygular. Kuralın değiştirdiği çözümlemeye önceki güven puanı aktarılmaz. Bu kayıtlarda olasılık ile risk alanları boş olabilir.
- `analyze_sentence` sonucu motor sürümünü `P601-P597-genis` olarak bildirir. `production_selected` kapalıdır. Bu ön sürüm kararlı P21’in yerine seçilmemiştir.
- Çekirdek içinde tarihsel göreli yollar korunur. Bazı eski Python yardımcıları, inceleme kayıtları, türetilmiş sıklık ve tanıklık tabloları model kimlikleri için gereklidir. Proje klasörünün geri kalanı, veri kümesi indirmesi veya model eğitimi gerekmez.
- Bu aday bir regresyon çalışmasına dayanır. Yeni bağımsız test başarımı veya BPE karşısında genel bir üstünlük iddiası taşımaz.

## Kaynak bildirimleri

Özgün proje kodunun önceki yayındaki LICENSE, NOTICE ve yazar kayıtları ile üçüncü taraf bildirimleri `bildirimler/` altındadır. Bu bildirimlerde önceki sürümlerden bileşenler de yer alabilir. Bu sürümün kapsamı için `paket.json` dosyasını esas alın. NumPy ve SciPy bildirimleri kendi wheel dosyalarında korunur. Tarihsel veri ve model koşulları ayrıca değerlendirilmelidir. Paket tüm varlıklara tek bir lisans atamaz.
