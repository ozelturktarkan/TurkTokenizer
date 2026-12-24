# P571 · P185 ve P568 ortak motoru

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · Motor kimliği (yerel kayıt) · [Hazırlık kaydı](preparation.json) · [P568 incelemesi](../p568_ikileme_ve_ozel_ad/KOSU-INCELEMESI.md)

## Çalıştırma

Kullanıcı `BASLAT.cmd` dosyasına çift tıklar. Çalışma yerel CPU üzerindedir. Önce motor ve kaynak kimlikleri, ardından kapı ve metin denetimleri yapılır. Motor 1.985 DEV ve 512 P225 metnini yeniden çözümler. Eğitim, kalibrasyon, eşik araması, kapalı TEST erişimi veya yayın yoktur. Kararlı `turktokenizer.load_selected` girişi P21’de kalır.

## Yeni metin kullanımı

Bu giriş mevcut araştırma klasöründeki ağırlıklar, sözlük ve yerel Python bağımlılıklarını kullanır. Örnekleri proje kökünde çalıştırın. Birden fazla cümle için aynı motor örneğini tekrar kullanabilirsiniz.

```python
from experiments.p571_ortak_motor import load_p571

motor = load_p571()
metin = "Çocuklar bahçede sessizce oynuyordu."
sonuc = motor.analyze_sentence(metin)
assert motor.decode(sonuc["input_ids"]) == metin
for parca in sonuc["spans"]:
    print(parca["raw"], parca["route"], parca["reason"])
```

Tek bir metin ya da UTF-8 dosyası için komut satırı girişi de var. Bu giriş DEV ve P225 karşılaştırmasını başlatmaz.

```powershell
.\experiments\p145_ufakzeka\.venv\Scripts\python.exe -B -X utf8 -m experiments.p571_ortak_motor --text "Çocuklar bahçede sessizce oynuyordu."
.\experiments\p145_ufakzeka\.venv\Scripts\python.exe -B -X utf8 -m experiments.p571_ortak_motor --file .\metin.txt
```

## Karar akışı

1. P21 ham metin sınırlarını belirler. Üç seçici aynı adayların ayrı kopyalarını alır. P185’in sıralayıcısı ve kapısı ana kararın kaynağıdır.
2. P561 A ve B kendi P562 kalibrasyonlarıyla aynı cümleyi değerlendirir. Kaydedilmiş karar tabloları motora verilmez.
3. P564 bağlam ve ortak görüşü, P565 yerel kanıtları, P566 türemiş tamlayanı, P567 ek retleri ve P568 ikileme ile özel ad durumlarını denetler. P185’in seçtiği fiziksel yol kabul edilebilir veya BPE kullanılabilir. Başka bir aday çıkışa geçirilmez.
4. P21 çıkış katmanı kimlikleri ve sözcük aralıklarını üretir. Yeni kararların olasılık alanı boş kalır. `spans` içindeki `p571` alanı P185’ten P568’e aşamaların yollarını ve gerekçelerini içerir. Tam metin ve kimlik sınırları doğrulanır.

P569 ve P570 incelemeleri kararları değiştirmez. P570’in dar ve geniş önerileri bu sürüme dahil edilmedi. Motor ayrı bir araştırma girişidir. Bağımsız kurulum paketi ve dış yayın bu çalışmanın kapsamı dışındadır.

## Karşılaştırma

49 ön sınama dokuz metin örneğini, tekrar çalışmasını, kod çözümünü ve model bağlarını kapsar. Ham metinler 51 parti halinde işlenir. Her tamamlanan partinin özeti kaydedilir. Başlatıcı yeniden açıldığında aynı girdilerle doğrulanan partiler atlanır. Tüm izler kapandıktan sonra arşiv ve etiket karşılaştırması yapılır.

| Denetim | Beklenen |
|---|---:|
| Cümle düzeyinde yollar ve tüm kimlikler | 2.497 |
| Sözcük birimleri | 28.065 |
| Kaynak karşılaştırma konumları | 28.450 |
| Mevcut doğru kabul | 22.021 |
| P185’e göre BPE’ye dönen yanlış kabul | 27 |
| Önceki kazanımlar ve geri alınan doğrular | 46 ve 42 |
| Panelde tarihsel öneri eşleşmeleri | 489 |

P568’in 22.021 doğru kabulü 46 kazanım ve önceki 42 geri kazanımı içerir. 27 engellemenin 17’si önceki denetimlerden, 10’u P567’den gelir. 515 panel konumundaki 489 tarihsel eşleşmenin 484’ü doğru kabul ve beşi BPE’dir. Tam yol ve P225 kök ölçümleri ayrıdır.

`status.json` içindeki `COMPLETE` işlemin tamamlandığını gösterir. Birebir uyum için `SONUC.md` ve koşudaki `sonuclar.json` içinde `evaluation.exact` okunur. Karar farkları saklanır. Eşleşme için adreslerin ve cümle kimliklerinin yanı sıra üç kolun aday sırası, seçimi, gerekçesi ve çıkışlarının P563 ile tutarlılığı aranır. Sayısal güven değerleri bu karşılaştırmanın dışında kalır.

## Dosyalar

`LATEST_RUN.txt` koşu klasörünü gösterir. `runs/<koşu>/run.log` günlük, `partiler` alt klasörü ara kayıtlardır. Başarıyla tamamlanınca `LATEST_COMPLETE.txt`, `SONUC.md` ve koşuda `receipt.json` oluşur. `degisenler.tsv` P568’den tüm farkları, `kayiplar.tsv` önceki doğrulardaki farkları, `p185_farklari.tsv` P185 ile farkları ve `cumleler.tsv` cümle bazında uyumu gösterir. Dizinler geliştirme metinleri ve makbuzlar içerir. Yayın paketi olarak dağıtılmak üzere hazırlanmadılar.
