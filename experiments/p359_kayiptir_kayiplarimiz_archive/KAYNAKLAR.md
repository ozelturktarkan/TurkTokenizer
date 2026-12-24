# P359 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Özet](summary.json) · [Dosya özetleri](receipt.json)

## İki adres

P358 devri (yerel kayıt) ile iki hedef ve 25 bağlam konumu eşleştirildi. P15 sözcük dizini, P21 iç birim numarası ve eğitim dizini ayrı tutuldu. Dosya satırları birden, sözcük ve eğitim dizinleri sıfırdan başlar.

| Adres | P8 satırı | P15 satırı | Başlangıç | P21 üstveri satırı | İç birim | P21 iç satırı | P259 satırı |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3.337.11/10 | 508446 | 26634 | 58 | 202664 | 20 | 29753 | 29084 |
| 3.337.45/7 | 508896 | 26668 | 56 | 202915 | 14 | 30089 | 29419 |

- P8 (yerel kayıt) ile P15 TRAIN (yerel kayıt) yüzey, aday ve özgün etiket üzerinden karşılaştırıldı. Cümleler (yerel kayıt) ve öbekler (yerel kayıt) ayrı saklandı.
- P259 kök taslağında (yerel kayıt) 3.337.45 birim 14 için önerilen A3 kökü tercih edilmiş. Bağlı kontrolü 3.337.11 birim 20. Kontrolde önceki bir kök tercihi yok. Geçmiş (yerel kayıt), mevcut inceleme (yerel kayıt) ve tercih kaydı (yerel kayıt) bu farkı tutuyor.
- Adaylar (yerel kayıt) ve önbellek (yerel kayıt) P358’in doğrulanmış dökümünden 38 konum ve 30 yazım içeriyor. 32 üstveri, 4 tek aday sıklığı, bir kayıtlı kök türü açığı ve bir üstverisiz sayı var. Önceki aday kayıtları (yerel kayıt) iki gelecek zaman yazımına ait. Sözlük parçaları (yerel kayıt) ile 155 yolun yüzeyleri doğrulandı.
- Eğitim izleri (yerel kayıt) P21 üstveri sırası ve `training-labels.npz` içindeki kayıtlı işaretlerle karşılaştırıldı. Kayıptır için [912486, 912488) aralığında kaynak 912486, ad 912487. Kayıplarımız için [913621, 913633) aralığında kaynak 913625, ad 913631. Bunlar eğitim dizinleridir. P15’te doğrudan ad karşılığı olmadığı için iki `preferred_p15` alanı da boş.

## İç destek

[P259 tanımı](../p259_unseen_forms/preparation.json) NFC, Türkçe küçük harf ve kesme işareti birleştirmesi kullanıyor. İki kayıt için de ham iç eğitim sözcüğü, iç birim, P17 yazılmış biçim ve doğal etiketli biçim eşleşmeleri yok. İç değerlendirme grubu 1.

P21'in `inner-frequencies.json` dosyasındaki doğal iç eğitim yolları ve P17'nin `curriculum-train-metadata.json` dosyasındaki yazılmış hedefler kullanıldı. Kök desteğinde sözlük biçimi ve ilk tür, desen desteğinde ilk tür, sıralı olaylar ve son tür karşılaştırıldı. Dört yol için tam eşleşme sayısı sıfır. P17 bu dört karşılaştırmaya ek sayı getirmedi. Kaynak sayıları P259 kaydıyla karşılaştırıldı. Önerilerin sayıları aynı tablolar üzerinden ayrıca denetlendi. Ayrıntılı sayılar (yerel kayıt)

P259’un `recombined` ve `new_pattern` sınıfları kaynak yollarına aittir. Kaydedilmiş seçimlerin veya önerilen ad yollarının sınıfı olarak taşınmadı. A3 yeniden çalıştırılmadı. İnsan incelemesi ya da bağımsız doğruluk ölçümü yapılmadı.

## Karşılaştırma kapsamı

Tarama (yerel kayıt) P15 TRAIN’de 27.512 cümle ve 364.498 sözcük üzerinde tanımlı. Dağılım (yerel kayıt) ve [konumlar](karsilastirma.json) örtüşen grupları ayrı gösterir.

- “Bir” sonrasında tır, tir, tur veya tür ile biten, kaynakta bildirme yapısı taşıyan 32 konum var. Başlangıçtaki sözlük türü ve bildirme öncesindeki tür ayrı sayıldı.
- larımız veya lerimiz ile biten, kaynak sonu A3pl, P1pl, Nom olan 71 konumda P1sg ve A1pl alternatifi de var. Seçim P1pl etiketine bağlı olduğundan bu sayı bir başarı oranı vermez.
- Aynı belgenin 45 cümlesi, P358’den gövdeyi koruyan 14 ekli biçim, bir kaybımız ve P357’nin hareket örneği de inceleme kapsamına girdi. Karşılaştırma adreslerine toplu tercih atanmadı.

[Desen kayıtları](DESENLER.md) 155 cümle kimliği, 154 farklı metin ve 67 belgeden 2.485 adresi bu aşamayla ilişkilendiriyor. 928 adres önceki arşivde vardı. 1.557 adres eklendi. Önceki 749 kart korundu. D750–D759 kartları ve kısayollar denetlendi. Açık konular (yerel kayıt) ve P360 devri (yerel kayıt) ayrı kaydedildi.
