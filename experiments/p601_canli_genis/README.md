# P601 · P597 geniş için canlı motor ve karşılaştırma

[BASLAT.cmd](BASLAT.cmd) ile başlatın. [Durum](status.json) ve [sonuç](SONUC.md) bu klasörde güncellenir. Kullanıcının başlattığı yerel Python 3.11 koşusu 51 partiden oluşur. İlk yükleme sırasında model ve kaynak özetleri doğrulanır. `runs/<koşu>/run.log` ilerlemeyi kaydeder. Aynı başlatıcı kesintiden sonra tamamlanan partileri doğrular ve kalanları işler. Kapanmış bir koşunun sonuçları yeniden hesaplanmaz.

## Canlı yol

1. Motorun girdisi tek bir metindir. P21 sınırları ve adayları, P185 ve P561’in iki A3 kolu, kendi A2 kapıları ve P571 kabul politikası kullanılır. P567 alternatifleri bu metinden üretilir. İlk kararlar ve aday sırası saklanır.
2. P574 iyelik ve P575 bağlamı, P576 yapısal ve P577 ek kolu izler. P578’in aday ve fiziksel yol havuzu bu cümle için yeniden kurulur. P579 bağlam, P580 önerileriyle P581 koşul, P582 dar, P583 bağlam, P584 ve P585 geniş, P586 bağlam, P587 ipucu, P588 özel ad ve P589–P594 geniş seçimleri sırayla hesaplanır. P596, P595 ölçütlerini P594 geniş üzerinden kullanır. Son seçim P597 geniş koludur. P598 ve P599 müdahaleleri uygulanmaz.
3. Değişiklik yalnız daha önce kabul edilmiş bir birimde, aynı P21 havuzundan seçilen kanonik aday ve onun kodlanabilir temsilcisiyle yapılabilir. Yeni karar, puansız bağlam seçicisi ile ona bağlı kapının kimliğini taşır. Öğrenilmiş A3 puanları değişmez. A2 aday veya fiziksel yol seçmez. Değişen adaya önceki adayın puanı, riski veya kalibre edilmiş olasılığı taşınmaz. Yeni aday için P21 özel ad denetimi ve arama koşulları yeniden uygulanır. Veto edilirse P571 kararı korunur ve veto raporlanır.
4. Sıralı kimlikler P21 ile üretilir. Geri çözüm, ham metin aralıkları, API çıktısı ve kabul yolları doğrulanır. Değerlendirme sarmalayıcısı tek başına cümle ve belge sırasını bilir. Motor, koruma listesi, arşiv seçimi, kaynak etiketi veya konum adresi almaz.
5. 51 parti doğrulanıp `iz_makbuzu.json` yazıldıktan sonra P600 kararları ve kaynak etiketleri karşılaştırma için açılır. Arşivdeki farklı bir seçim canlı çıktıya geri yazılmaz. Örnek sayıları ve hedef adresleri değerlendirmede kullanılır.

## Hedefler

| Denetim | Beklenen |
|---|---:|
| DEV ve P225 cümleleri | 1.985 + 512 |
| Kaynak konumları | 28.450 |
| Cümlelerdeki kabul birimi | 23.708 |
| Kaynakla hizalı kabul | 23.706 |
| Kaynakla eşleşen kabul | 22.259 / 22.409 |
| P571’den korunan doğru | 22.021 |
| Yeni kazanım | 238 |
| Doğru token dizisi | 21.680 / 21.781 |
| Eski ve yeni doğru dizi | 21.458 + 222 |
| Aynı dizide morfolojik kazanım | 12 |
| Birden fazla geçerli yoldaki kazanım | 4 |
| Engelleme ve tarihsel karar | 27 ve 489 |

DEV’de kaynak anahtarı, P225’te anahtar ve tam dizi kullanılır. DEV’de tekil dizi yalnız bir kodlanabilir kaynak yolu varsa puanlanır. Birden fazla yola uyum ayrı izlenir. Belirsizler, bölünmüş konumlar, BPE’ye dönüşler, 98 A1 eksiği, 41 kaynak şüphesi, altı açık ve beş çoklu yol kaydı ayrı tutulur. Aynı toplamda farklı kararlar da adres karşılaştırmasında görünür.

## Sonuçların okunması

- `sonuclar.json` içindeki `passed` alanı ve `errors` listesi denetim sonucunu verir. `COMPLETE` durumunda da karşılaştırma farkları olabilir.
- `farklar.tsv`, `eksik_kazanimlar.tsv`, `eski_dogru_kayiplari.tsv`, `dizi_kayiplari.tsv` ve `adres_farklari.tsv` farklı kararları gösterir. Dosya adlarındaki sayılar hedeflerdir.
- `canli_degisimler.tsv` içinde P571’e göre değişen seçimler ve değişikliği yapan aşamalar bulunur. `cumleler.tsv` rota ve dizi özetlerini, adayları ve morfolojik seçimleri karşılaştırır.
- `kontroller.json` motor yüklendikten sonraki yeni metin kontrollerini, `receipt.json` tüm çıktıların dosya özetlerini içerir.

## Deney motoruna erişim

Proje kökünden yerel Python ortamında kullanılabilir.

```python
from experiments.p601_canli_genis import load_p601

engine = load_p601()
text = "Kıyıdaki evlerin bir bölümü boştu."
result = engine.analyze_sentence(text)
assert engine.decode(result["input_ids"]) == text
```

Bu sürüm yerel deney kodu ve model dosyalarını kullanır. P21 kararlı seçimi ve önceki paketler korunur. DEV ile P225 geliştirme verileridir. Eğitim, kalibrasyon, kapalı TEST, bağımsız kurulum veya yayın işlemi yapılmaz.
