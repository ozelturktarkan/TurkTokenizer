# P571 · Canlı motor P568 kararlarını birebir üretti

[Koşu raporu](SONUC.md) · [İnceleme kaydı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json) · P185 ile değişen 73 konum (yerel kayıt) · Cümleler (yerel kayıt)

**Yayın hazırlığına geçilmesini öneriyorum.** `20261224T015500786974Z` koşusu tamamlandı ve `evaluation.exact` değeri doğru. Canlı motor, arşivdeki 28.450 kararı korudu. Tam çıktısı farklı olan cümle ve kaybedilen doğru kabul sayıları sıfır.

## Doğrulanan sonuçlar

| Ölçüm | Sonuç |
|---|---:|
| Tam metin çıkış dizisi eşleşen cümle | 2.497 / 2.497 |
| Aynı karar, kök, yol, seçilen aday ve fiziksel kimlikler | 28.450 / 28.450 |
| P568’den korunan doğru kabul | 22.021 / 22.021 |
| P185’te yanlışken BPE’ye dönen konum | 27 / 27 |
| P185’e göre kazanılan doğru kabul | 46 / 46 |
| Daha önce geri kazanılan doğru | 42 / 42 |
| Panelde aynı kalan karar | 515 / 515 |
| Tarihsel aday eşleşmesi | 489 / 489 |

489 tarihsel önerinin 484’ü çıktıda tam yol doğru kabulü. Beşi için BPE kararı korunuyor. Panelin geri kalan 26 konumunda yanlış kabul sürüyor. Önceki kazanım grupları 22.021 doğru içinde sayılıyor.

| Veri | P185 doğru → P571 doğru | P185 yanlış → P571 yanlış | BPE’den kazanım | Yanlış kabul engellendi |
|---|---:|---:|---:|---:|
| DEV | 19.522 → 19.563 | 155 → 143 | 41 | 12 |
| P225 tam yol | 2.453 → 2.458 | 260 → 245 | 5 | 15 |
| Toplam | 21.975 → 22.021 | 415 → 388 | 46 | 27 |

P185’e göre değişen 73 konumun tümü bu iki geçişten geliyor. Engellemelerin 17’si eski, 10’u P567’de eklenmiş. P571’in diğer çıktıları 1.297 belirsiz kabul, 4.634 BPE ve 110 bölünmüş konum. 388 yanlış kabulün tamamı P568’de de bulunuyor.

## Denetimin kapsamı

51 parti makbuzu, ham metin özetleri, 1.098 kaynak dosyası, 15 paket dosyası, 16 çıktı özeti ve 49 ön sınamanın kaydı kontrol edildi. Her cümlenin P571 sınır, yol ve kimlik dizisi P569’da P568 üzerinden oluşturulan özetle karşılaştırıldı. Adresler doğrudan P568 karar tablosuyla karşılaştırıldı. P185, A ve B adayları ve kararları P563 izleriyle üç kolda da 2.497 cümlenin tamamında uyumlu. Sayısal güven puanları bu eşitlik ölçümüne dahil edilmedi.

28.065 sözcük birimi işlendi ve 99.685 çıktı kimliği üretildi. Cümle işleme süresi toplam 997,9 saniye, ortalama yaklaşık 0,40 saniye/cümle. Model yükleme, ön sınama ve sonuç denetimi bu süreye dahil değil. Bu ölçüm canlı araştırma uygulamasına aittir.

DEV ve P225 daha önce incelenmiş geliştirme verileridir. Bu sonuç uygulamanın kayıtlı kararları yeniden ürettiğini gösterir. Yeni metinlerdeki doğruluk ayrıca ölçülmelidir. P570 önerileri uygulanmadı. Bu ajan incelemesi mevcut kayıtları kullandı. Eğitim, kalibrasyon, yeni koşu, üretim değişikliği, kapalı TEST erişimi veya dış yayın yapılmadı.

## Yayın kararı için öneri

P571’in mevcut kararlarını sürüm adayı için sabitleyelim. Yerel seçili giriş (yerel kayıt) hâlâ P21’i yüklüyor. [P571 motoru](motor.py) P185, P561–P562 ve P564–P568 bileşenleriyle proje içindeki dosya yollarına bağlı. Eski paketleme aracı (yerel kayıt) 0.1.0rc1 ve P129 düzenine göre hazırlanmış.

P572’de önce P571 için gerekli kod, model ve veri dosyalarını ayıralım. Geliştirme metinleri, günlükler ve etiketler dağıtımın dışında kalsın. Kararlı girişi koruyarak aday için ayrı yükleyici ve komut satırı sunalım. Temiz kurulumda yalnız paket dosyalarıyla yeni metin çözümleme ve geri çözümü sınayalım. Geliştirme karşılaştırmasını dışarıdan çalıştırıp 2.497 cümlenin çıkış özetini ve 28.450 kararı P571 ile karşılaştıralım. Paket boyutunu, bellek kullanımını ve yükleme süresini de kaydedelim. Bunlar bir sonraki adım için önerilerdir.
