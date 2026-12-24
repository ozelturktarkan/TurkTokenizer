# P6: Morfolojik ID yayımlamadan önce kabul kapısı

9 Eylül 2026 · Durum: `VERIFIED_GUARDED_CODEC` · Giriş: `s06e_p6.load_selected()`

P5'in seçtiği analiz artık P6 kodlayıcısında tek başına morfolojik ID yayımlamak için yeterli değil. Gerçek P5 morfoloji koşullarını geçen her sözcük, ayrıca cümle bağlamından hesaplanan yeni kabul kapısından geçiyor. Ret, eksik güven modeli, model/sürüm uyuşmazlığı veya hesaplanamayan güven özellikleri durumunda ham aralık yalnız BPE kimlikleriyle kodlanıyor.

**Tarihsel CALIB'de, referansı çözülebilen iç analiz/özellik uyuşmazlığı taşıyan morfolojik kabuller 329'dan 61'e indi: %81,46 azalma.** Bu kazanım daha fazla sözcüğün BPE'ye gitmesiyle sağlandı. Yeni kapı bütün yanlışları bulmuyor; tam kök–ek yolu doğruluğu henüz etiketlenmiş değil.

## Ölçülen sonuç

Bu tablo, güven modelinin ağırlık, kalibrasyon veya eşik seçiminde kullanılmayan 382 CALIB cümlesindeki 2.266 noktalama dışı referans sözcüğünü kapsar. CALIB önceki çalışmalarda incelendiği için yeni ve bağımsız TEST sayılmaz.

| Ölçüt | P5 | P6 |
|---|---:|---:|
| Morfolojiye kabul edilen, referans aralığıyla eşleşen sözcük | 1.858 | 858 |
| İç analiz + ölçülen özellikler referansıyla uyumlu kabul | 1.499 | 795 |
| Çözülebilen referansla uyuşmayan kabul | 329 | 61 |
| Kabul edilen, referans yorumu çözülemeyen | 30 | 2 |
| Uyumlu kabul / bütün kabuller | %80,68 | %92,66 |
| Yalnız çözülebilen referanslarda uyum | %82,00 | %92,87 |
| Morfoloji kapsamı / bütün 2.266 sözcük | %81,99 | %37,86 |
| BPE'ye gönderilen, referans aralığıyla eşleşen sözcük | 403 | 1.403 |
| Referans aralığıyla birebir eşleşmeyen | 5 | 5 |
| Bütün cümlelerdeki ID sayısı; boşluk/noktalama dahil | 7.735 | 7.701 |

1.000 ek ret içinde **268 uyuşmazlık, 704 uyumlu öneri ve 28 referansı çözülemeyen kayıt** var. P5'in uyumlu kabullerinin %53,04'ü korunuyor. Son görünüm/özellik uyuşmazlıkları da 243'ten 61'e iniyor; iç analiz ve görünüm sayıları toplanmaz.

Yeni kapı önceki retleri morfolojiye geri almıyor. Özellikle yüzeye aktarım veya ID sözlüğü sorunlarını düzeltmiyor. Bu ilk aşamada yalnız yanlış kabulü azaltma müdahalesi ölçüldü. Analiz seçimi ve %83,18'lik bütün-sözcük lemma+tür ölçütü bu nedenle iyileşmiş sayılmaz.

## Ne öğrenildi, hangi veri kullanıldı?

Hedef `native_features`: mevcut referans sözleşmesinde iç analiz lemması, sözcük türü ve denetlenen özelliklerin birlikte uyumu. Tam morfem sınırları, bütün ek kimlikleri veya dilbilimsel anlam doğruluğu etiketi değildir. Referansı çözülemeyen kayıtlar eğitim ve olasılık dönüşümünde etiket uydurularak kullanılmadı; eşik seçiminde ve raporlamada doğrulanmış doğru kabul sayılmadı.

Girdi özellikleri: aday ve grup sayıları, eksik marj işaretleri, marjlar, seçilen analiz maliyeti, sözcük/blok uzunluğu, seçilmiş ilişki yapısı, çıktı başlığı puanı, iç analiz–görünüm uyumu ve ortak özelliklerdeki uyuşmazlıklar. Referans, doğru aday bilgisi, sözcük kimliği, yüzey metni veya belge kimliği tahminci girdisi değil. Ağırlıklar L2 düzenlemeli küçük lojistik modelle öğrenildi; yeni büyük model veya A1/A3 eğitimi yapılmadı.

Özellik denetiminde `derivation_length` adlı sütunun türetim derinliği yerine 24 karakterlik türetim kimliğinin uzunluğunu aldığı görüldü. Bütün 5.220 MORPH kaydında aynı değerde; dolayısıyla dilbilgisel ayrım üretmiyor ve türetim kanıtı olarak yorumlanmamalı. Katsayısı yaklaşık -5,3e-16. Sonuçları dondurulmuş bu ilk modelde tutuldu; sonraki özellik sürümünde kaldırılmalı veya gerçek türetim basamaklarıyla ayrı deneyde değiştirilmelidir.

| Tarihsel DEV belge rolü | Belge | Sözcük | P5 MORPH | Etiketli öğrenme satırı |
|---|---:|---:|---:|---:|
| Güven modeli eğitimi | 16 | 2.196 | 1.818 | 1.772 |
| Olasılık dönüşümü | 1 | 1.306 | 1.051 | 1.037 |
| Eşik seçimi | 17 | 568 | 493 | Eğitim yapılmadı |

Belge kesişimleri sıfır. Büyük bir belge tek başına kalibrasyon bölmesini oluşturdu; bu, güven tahminlerinin farklı belgelere taşınması açısından önemli bir sınırlama. İlk sabit-belge-sayısı bölmesi yalnız 477 eğitim sözcüğü bırakınca **hiçbir model eğitilmeden** uzunluk temelli bölmeye geçildi. İlk hazırlık `results_gate_p6_partition_draft` içinde korunuyor. Değişiklikte doğruluk etiketleri veya puanlar kullanılmadı.

Temel P5 ağırlıkları bu DEV belgelerinde eğitilmemiş olsa da DEV geçmişte model seçiminde kullanıldı. CALIB de tarihsel tanılama gördü. Bu çalışma kat dışı, tamamen yeni bir başarı kanıtı olarak sunulmuyor. TEST açılmadı.

## Eşik ve olasılık yorumu

Eşik seçimi başlamadan %95 gözlenen uyum, en az 100 kabul ve en az 3 belge koşulu tanımlandı. Seçilen **0,9452748613412489** eşiği eşik bölmesinde 213 kabulün 203'ünü uyumlu tuttu: %95,31. Eşit puanlar birlikte kabul edildi.

Sonraki CALIB ölçümünde sonuç **%92,66** oldu; geliştirmedeki %95 hedefi CALIB'de sağlanmadı. Önceden belirlenen %92 gözlenen uyum, en az 100 kabul, daha düşük uyuşmazlık oranı/sayısı ve en az %10 uyumlu kabulü koruma koşulları sağlandı. CALIB sonucuna bakılarak eşik değiştirilmedi. %92,66 için sözcük-binomial tanısal Wilson aralığı %90,72–%94,22; belge bağımlılığı ve tarihsel veri kullanımı nedeniyle güvence değildir.

Olasılık dönüşümü sıralamayı değiştirmedi. CALIB'de Brier 0,11180 → 0,11200 ve log loss 0,37991 → 0,38988 oldu: bu denetimde olasılık kalitesi iyileşmedi. Dolayısıyla çalışma **kalibrasyon başarısı iddiası taşımıyor**. Çıktıda yalnız hedefi belirtilmiş `proxy_probability` tahmini var; genel `calibrated_probability` alanı `None`, `full_path_correctness_established` ise `False` kalıyor. Eşik değeri tek başına doğruluk garantisi olarak okunmamalı.

## Kodlama sözleşmesi

- Kabul edilen aralıkta P5 ile aynı morfolojik ID dizisi ve `accepted_analysis` yayımlanır.
- Reddedilen aralıkta yalnız BPE ID'leri yayımlanır; `analysis_id` ve `accepted_analysis` boş olur. `proposed_analysis_id` yalnız tanı bilgisidir.
- Kapı, cümle çıktısından yeniden hesaplanır. Girdiye eklenen `output_confidence`, `emission_gate` veya `accepted_analysis` alanları yetkilendirme olarak kullanılmaz.
- Model ve kaynak hashleri, özellik sürümü ve P5 yapılandırması doğrulanır. Yüklenemeyen/geçersiz kapı morfoloji kabul edemez.
- Tek tokenla `route_token` çağrısı cümle kanıtı olmadığından BPE'ye döner. `available` politikası P6'da kabul edilmez.
- Önceki arama tamamlığı, aday ayrışması, yüzeye aktarım, sözlük ve URL/kod korumaları devam eder.
- `--include-native` ile dönen eski analizler öneridir; yayımlama kararı `spans` içindeki gerçek rota ve `accepted_analysis` alanındadır.

## Doğrulama

**11 sözleşme testi geçti.** Ret halinde ID sızıntısı, kabulde ID eşitliği, eksik/geçersiz model, eksik/NaN özellikler, değişen taban, dışarıdan verilmiş sahte kabul/güven alanları, teknik retler, kapıyı atlayan politika, tek-token yolu, boşluk/boş girdi ve eşik sınırı denetlendi.

**675 cümle gerçek P5 ve P6 kodlayıcılarıyla tekrarlandı.** Çevrimdışı eşik kararları ile gerçek rotalar arasında fark yok; BPE aralıklarında morfolojik ID yok; bütün metinler ID'lerden eksiksiz geri geldi. 224.309 sözlük kimliği aynı kaldı. Üç kısa örnek cümle ile URL, kod bloğu, emoji ve farklı boşluklar içeren bir giriş canlı zincirden geçti; bunlar bağımsız dilbilimsel başarı testi değil, çalışma zinciri kontrolleridir.

DEV'de morfolojiye kabul 3.362 → 1.421, çözülebilen iç analiz/özellik uyuşmazlığı 521 → 61. DEV, eğitim ve seçimde kullanıldığı için bu sonuç doğrulama başarısı olarak öne çıkarılmıyor. Toplam DEV+CALIB ID sayısı 21.000 → 21.103; tüm aralıklardaki ID maliyeti yaklaşık %0,49 arttı. Sözcük rota oranları ile bütün ID oranları aynı ölçüt değildir.

## Kullanım

```python
from s06e_p6 import load_selected

codec = load_selected()
result = codec.analyze_sentence("Sen geldin mi?")
assert codec.decode(result["input_ids"]) == result["raw"]
```

```powershell
python -X utf8 s06e_p6.py "Sen geldin mi?" --output p6-ornek.json
```

P6 yerel seçili güven kapılı hibrit girişidir. Tarihsel P5/P4 girişleri ayrı durur; onları çağırmak P6'yı kullanmak anlamına gelmez. Ana veri ve temel modellerin mevcut yerel yollarına ihtiyaç vardır; bu tek başına taşınabilir model paketi değildir.

## Kanıtlar ve devam

- [Kodlayıcı](s06e_p6.py), [çıkarım özellikleri](confidence_p6.py)
- Protokol (yerel kayıt), bölme ve kaynak mühürü (yerel kayıt)
- CALIB'den önce seçilen eşik (yerel kayıt), doğrulama (yerel kayıt)
- Gerçek kodlama tekrarı (yerel kayıt), [etkin seçim](results_gate_p6/selection.json)
- Sözleşme testleri (yerel kayıt)

Sonraki iş, kalan 61 kabul uyuşmazlığını ve BPE'ye taşınan 704 uyumlu öneriyi kök–ek yolu etiketleriyle incelemek; ayrı yeni belgelerde aynı güven düzeyinde morfoloji kapsamını artırmak. Yüksek puanlı kalan yanlışlar nedeniyle sorun bütünüyle çözülmüş sayılmaz.
