# P148 — İlk küçük seçici düzeltmesinin sonucu

**Tamamlandı; 43.84 saniye. P21 kararlı seçimi değişmedi.**

20 örneğin ajan incelemesinde 5 seçici hatası adayı (4 yüksek, 1 orta güven), 7 kuşkulu referans, 7 etiketleme/temsil farkı ve 1 belirsizlik ayrıldı. Bunlar yeni insan doğruluğu iddiası veya eğitim etiketi değildir. Ayrıntılar: [20 örneğin incelemesi](INCELEME.md).

Tek değişiklik, başka bir sözcükten sonra açık cümle sonu noktalamasıyla gelen `bu` için mevcut DET/PRON çifti içinde PRON'u öne almaktır. DET puanı PRON puanının en az 0,5 altına indirilir; PRON'un puanı yükseltilmez. `Bu kitap`, yalnız `Bu.`, tırnak, iki nokta, virgül ve korunan URL öncesindeki kesilme bu kuralın dışındadır. Kural bütün zamir/belirleyici veya ek işlevi sorunlarını çözmez. P147 vetosu bu deneyle birleştirilmedi.

| Aynı doğal DEV çalışma birimleri | P21 | P148 |
|---|---:|---:|
| Referansla uyumlu A3 seçimi | 21073 | 21074 |
| Referansla uyumlu morfolojik kabul | 19295 | 19295 |
| Referansla uyuşmayan morfolojik kabul | 174 | 173 |
| Referansı belirsiz kabul | 3 | 3 |
| Toplam morfolojik kabul | 19472 | 19471 |

Payda 23119 çalışma birimi; eski kaynak sözcük paydalarıyla karıştırılmamalı. Yalnız bir A3 önerisi değişti; başka kabul değişikliği çıkmadı. `Vergi dairesi denetimiyle ilgili olay bu ...` örneğinde DET yerine PRON seçildi; A2 kabul etmedi ve BPE'ye döndü. **Doğru kabul sayısı artmadı.** Diğer dört seçici hatası adayı bu sürümde çözülmedi. Yeni kuralın doğru olabileceğini düşündüğümüz örneği kabul ettirmek için eşik düşürülmedi.

Yeni A3 kimliğine bağlı A2 yeniden fit edildi: aynı CALIB, aynı 24 fit /17 eşik belgesi, aynı etiketler, aynı sabit düzenlileştirme ve eşik seçme yöntemi. Eşik 0.8818065520447349. CALIB'de kapsam içine giren 8 örneğin hiçbiri puan değişimi gerektirmedi; bu nedenle **yeni puan değişiklikleri için doğrudan CALIB desteği yok**. Yeniden fit işlemi yapılmış olması bu destek eksikliğini kapatmaz. DEV'de 4 kapsam içi örnekten yalnız biri değişti. DEV tasarımda kullanıldı; bağımsız test veya genel başarı oranı iddiası yok.

15 pozitif/negatif çalışma zamanı örneği, eski A2'nin yeni A3 ile eşleştirilmesini reddetme, mevcut kanonik aday içinde kalma ve kayıpsız geri çözüm denetlendi. P21'in 166 kilitli dosyası başlangıç/bitişte eşleşti. Eski referanslar değiştirilmedi; kapalı TEST ve 84 metin kullanılmadı. GPU, API veya büyük model eğitimi yok; yalnız küçük A2 lojistik fit işlemi var.

Bu koşu tamamlandı; yeniden başlatmak gerekmez. `receipt.json` kaynak/model kimliklerini, `comparison.json` kabul değişikliklerini, `review-comparison.json` 20 örneğin sonuçlarını saklar. Sonraki iş, kalan dört hata adayını gerçek karşı örneklerle daraltmaktır; yalnız bu cümleleri ezberleyen sözcük değiştirme kuralları eklenmedi.
