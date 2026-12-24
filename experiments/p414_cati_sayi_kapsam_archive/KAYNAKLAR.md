# P414 · Kaynaklar ve doğrulama

[Sonuç](SONUC.md) · [Üç örnek](SENTEZ.md) · Dayanak kayıtları (yerel kayıt) · [Makbuz](receipt.json)

## Önceki incelemeler

[P413 planında](../p413_madan_meden_kararlari_archive/plan.json) işaretlenen üç TRAIN adresini P353 (yerel kayıt), P350 (yerel kayıt) ve P354 (yerel kayıt) ile eşleştirdim. Eski kararlar (yerel kayıt) olduğu gibi saklandı. İkinci okuma bağımsız insan değerlendirmesi sayılmadı.

## Yorum için kullanılan iki kaynak

- Nesrin Akıncı, [*Türkçe Sözlük’teki Fiillerin Sınıflandırılması ve Gövde Eklerinin İşlevsel Tasnifi*](https://turuz.com/storage/Language/2012/0531-Ishlem-Ek%28Nesrin_Akici%29_%28Sivas-2007%29.pdf), Cumhuriyet Üniversitesi, yüksek lisans tezi, 2007. §2.5.1, basılı s. 42–43 ve kıpırdan- dizin maddesi. Bu çalışmadaki sınıflandırma -n için dönüşlü yorumu destekliyor. Alternatif çatı yorumları korunuyor.
- Franz Kafka, [*Die Verwandlung*, II. bölüm](https://www.gutenberg.org/files/22367/22367-h/22367-h.htm), Project Gutenberg 22367. Kız kardeşin olağandan erken geldiği sahneyi 1.15.612–614 ile karşılaştırdım. Betimlemenin kime bağlandığını kontrol etmek için kullandım. Türkçedeki “hiç”e Almancadan doğrudan bir karşılık atamadım.

Bu iki kaynak eğitim verisine eklenmedi.

## Kayıt denetimi

- Üç hedef cümlesi (yerel kayıt) 78, 14 karşılaştırma cümlesi (yerel kayıt) 198 konum içeriyor. 276 kaynak izini (yerel kayıt) P8 satırları ve P15 onarılmış TRAIN dosyasıyla eşleştirdim. 15 karşılaştırma adresinden (yerel kayıt) 13’ü için eski aday kayıtları da var. “Hükümet” ve “konumuyla” yalnızca metin bağlamı olarak kullanıldı.
- BOUN TRAIN (yerel kayıt) kayıtları *Kıpırdanıp* ve *hareketsiz* için özgün dosyanın 91721 ve 8121. satırlarıyla eşleşiyor. İlki Pass etiketi taşıyor. İkincisi “hareketsiz kaldı” bağlamında NOUN ve xcomp olarak işaretlenmiş. BOUN etiketleri P21’e doğrudan aktarılmadı.
- Üç önbellek satırı (yerel kayıt), adaylar (yerel kayıt) ve 13 fiziksel yol kaydı (yerel kayıt) karşılaştırıldı. Yolların iki tanesi aynı kimlik dizisini paylaşan farklı sözcük türleri. Aday kanıtı (yerel kayıt) eski yol eksikliğini ve mevcut adayları ayrı gösteriyor.
- Eğitim dizinleri (yerel kayıt) iki hedef için P21 eğitim üstverisinde ve training-labels.npz dosyasında doğrulandı. Bir hedefin kayıtlı kaynak yolu adaylarda yok. Bu adres train-gap-records dosyasının 8577. satırıyla karşılaştırıldı. “Hataları” için var olan iç seçim inner-aligned-source dosyasının 30390. satırından doğrulandı.
- Öbek bağlantıları (yerel kayıt) ve komşular (yerel kayıt) kaynak metinle eşleşiyor. Alternatifler (yerel kayıt) korunuyor. Sıradaki iki adres (yerel kayıt) P405 kayıtlarına dayanıyor.

P21, kaynak etiketleri ve geçmiş makbuzlar korundu. Aday üretimi, yeniden puanlama, model eğitimi ve kapalı TEST kullanımı yapılmadı.
