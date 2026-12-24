# P62 — P21 için kurulabilir optimize paket adayı

Sonuç: **KABUL**. Yerel paket adayı `0.1.0b2`.
P59/P60/P61 dosyaları byte düzeyinde korunarak pakete alındı. Seçilen P61 dosyası
`optimized_p61_load.py`; reddedilen yükleme sonrası varyant paketlenmedi.

## Kullanım

`packaging/p21_candidate_p62/dist/TurkTokenizer-P21-P62-Windows-Python311.zip`
arşivini ayrı bir klasöre çıkarıp `Kur.cmd`, ardından `Ornek.cmd` çalıştırın.
Windows x64 / CPython 3.11 gerekir; NumPy 1.26.4 arşivde bulunur.

```python
from turktokenizer import load_selected
with load_selected(runtime="optimized") as tokenizer:
    text = "Çocuklar evlerimizden çıktılar."
    ids = tokenizer.encode(text)
    assert tokenizer.decode(ids) == text
```

Parametresiz `load_selected()` önceki çalışma biçimidir. `runtime="reference"`
ile açıkça seçilebilir. CLI'de `--runtime optimized` kullanın. Aynı tokenizer'ı
çok sayıda metin için yeniden kullanın. Çalışma biçimi ve anlık önbellek
sayaçları `info()` içindedir; analiz sonucunun P21 şeması değişmez.

## Ölçüm

Aynı kurulumda, sıra değiştirilerek üçer taze süreç. Ortanca değerler.
İlk geçiş 14 metin, tekrar 28 çağrı. Süreler **kurulu Python API ve JSON süreç
aktarımı dahil**; çözümleme kontrolü zamanlanan `encode` çağrısının dışında.
Bellek Windows venv başlatıcısının altındaki gerçek çalışma sürecinden ölçüldü;
uygulama süreci ayrıca kaydedildi. Profil, izleme ve zorunlu GC kullanılmadı.

| Ölçüm | Önceki P21 | Optimize paket | Değişim |
|---|---:|---:|---:|
| İlk yükleme, saniye | 8.283 | 9.402 | +13.52% |
| İlk 14 metin, saniye | 51.410 | 29.679 | -42.27% |
| Tekrar 28 çağrı, saniye | 3.240 | 1.913 | -40.94% |
| Yükleme sonrası çalışma süreci, MiB | 533.25 | 403.64 | -24.31% |
| Son çalışma süreci RAM, MiB | 566.93 | 435.37 | -23.21% |
| En yüksek çalışma süreci RAM, MiB | 570.87 | 435.37 | -23.74% |
| Son özel ayrılan bellek, MiB | 557.22 | 426.30 | -23.50% |
| Son uygulama süreci RAM, MiB | 19.39 | 19.46 | +0.40% |

Önceden kayıtlı kabul ölçütleri: bütün eşitlik kontrolleri; ilk/tekrar sürelerinde
en az %20 azalma; son çalışma süreci RAM'inde en az %10 azalma; yüklemede en
fazla %30 gerileme. Sonuçlar `results_architecture_p62/summary.json` içindedir.
Önceki P61 ölçümlerinin yerine geçmez: burada P21 referansı, kurulu API, V:
dosya sistemi ve doğal GC davranışı kullanılır. İki profil kendi aralarında
aynı koşullardadır. Üç tekrar genel donanım başarımı veya sınırsız metinde RAM
üst sınırı kanıtı değildir.

## Doğrulama

- Kurulu iç çalışma motorunda 2.084 geliştirme/regresyon metni ve 67.594 aday çağrısı: tam sonuç, aday sırası,
  tüm A3 puanları, A2 yönlendirmesi, ID ve UTF-8 dönüşü P21 referansıyla birebir.
  Float değerleri hexadecimal; tolerans sıfır. Yeni bağımsız doğruluk iddiası yok.
- 345.127 sözlük kaydı, lookup sırası, bütün yüzeyler ve metadata eşit;
  345.119 geçerli byte ID'sinin çözülmesi eşit; 256 byte değeri kayıpsız.
- Her iki profilin kurulu API'si P31'in 15 tam çıktısını koruyor. Eşzamanlı
  çağrılar, dönüş nesnesini değiştirme, hatalı ID ve süreç kapanışı kontrol edildi.
- CLI, UTF-8 BOM/CRLF, varsayılan referans seçimi ve çevrimdışı örnek geçti.
  `pip check` bağımlılık sorunu bulmadı.
  Bir P21 dosyası ile üç optimizasyon dosyasına yapılan bozulma denemeleri
  reddedildi; yalnız deneme kurulumundaki dosyalar değiştirildi ve geri kondu.
- Model süreçlerinde kaynak projeye ve ağa erişim engellenerek çalıştırıldı.
  Wheel içindeki 182 kurulu dosya birebir doğrulandı.
- 166 kilitli P21 dosyası, önceki paketten 1830 kayıt ve P61 makbuzundaki
  95 dosya değişmemiş durumda. Kapalı TEST, eğitim ve yeni etiket kullanılmadı.

## Kurulum ortamı ve teslim

C: diskinde yer kalmadığı için iki kurulum denemesi `ENOSPC` ile durdu.
Yalnız yeni adayın gereksiz arşiv klasörü ve yarım sanal ortamı silindi;
yeni aday klasörüne NTFS sıkıştırması uygulandı. Eski sürümlere dokunulmadı.
Arşiv değişmeden `V:\TurkTokenizer-P62-Dogrulama-20260911` klasöründe taze ortamda çevrimdışı kuruldu.
Başarılı kurulum günlüğü ve önceki hata nedeni ayrıca kayıtlıdır.
Kısıtlı ortam V: sanal ortamının Python başlatıcısını çalıştıramadı; ilk ölçüm
betiği başlamadan durdu. Aynı kurulum için incelenmiş çalıştırma erişimiyle iki
profil de çalıştırıldı. İlk hata günlüğü ve ortam eki korundu; paket dosyaları
ve ölçüm kabul ölçütleri değişmedi.

ZIP: 26565108 byte, SHA-256 `8f28d1ea6a58e1b78dd63842d330710b071a7c00f673bb406669d98587e062c1`.
Wheel: SHA-256 `4ed6a997ff2d470c531e73c75a9f5ebbbecb478a0b12135fe810afa32220e7cf`.
P54 paketi, genel seçili sürüm ve P21 kilidi korunur. Paket PyPI'ye yayımlanmadı.

Bu adım paketlemeyi tamamlar. Sonraki kullanım denemesinde aynı süreçte uzun
akışın gecikme/RAM eğrisini izlemek yararlıdır; morfolojik doğruluk veya yeni
eğitim hedefleri bu paket adayının kapsamı değildir.
