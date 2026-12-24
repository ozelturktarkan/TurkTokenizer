## TürkTokenizer P571 · Windows x64 için ön sürüm

**Çevrimdışı kurulum için aşağıdaki Assets bölümünden `TurkTokenizer-P571-0.2.0rc1-win64.zip` dosyasını indirin.** GitHub'ın otomatik oluşturduğu Source code arşivleri, etiketin işaret ettiği depo içeriğini taşır. Kurulum dosyaları, motor ve bağımlılıklar ayrıca yüklenen P571 ZIP'inde bulunur.

### Kurulum

1. Windows x64 üzerinde CPython 3.11 x64, `venv` ve `ensurepip` gerekir.
2. ZIP'i indirin. PowerShell'de `Get-FileHash .\TurkTokenizer-P571-0.2.0rc1-win64.zip -Algorithm SHA256` çıktısını aşağıdaki özetle veya ekli `.sha256` dosyasıyla karşılaştırın.
3. Arşivi kısa ve boş bir dizine çıkarın. `KUR.cmd` yeni bir `.venv` oluşturur ve yerel wheel dosyalarını kurar. Aynı dizinde aşağıdaki örneği çalıştırın.

```powershell
.\.venv\Scripts\python.exe -I -X utf8 -m turktokenizer_p571 "İzmir’deki öğrenciler geldi."
```

### Python kullanımı

```python
from turktokenizer_p571 import load

motor = load()
metin = "Çocuklar sessizce geldiler."
sonuc = motor.analyze_sentence(metin)
assert motor.decode(sonuc["input_ids"]) == metin
print(sonuc["input_ids"])
```

### Kapsam ve doğrulama

- P571, P185 seçicisine P564–P568 kabul kurallarını ve iki yardımcı A3–A2 çiftinin kararlarını ekler. Kararlı P21 seçimi, 345.127 kimlik ve BPE korunur.
- P572 temiz kurulumunda CPython 3.11.9, NumPy 1.26.4 ve SciPy 1.14.1 kullanıldı. On API denetimi geçti. Paket, 1.985 DEV ve 512 P225 cümlesinde P571'in 99.685 tokenini ve karar izlerini birebir üretti.
- 28.450 referans konumunda P185'e göre 46 ek doğru kabul ve 27 daha az yanlış kabul kaydedildi. Önceki doğru kabuller korundu. P571'de 22.021 doğru kabul ve 388 yanlış kabul bulunuyor. Bu sayılar geliştirme sırasında tekrar kullanılan regresyon verisine aittir. Bağımsız test başarımı ölçülmedi.

Kaynak ve lisans bildirimlerini ZIP'in `bildirimler` dizininde bulabilirsiniz. Arşivde motorun çalışması için gerekli model ağırlıkları, destek tabloları ve P21 kilidine bağlı geçmiş kayıtlar yer alır.

**ZIP SHA-256**  
`de2ff9d0adc768ae1b360547fa0257e3b207506d9d4246e1cee0bbdc8299c009`
