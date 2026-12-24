# P158 — P157 sonuç incelemesi

P157 teknik olarak tamamlandı; Selanikli düzelmedi, DEV seçim kazancı yok, yanlış kabul azalmadı ve doğru kabul net 9 geriledi. Kararlı P21 korunur. Yeni eğitim/çıkarım yapılmadı; BASLAT değiştirilmedi.

## Selanikli ve karşı örnekler

Selanikli hâlâ selanik/NOUN + WITH→ADJ. İstenen kök türü PROPN. PROPN−NOUN farkı −0,1491'den −0,2696'ya gitti: aktarım yanlış yönde güçlendirdi. Yeni başlığın eğitiminde selanik kökü ve 3.93 belgesi yok; belge sızıntısıyla görünür başarı üretilmedi. Aynı ağırlıklardan yalnız kök/yalnız bağlam katkısı da bu seçimi düzeltmedi.

Taşralı, Önemli, Duygulu, Şerefli, Gururlu, Akıllı, Kırağılı: yedi mevcut karşı örneğin tam NOUN yolları korundu. Bunlar zaten doğruydu; yeni kazanç sayılmaz. Denizli ve Kuralı çift kapsamı dışında kaldı, seçimlerine dokunulmadı. Fatih (iki bağlam) ve Doğan yalın kontrollerinde yardımcı başlık PROPN dedi; bu kökler başka eğitim belgelerinde görülmüştü (Fatih: 16 PROPN/9 belge; Doğan: 9 PROPN/8 belge), görülmemiş köke başarı kanıtı değil.

Çocukluğuna ve İNATÇILARINA kökü PROPN'den NOUN'a geçti; önceki ajan incelemesinin kaynak etiketi şüphesiyle uyumlu. Tam zincir insan altını olmadığı için doğrulanmış kazanç sayılmadı. Amok Koşucusu da NOUN'a döndü; eser başlığı/kök türü kuralı çözülmediğinden temiz kazanç ya da gerileme diye sayılmadı. Yazıcıları (iki kayıt), MÜJDECİSİ ve BAYATLI eski seçimde kaldı; önceki referans/adayı eksikliği notları geçerli.

P157 transfer-probes içindeki Selanikli için P156_SUSPECT_SOURCE_REFERENCE yazısı bir rapor birleştirme kusuru: yinelenen kayıt, P155'in özel sınıflandırmasını genel varsayılanla eziyor. Selanikli'yi referans hatası ilan etmiyoruz. BAYATLI'nin özel aday açığı notu da aynı şekilde kaybolmuş. Bu incelemede önceki kanıt sınıfları ayrıca kaydedildi; eski dosya, referans ve skorlar değiştirilmedi.

## Yeni A2 ve DEV gerilemesi

Aynı 23.119 çalışma birimi, yeniden kullanılan geliştirme verisi:

| Ölçüm | P21 | P157 | Fark |
|---|---:|---:|---:|
| Doğru tam yol seçimi | 21.073 | 21.073 | 0 |
| Doğru kabul | 19.295 | 19.286 | −9 |
| Referansla uyuşmayan kabul | 174 | 174 | 0 |
| Referansı belirsiz kabul | 3 | 3 | 0 |
| Toplam kabul | 19.472 | 19.463 | −9 |

CALIB'de 91/27.336, DEV'de 126/23.119 birimin skoru değişti; ikisinde de seçilen yol değişmedi. Sıfır/kök/bağlam/tam katkı kollarının DEV seçim kazancı ve kaybı 0/0. İyi adayın A1'de olmadığı 1.203 birim seçici hatası sayılmadı.

A2, 10 eski doğru kabulü reddetti; FUTBOLCU için 1 yeni doğru kabul verdi. Kaybedilen 10 birimin A3 skorları ve yolları aynı, hepsi aktarım kapsamı dışında. Bu, genel A2 yeniden fit/kalibrasyonunun kabul kararlarına yansıması; sözcük bölümleme veya A3 seçim bozulması değil. Yanlış kabul kümesinde giriş/çıkış da yok; 174 aynı kaldı. Kayıplar: yapanlardan, sindirilebildiği, kriterler, DENGE, bildiklerini, söyleyenlerden, BASINA, lütuflu, İstatistik, olduğu. Bunlar mevcut referansla uyuşan sonuçlar; bağımsız insan doğruluğu iddiası değil.

A2 24 fit/17 eşik belgesiyle eşleşmiş modele eğitildi; eşik 0,8827777852. Fit'te değişen 60 birim/18 belge, eşikte 31 birim/11 belge. DEV eşik seçmek için kullanılmadı.

## Yeni köke genelleme ve maliyet

Yalın yardımcı görevin ayrı belge örneklerinde kaynak etiketle uyum:

| Referans kök türü | Eğitimde görülen kök | Görülmeyen kök |
|---|---:|---:|
| NOUN | 54/57 | 61/71 |
| PROPN | 73/92 | 7/36 |

Genel yardımcı uyum 195/256; sınıf dengeli ve gürültülü kaynak örneği, doğal veri doğruluğu değildir. Görülmeyen PROPN örnekleri içinde Bul/Kalın/Karşıt/Kısık gibi şüpheli etiketler de bulunur. Bununla birlikte Tevfik ve Selanik gibi açık ad bağlamlarında da kaçırmalar var. Görülen adları tanıma, Selanikli gibi yeni köke yeterince taşınmamış. Daha uzun eğitimden kazanç geleceği bu sonuçtan çıkarılamaz.

856 eğitim örneği (512 NOUN, 344 PROPN), 190 fiilen kullanılan eğitim belgesi. 5.676 parametre, 23 iterasyon, yakınsama başarılı. Toplam 112,27 saniye; yardımcı başlık eğitimi 0,078 saniye; CPU, GPU kullanılmadı.

67 hazırlık kaynağı, 14 makbuz çıktısı ve P21'in 166 kilitli dosyası doğrulandı. Beş rolün belge ayrımı, eğitim/tanı örneklerinin tam bağlam ayrımı ve A2/A3 kimlik eşleşmesi yeniden kontrol edildi. 14 eski dışlanmış kayıt havuz dışı. Kapalı TEST/84 metin açılmadı.

Sonraki küçük iş: kayıtlı görülmemiş özel ad hatalarını ve A2'nin 10 kapsam dışı reddini incelemek; sonraki bir pilotta A2 değişiminin kapsamını açıkça tanımlamak. Bu inceleme yeni deneyi başlatmaz ve P157'yi kararlı sürüme taşımaz.
