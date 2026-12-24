# P148 — 20 örneğin incelemesi ve küçük A3 düzeltmesi

Tamamlanmış çalışma: [sonuç](SONUC.md), [20 örneğin gerekçeli incelemesi](INCELEME.md), ayrı ajan inceleme kayıtları (yerel kayıt).

P21 kararlı giriş değişmez. Deney sürümünü açıkça yüklemek için proje kökünden:

```python
from a23.model_p148 import tokenizer

model = tokenizer()
result = model.analyze_sentence('Vergi dairesi denetimiyle ilgili olay bu ...')
bu = next(span for span in result['spans'] if span['raw'] == 'bu')
print(bu['proposal']['path']['key'])  # Mevcut PRON adayı
print(bu['route'])                   # BPE: yeni A2 henüz kabul etmiyor
assert model.decode(result['input_ids']) == result['raw']
```

`LATEST_COMPLETE.txt` doğrulanmış son koşuyu gösterir. Başka bir tamamlanmış koşu `tokenizer(path=...)` ile açıkça yüklenebilir. A3 kaynak özeti, A1 sözleşmesi ve A2 bağımlılıkları doğrulanır; eski P21 A2'si yeni A3'e bağlanamaz. Yeni kapı CALIB üzerinde yeniden fit edildi; etiketler değişmedi. P147 vetosu ile birleştirilmedi.

Koşu zaten tamamlandı ve 43,84 saniye sürdü; yeniden eğitim/denetim gerekmiyor. Tekrar üretmek gerekirse **bu klasördeki** `BASLAT.cmd` kullanılabilir. Proje kökündeki eski `BASLAT.cmd`, önceki P147 deneyine aittir ve makbuzu korumak için değiştirilmedi. P148 başlatıcısı internet/API/GPU kullanmadan önbelleği okur, küçük A2 fit işlemini yapar ve yeni bir koşu dizinine yazar. `status.json`, `run.log`, `SONUC.md`, `comparison.json` ve `receipt.json` oluşur. Hata kodu ve günlük korunur; eski koşu üzerine yazılmaz.

Yalnız raporu yeniden oluşturmak için:

```powershell
& 'C:\Program Files\Python311\python.exe' -B -X utf8 experiments\p148_selector\render_report.py
```

Bu deney aynı DEV'de görülen bir hatadan tasarlandı. Genel dil başarısı veya bağımsız test iddiası yok. CALIB'de puanı gerçekten değişen örnek bulunmadığından yeni düzeltmenin kabul güveni için doğrudan kalibrasyon desteği eksik. Doğru morfolojik kabul artmadı; yanlış referans kabulü bir azaldı, bir birim daha BPE'ye gitti. Kalan dört seçici hatası adayı henüz çözülmedi; yalnız örnek cümleleri ezberleyen düzeltme tablosu oluşturulmadı.
