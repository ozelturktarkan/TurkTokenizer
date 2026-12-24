# TürkTokenizer P21 — kurulabilir beta hazır

Windows/Python 3.11 çevrimdışı kurulum ZIP'i (yerel kayıt)

ZIP'i çıkarıp `Kur.cmd`, ardından `Ornek.cmd` dosyasını çalıştırın. Python 3.11 x64 gereklidir. NumPy 1.26.4 dahil iki wheel dosyası ZIP'in içindedir; kurulum internet bağlantısı istemez. Bu bilgisayarda aynı kurulum komutu temiz bir sanal ortamda başarıyla çalıştırıldı.

Yalnız wheel isteyenler: turktokenizer-p21 0.1.0b1 (yerel kayıt).

```python
from turktokenizer import load_selected

with load_selected() as tokenizer:
    text = "Çocuklar sessizce geldiler."
    ids = tokenizer.encode(text)
    assert tokenizer.decode(ids) == text
    analysis = tokenizer.analyze_sentence(text)
```

Paketleme kaydı:

- Model sürümü **S06E-P21-Stable-v1.0.0**, paket sürümü **0.1.0b1**. Yeni model eğitilmedi.
- Kilitli 169 dosya /102.351.372 byte aynen taşındı. Bütün345.127 ID ve fiziksel yüzeyleri aynı.
- NumPy'ı gerçekten kurulu temiz ortamda15 eski kontrol metninin bütün çıktı JSON'ları eski P21 kontrolüyle birebir eşleşti;256 byte geri dönüşü geçti.
- Çalışma sürecinin araştırma ağacına ve ağa erişimi denetimde engellendi; paket buna rağmen çalıştı. `.deps-s06` dizini runtime bağımlılığı değildir.
- Python API, modül/console CLI, Unicode/BOM/CRLF, farklı çalışma dizini, eşzamanlı API çağrılarının sıralanması ve süreç kapanışı kontrol edildi.
- Kurulu kopyanın bir kilitli dosyası kontrollü olarak değiştirildiğinde yükleme reddedildi; dosya geri konduğunda yeniden çalıştı. Orijinal P21 dosyasına dokunulmadı.
- Standart `pip wheel` derlemesi de çalıştı ve doğrudan derlemeyle aynı SHA-256 değerini üretti.

Eski modüllerin uygulamanızın import alanına karışmaması için her tokenizer örneği kendine ait kalıcı bir çalışma süreci açar. Aynı örneği çok sayıda metinde tekrar kullanın. İlk yükleme bu makinedeki denetimli koşuda yaklaşık9 saniyeydi; bu bir genel hız garantisi değildir. Eğitim hattı performansı ayrıca ölçülmelidir.

## Kalite çalışmasının gerçek durumu

Kurulabilir beta tamamlandı; **84 metinlik bağımsız doğruluk değerlendirmesi tamamlanmadı**. AI okuması hâlâ8/84 belge ve778 sözcük;76 belgenin okuması, insan incelemeleri ve tam ID eşlemeleri açık. İnsan tarafından doğrulanmış yeni referans sayısı0. Bu paket için yeni %90+ başarım iddiası yok.

Bu çalışmada pilot eşlemesindeki iki açık karar çözüldü: `mı` kanonik `mi` soru köküyle, `onun` ise `o / nun` fiziksel kaydıyla eşlendi.33 sözcüğün32'si için sözlük yolu önerisi var; `scratch` önerilen kök/tür/yüzey biçimiyle sözlükte bulunmuyor. Bunlar aday motoru çalıştırılmadan oluşturulmuş öneriler; insan gold veya yeni model başarımı değil.

79 kök parçası uyuşmazlığı da ayrıldı:55 önerilen kök tabloda yok,21'inde kök var ama önerilen tür yok,3'ünde literal yüzey eşleşmiyor. Referanslar ID bulmak uğruna değiştirilmedi. `results_architecture_p54/root-review-worklist.json` gerekçeli çalışma listesidir; A1 yokluğu veya BPE zorunluluğu sonucu değildir.

Paketin kaynak kodu ve tekrar üretim araçları `packaging/p21_beta` altında. Önce `stage.py`, sonra `python -m pip wheel . --no-deps --no-build-isolation` kullanılabilir. Kilitli kaynakları yeniden yazmaz. Bu tur dışarıya yayın veya mesaj gönderilmedi.
