# P406 · Kaynaklar ve sayım yöntemi

[Sonuç](SONUC.md) · [Kararlar](SENTEZ.md) · [Özet](summary.json) · [Makbuz](receipt.json)

## Örnek seçimi ve sınırlar

[Desen kayıtları](DESENLER.md) ile devam kaydının (yerel kayıt) gösterdiği dokuz adres P306 incelemesiyle (yerel kayıt) eşleştirildi. Dokuz ayrı metin aynı 2.1 belgesinden geliyor. İlk kararlar (yerel kayıt) ile P406 yorumları (yerel kayıt) ayrı alanlarda tutuluyor.

Dokuz cümlenin (yerel kayıt) 105 birimi P306’nın bu cümleler için sakladığı 70 adresi kapsıyor. “Kaldır’ı”, “tanımlayın” ve iki “tanımayı” örneğinin dört cümlesi (yerel kayıt) 45 birim daha sağlıyor. 150 konumun 98’i önceki arşivde vardı. Eklenen 52 bağlam adresiyle arşiv 81.294 konuma ve 1.229 karta ulaştı. P357’nin sabit listesi (yerel kayıt) aynı kaldı.

P8 satırları (yerel kayıt) ve P15 kayıt numaraları birden, sözcük ve karakter konumları sıfırdan başlıyor. P15 birimleri tek boşlukla birleştirildi. Adın ve ekin sınırları (yerel kayıt) başlangıç dahil, bitiş hariç Unicode karakter aralıklarıdır. Kaynağın düz kesmesi saklandı. Rapor metninde tipografik kesme kullanıldı. Öbek sınırı anlamsal bir yorum. Fiziksel sözcük sınırları aynen korundu.

## P21 aday kayıtları

Dokuz satır (yerel kayıt) kayıtlı P21 TRAIN dosyalarındaki adres, metin, sözcük, etiket, arama durumu ve aday sayısı ile doğrulandı. Dokuzunda da `NO_NATIVE_PATH` var. Kurtarılan hedefler listesinde veya seçici örneklerinde bu adresler bulunmuyor. Aday kanıtları (yerel kayıt) bu nedenle fiziksel yolu boş tutuyor. Sıklık kaydı (yerel kayıt) ve eğitim izleri (yerel kayıt) bir sözcüğün kaynakta kaç kez etiketlendiğini gösterir. Geçmiş özeti (yerel kayıt) ve boş seçim kaydı (yerel kayıt) puanlama yapılmadığını belgeliyor.

Parça kimlikleri (yerel kayıt) 345.127 girdilik sözlükten kontrol edildi. “Tanı” yüzeyinde tanı- fiilinin kimliği 59089, -ma eylem adı ekinin kimliği 223150. “Tanımla” yüzeyinde fiil kökü 59098. Eklerden -yı 223457, -da 223497 ve -nın 223545. Bu parçaların varlığı birleştirilebilir bir P21 yolu bulunduğunu göstermez.

[Özel ad üretimi](../early/P011/grammar_p11.py) ve [kesme denetimi](../early/P021/surface_candidates_p21.py) kilitli dosyalardan okundu. [P21 dilbilgisi](../early/P021/grammar_p21.py) ile [aday bağdaştırıcısı](../early/P021/typed_candidates_p21.py) arasındaki bağlantı da kontrol edildi. Kurallar değiştirilmedi. Karşılaştırma kayıtlı sonuçlara dayanıyor.

## Karşılaştırma grupları

- P404 (yerel kayıt) ve P405 (yerel kayıt) toplam 20 eski konum sağlıyor. Kapsam karşılaştırmasında (yerel kayıt) özellik adının 12 kullanımı, önceki beş yalın biçim ile yedi yeni hedefin birleşimi. İki düğme adı bu 12 konumun dışında.
- P306’nın taraması (yerel kayıt) bütün TRAIN’de 26 kesmeli Inf2 ve Prop örneği listeliyor. P406 karşılaştırması (yerel kayıt) yalnız 2.1 belgesindeki 25 konumu alıyor. İçindeki yedi “Tanıma” çıkarılınca 18 örnek kalıyor. 16 örnekte aday yok. İki “Açma” örneğinde kök uyuşmuyor.
- Karşılaştırma izleri (yerel kayıt) beş yalın “Tanıma”, yedi kontrol ve diğer 18 teknik örnek için tutuldu. Sayımlardaki (yerel kayıt) örtüşen gruplar toplanmaz. Komşular (yerel kayıt) olası okumaları gösterir. Bunlar için düzeltme sayılmadı.
- P407 listesi (yerel kayıt) P307’deki (yerel kayıt) dört adresin 22 bağlam konumunu gösteriyor. İki “Aç’ı tıklatın” aynı metnin iki kaydı.

Çalışma önceki TRAIN kayıtlarının ajan incelemesidir. Bağımsız insan değerlendirmesi veya görülmemiş sözcük ölçümü yapılmadı. CALIB, DEV ve kapalı TEST kullanılmadı.
