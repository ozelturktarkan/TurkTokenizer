# P362 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Özet](summary.json) · [Makbuz](receipt.json)

## Hedefler ve bağlam

[Desen kayıtları](DESENLER.md) üç “artacak” konumunu gösteriyor. Devir kaydındaki (yerel kayıt) iki hedef ve 45 bağlam adresi doğrulandı. P360’taki üçüncü adres yalnız karşılaştırma için kullanıldı. Dosya satırları birden, sözcük, karakter ve eğitim dizinleri sıfırdan başlar.

| Adres | P8 satırı | P15 satırı | Başlangıç | Üstveri satırı | P21 birimi | Aday aralığı | Korunan dizin |
|---|---:|---:|---:|---:|---:|---|---:|
| 3.171.11/7 | 379052 | 20797 | 51 | 156515 | 14 | [716000, 716003) | 716002 |
| 3.354.16/1 | 521236 | 27091 | 8 | 206898 | 2 | [931016, 931019) | 931018 |

- P8 izleri (yerel kayıt) ve P15 TRAIN (yerel kayıt) özgün etiket ve adaylar üzerinden karşılaştırıldı. Bağlam dosyası (yerel kayıt) 3.171 için 45, 3.354 için 17 cümle ve tarama karşılaştırmalarını içeriyor. İki belgede toplam 1.101 adres var.
- Öbekler ve bağlar (yerel kayıt) yorum katmanıdır. İnceleme (yerel kayıt) ve taslak (yerel kayıt) iki sözcüğün görevini, öznelerini ve komşu kayıtlardaki kanıtları gösteriyor. Kaynakta ARTACAK ile Honda arasında ayrıca noktalama bulunmuyor.
- Eğitim izleri (yerel kayıt) P21 üstverisi, sıralı adaylar, `starts`, `good` ve `inner_group` ile karşılaştırıldı. İki hedef de grup 0. Eğitim kayıtlarının korunması modelin seçimine ilişkin bir ölçüm sağlamaz.

## Kayıtlı seçim ve destek

İç seçim dosyasındaki (yerel kayıt) iki kayıt karşılaştırma içindir. 3.337.45/9 P360’taki üçüncü artacak, 3.40.1/14 ise [P261](../p261_root_boundary/SONUC.md) tarafından incelenen yitirecek örneği. İkincisinde P21 iç birimi 28, P15 sözcük dizini 14. Kaynağın yit- ve ettirgenlikle kurulan tam yolu P21’in yitir- köklü yollarından farklı. Başka bir seçici hatası sayılmadı.

P360’ın sayısal destek tablosundaki (yerel kayıt) iç eğitim sayıları P21 `inner-frequencies.json` dosyasındaki yazım ve yol tabloları ile P17 `curriculum-train-metadata.json` hedefleri üzerinden denetlendi. Çekimli anahtarın etiketi iki doğal, sıfır yazılmış kayıtta var. [P360’ın açıklama metnindeki](../p360_olusacak_artacak_archive/KAYNAKLAR.md) dağılım hatası, P362 desteğinde (yerel kayıt) ayrı düzeltme alanına işlendi. Önceki dosya değişmedi.

## Adaylar ve tarama

Aday kayıtları (yerel kayıt) iki hedef ve 104 karşılaştırma konumunu içeriyor. 72 doğrudan üstveri, 29 tek sıklık anahtarı ve 5 önceden kayıtlı açık var. Önbellekte (yerel kayıt) 85 yazım, önceki adaylarda (yerel kayıt) 23 kayıt ve sözlük dökümünde (yerel kayıt) 406 yol bulunuyor. Hedeflerin aday kanıtı (yerel kayıt) altı anahtar kaydını yazımlara göre ayırıyor.

Beş kayıtlı açığın üçü Honda, biri Ölecek, biri sorumlulukları. Üç Honda adresi aynı yazımı paylaşıyor. Bunları üç ayrı sözlük maddesi saymadım. “Yitirecek” için tek sıklık anahtarından gelen yol da güncel adaylara tam karşılık gelmiyor. Geçmiş dosyası (yerel kayıt) P23’teki dört bağlam kaydını hedeflerden ayrı tutuyor.

Tarama (yerel kayıt) P15 TRAIN içindeki 27.512 cümle ve 364.498 sözcükten seçim yapıyor. Dağılım (yerel kayıt) ile [karşılaştırmalar](karsilastirma.json) örtüşen grupları ayrı saklıyor. 125 yazım örüntüsü başlık adayıdır. Sınır yerleri ayrıca doğrulanmadan başlık sayılmadı. Altı soru dizisinin beşinde kaynak çekimli yolu işaretliyor. Soru işareti koşulu kalkınca bulunan dokuz konumdan iki “sahip çıkacak mı” aynı cümle kaydını paylaşıyor.

[Desen kayıtları](DESENLER.md) 211 cümle, 92 belge ve 4.110 adresi P362’ye bağlıyor. 771 adres eskiden vardı, 3.339 adres eklendi. 779 önceki kart korundu. P363 devri (yerel kayıt) iki iç eğitim adresinden ve 31 bağlam konumundan oluşuyor.
