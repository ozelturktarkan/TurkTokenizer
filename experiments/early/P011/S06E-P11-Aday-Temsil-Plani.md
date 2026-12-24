# P11 — özel ad okuması ve ekten sonraki kesme

Amaç: P10M'de eksik kalan gerçek A1 adaylarını genişletmek, ardından yeni adaylarla seçiciyi ve güven kapısını birlikte yeniden eğitmek. %90 doğru morfolojik kabul hedefi kota değildir. Kabul hatalarını ve bireysel gerilemeleri ayrıca ölçüyoruz.

P10/P10G/M ve önceki sürümler dondurulmuştur. P11 yeni dosyalar, sonuç dizini ve deneysel giriş kullanır. Varsayılan P6 girişi değiştirilmez.

1. P10'un sabit 512 TRAIN cümlesindeki eksik adayları kullan. DEV/CALIB etiketlerinden kelime listesi üretme. Önceki DEV özetlerinin görüldüğünü açıkça belirt; bu geliştirme turunu bağımsız kapalı test gibi sunma.
2. Sözlükteki NOUN/ADJ köklerin büyük harfle başlayan kullanımlarına ayrı PROPN adayları ekle. Sıradan okuma ve kaynak sözlük kimliği kalsın. Bilinmeyen kök üretme; büyük harf tek başına kabul sağlamasın.
3. Kökten hemen sonraki kesmede özel adın yazımını koru. Ekli başlıkta kesmeden önce çoğul/iyelik eklerinin gerçek geçişlerine ve sözlükteki kök ses değişimine izin ver. Kesme, bir ekin ortasına veya durum ekinden sonrasına yerleşemesin. Ham metin değişmesin.
4. Kaynak işlevsel yol eşlemesini değiştirme. Sözlükselleşmiş isim ile türetilmiş fiil yolunu veya NOUN ile PROPN'yi otomatik eşdeğer sayma.
5. Tüm TRAIN ve DEV/CALIB yüzey adaylarını yeniden üret. TRAIN seçicisini aynı özellik ailesi, L2=1e-6 ve 100 iterasyonla sıfırdan eğit. Yeni güven modelini aynı CALIB öğrenim belgeleriyle eğit; ad okuması ve ekli başlık göstergelerini gözlenebilir özellik olarak ekle.
6. Eşiği yeni DEV ölçümünden önce ilan edilen P10M güven payı kuralıyla seç: CALIB eşik bölümünde tek taraflı Wilson alt puanı >=0,99; z=1,6448536269514722; en az 300 kabul ve 5 belge. En geniş uygun kapsam seçilir. Bu, nüfus doğruluğuna ilişkin istatistiksel garanti değildir.
7. P10'un 237.175 ID'sini ve çözüldükleri baytları aynen koruyarak sona ekle. Sözlük/kurallar ve yalnız TRAIN gerçekleşmeleri ID kaynağıdır. Ret edilen yolun parçaları BPE'ye gönderilmez; bağımsız ham bayt kodlama kullanılır.
8. Aynı DEV sözcükleri ve gerçek cümle girişiyle P10M/P11 karşılaştır: erişim, seçim, doğru kabul, uyuşmazlık, belirsiz etiket, BPE ve bölünen kaynak sözcükler ayrı raporlansın. İnsan denetimli tam karakter sınırı/ek kimliği altını bulunmadığı sınırı korunsun.

Protokol: `training_controls/architecture_p11/protocol.json`. Çalıştırıcı: `training_controls/architecture_p11/run_experiment.py`. P11 sonuçlarının üretimi tamamlandığında ayrı sonuç ve devam belgesi yazılacak.
