# P40 — Kaynak genişletme ve sohbet sınır denetimi

**Teknik alanın kaynak açığı kapandı; P36 kuralları altındaki kapasite 72/84'ten 74/84'e çıktı.** Havuz 592 metin, ajan ön elemesini geçen sayı 547, engelli aday sayısı 45. Bunlar değerlendirme kaynağı sayılarıdır; tokenizer doğruluğu veya dondurulmuş son küme değildir.

P21, A1/A3 seçimi ve puanları, sözlük/ID/BPE, A2 eşikleri korunuyor. Model eğitilmedi, çıkarım yapılmadı, kapalı TEST okunmadı. Eski 590 adayın metni, alanı ve kaydı değişmedi.

## Eklenen ve bekleyen kaynaklar

Altı Python başvuru sayfası ve altı konuşma dökümü kaydedildi. Python [Gömülü Fonksiyonlar](https://docs.python.org/tr/3/library/functions.html) ve [Gömülü Türler](https://docs.python.org/tr/3/library/stdtypes.html) belgelerinden iki teknik aday ön elemeden geçti. Aynı belgenin sürüm ve çevirileri tek kaynak ailesidir; bu belgeler mevcut Python öğreticisinin yeni bölümleri olarak sayılmadı. Fonksiyonlar alıntısında kaynağın henüz çevrilmemiş İngilizce açıklaması da bulunuyor. Bu karışım korundu ve alan incelemesine açıkça kaydedildi; tüm metnin Türkçe olduğu iddia edilmiyor.

`math`, `string`, `random`, `statistics` sayfaları yeni kod adayı sağlamadı. `math` için kod örnekleri mevcut çıkarıcının ilk 80 başlangıç bloğundan sonra geliyor; diğer üçünde bu aralıkta yeterli Türkçe bağlam bulunmadı. Bu, sayfaların hiçbir yerinde işe yarar örnek bulunmadığı anlamına gelmez. Mevcut pencere kuralı ve aday alanları değiştirilmedi. Dört kaynak kapasiteye eklenmedi.

Python çıkarımında `dt` imzaları, `dd` içindeki doğrudan metin ve paragraflar kaynak sırasıyla korunuyor. Kod girintileri ve karakterleri değişmiyor; gezinme/tablo/başlık bağlantısı işaretleri metin izdüşümü dışında. [Resmî lisans sayfası](https://docs.python.org/tr/3/license.html) kaydedildi; belge ve kod örneği kullanım dayanakları ayrı belirtiliyor.

[Real-TurnTurk veri kartı](https://huggingface.co/datasets/tugrulbayrak/Real-TurnTurk) doğal, senaryosuz konuşmalar yayımlıyor ve veri için Apache-2.0 lisansı bildiriyor. Sabit `db8f20f6eb6b215ec75fb466374fc5cc861b91df` sürümünden yalnız altı metin dökümü ve kart alındı; ses/video alınmadı. Kaynak: Bayrak, Korkmaz, Türker, Türkel ve Kaplan, [Real-TurnTurk (2026)](https://arxiv.org/abs/2608.22071).

Bu dökümler toplam 2,502 zaman damgalı satır içeriyor. CSV satırı konuşma sırasına eşit değil: aynı konuşmacının ifadesi bitiş/başlangıç zamanı eşit satırlara bölünebiliyor, araya diğer konuşmacının satırları girebiliyor. Yazım ve tekrarlar aynen tutuldu; kaynakta belirsiz kalan yazıya aktarım yöntemi insan doğrulaması gibi sunulmadı. Konuşmacılar birden fazla kayıtta yer aldığı için kişi düzeyinde bağımsızlık iddiası da yok. **Altı döküm tam konuşma sırası sınırları çözümlenene kadar aday havuzuna ve 74 sayısına dahil değil.** Bulgular `transcript-boundary-audit.json` içinde.

[TuGeBiC deposu](https://github.com/ozlemcek/TuGeBiC) araştırma için yararlı bir başka kaynak. İncelenen kök dosyalar/README/API veri için açık bir lisans göstermedi; makalenin CC lisansı depodaki verilere aktarılmadı. README ayrıca elle sözcüklere ayırma ve normalizasyon bildiriyor. Ham yazım değerlendirmesiyle bu ayrımı çözmeden metinler alınmadı. Bu, hak sahipliği hakkında kesin hukuki hüküm değildir; kaynak kabul dayanağının henüz kurulmadığı anlamına gelir.

## Güncel kaynak kapasitesi

| Alan | Havuz | Ajan ön elemesi | Kurallar altındaki kapasite |
|---|---:|---:|---:|
| Sıradan Türkçe | 215 | 215 | 12/12 |
| Sohbet | 68 | 54 | 6/12 |
| Teknik metin | 85 | 85 | 12/12 |
| Özel ad / marka | 103 | 101 | 12/12 |
| Yabancı sözcük | 45 | 16 | 9/12 |
| Kod / URL | 33 | 33 | 11/12 |
| Bileşik sözcük | 43 | 43 | 12/12 |

P36'nın alan başına 12, yayıncı başına en çok 3 ve bütün kümede kaynak ailesi başına tek alıntı sınırı uygulanıyor. SHA sırası sabit. Dolayısıyla 547 ön aday bulunması 84 çeşitlenmiş kaynak yerinin dolduğu anlamına gelmiyor. Son 84 örnek hâlâ seçilmedi.

## Denetim ve sınırlar

592 aday kaynak blokları, hash'leri ve Unicode ofsetleriyle doğrulandı; 12 yeni kaynağın izdüşümü ham yakalamadan birebir yeniden üretildi. 40 yazılım testi geçti. P39 ile aynı 198 havuz çifti aynı ham kanıtları verdi; önceki kararlar aynen taşındı. Adaylarda 17, yeni tam kaynaklarda 1.184 tarihsel eşleşme uyarısı incelendi. Yeni uyarılardaki 28 ham biçim kısa gündelik yanıtlar/yalıtılmış sayıydı; her biri sınırlı kanıt listesinde açıklandı. Genel bir kısa ifade muafiyeti veya eşik değişikliği yapılmadı. Açıklanmamış örtüşme kalmadı; bu, indeks dışı kökenlerde tam bağımsızlığın kanıtı değildir.

Erişim kayıtları da korundu. arXiv HTML'sinin yerel yakalamasında sertifika zinciri hatası oldu; TLS denetimi aşılmadı. Makaleler web aracından incelendi, yerel gövde yakalanmış gibi gösterilmedi. HF genel API isteğinde eşzamanlı yerel denemenin başarısız metaverisiyle oluşan kullanılmamış gövde ayrıca kayda alındı; hiçbir kaynak buna dayanmıyor. Kanonik sürüm bilgisi ayrı başarılı `revision/main` yakalamasından geliyor.

## Sonraki adım

Kalan ihtiyaç 6 sohbet, 3 yabancı sözcük, 1 kod/URL kaynak yeri. Sonraki dar adım, eldeki altı konuşma dökümünün konuşma sırası ve örtüşen konuşmacı sınırlarını kaynak metni değiştirmeden değerlendirmek. Yazılı sohbet ile konuşmadan yazıya aktarımın farkı ayrıca raporlanmalı. Kaynak sözleşmesine uygun sınırlar kurulabilirse, bu yayıncıdan alan başına en çok 3 kayıt sayılabilir; tek derlem bütün sohbet açığını kapatamaz.

Ardından kalan yayıncı/bağlam açıkları tamamlanır; kaynak ve alan incelemesi bitince ham küme dondurulur. İki bağımsız insan incelemesi ve uyuşmazlık çözümünden sonra tek sabit P21 ölçümüne geçilir. Henüz insan incelemeciler atanmadı, insan gold'u üretilmedi. Bu havuz üzerinde model/eşik geliştirmesi yapılmamalı.

Kanonik dosyalar: `results_architecture_p40/expanded-candidate-pool.jsonl.gz`, `reviewed-registry.jsonl.gz`, `expanded-source-documents.jsonl.gz`, `reviewed-source-registry.jsonl.gz`, `completion.json`. İlk `candidate-pool` ve `new-source-documents` dosyaları ek kaynak turu öncesinin korunmuş kayıtlarıdır.
