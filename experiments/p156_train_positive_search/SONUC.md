# P156 — Başka TRAIN belgelerinde temiz PROPN desteği araması

**Sonuç:** Önceki dar sözleşmede yeni temiz pozitif bulunamadı. Yalın adlar için üç ayrı belgede bağlamı açık üç pozitif aday ayrıldı; bunlar Selanikli'nin ekli yarışmasıyla eşdeğer sayılmadı.

Arama mevcut, dondurulmuş P21 TRAIN eğitim önbelleğindeki **210096** kaydı kapsar. Büyük/küçük harf filtresi kaldırıldı. Model yükleme, çıkarım, eğitim veya yeni aday üretimi yapılmadı. İnceleme ajan değerlendirmesidir; bağımsız insan doğrulaması değildir. Bütün yeni inceleme kayıtları `eligible_as_training_label=false` durumundadır.

## Birincil koşul: kök + tam olay zinciri + son tür aynı

Referans kök türü PROPN olan 4665 kayıtta şu karşı aday arandı: aynı kök metni, sırası ve tür geçişleri dahil aynı olay listesi, aynı son tür; kök türü yalnız NOUN'a çevrilmiş. İki anahtarın da mevcut P21 aday listesinde olması zorunlu tutuldu.

Bu koşulu yalnız **8 kayıt** sağladı. Selanikli ile aynı `WITH:ADJ → ADJ` zincirinde yine yalnız **Selanikli** ve **BAYATLI** var. Büyük/küçük harf filtresinin kaldırılması yeni pozitif getirmedi.

Diğer altı kayıt farklı zincirlerde: N_AGENT, N_NESS_PLACE ve bunları izleyen çoğul/iyelik/durum olayları. Bunlar kendi çiftleri içinde tam zincir eşliğini sağlıyor, fakat Selanikli ile aynı zincir değiller.

| Kayıt | Bağlam | İnceleme kararı |
|---|---|---|
| Selanikli — 3.93.96 | Selanikli milletvekilleri | Önceden bulunan hedef; yeni belge desteği değil. |
| BAYATLI — 3.65.1 | Togay BAYATLI | P154'te ayrılan referans/yalın soyadı aday açığı; temiz pozitif değil. |
| Yazıcıları — 2.1.1662 | Yazıcıları Active Directory'de listeleme… | Cihazlardan söz ediliyor; `Yazı/PROPN` kökü güçlü referans hatası adayı. |
| Yazıcıları — 2.1.1663 | Yazıcıları bir yazıcı sunucusuna yükledikten sonra… | Aynı sorun, aynı belge; ikinci bağımsız destek değil. |
| Koşucusu — 3.70.40 | … Amok Koşucusu Stefan Zweig … | Eser adı bağlamı, türetim kökü `Koşu`nun özel isim olduğunu tek başına göstermez. Başlık/etiketleme tercihi çözülmeden temiz pozitif sayılmamalı. |
| Çocukluğuna — 3.148.17 | Çocukluğuna geri dönmüştü… | Kişinin çocukluk dönemi; `Çocuk/PROPN` kökü güçlü referans hatası adayı. |
| MÜJDECİSİ — 3.196.74 | BAHARIN MÜJDECİSİ: SULTANİ BEZELYE | Başlığın büyük harfi `Müjde/PROPN` kökü için kanıt değil; genel ad okuması bağlamla uyumlu. |
| İNATÇILARINA — 3.236.21 | AB İNATÇILARINA Almanya'da… | Bir tutumu anlatıyor; `İnat/PROPN` kökü güçlü referans hatası adayı. |

Bu sekiz kayıtta kaynak `gold`, `original_gold` ve `p12_gold` aynı; `quality_status=ORIGINAL`. Şüpheli PROPN etiketleri kaynak kaydında zaten bulunuyor; bu sekiz kayıtta bir sonraki etiket düzeltmesinin ürettiği yeni etiketler değil. Tam kanonik yol eşliği, dilsel referans doğruluğunu garanti etmiyor.

Özellikle Yazıcıları örneklerinde yalnız kök türünü NOUN yapmak doğru tam yolu garanti etmez; mevcut referansın iyelik/durum seçimi de ayrı incelenmelidir. Bu inceleme yanlış referansın karşı adayını otomatik doğru etiket olarak üretmedi.

## Ayrı destek havuzu: son tür de değişirse

İkinci, açıkça farklı taramada kök ve olay listesi aynı tutuldu; PROPN kökünün son türü PROPN, NOUN karşılığının son türü NOUN olmasına izin verildi. **739** eşleşme, **161** TRAIN belgesi bulundu. Hepsinin olay listesi boş; bu 739 kaydın tamamı temiz pozitif diye kabul edilmedi.

Bağlamı elle okunan üç örnek:

| Belge / kayıt | Bağlam | Mevcut çift |
|---|---|---|
| 3.15 / 3.15.35 | Müteahhit **Fatih Recep Saraçoğlu**… | `fatih/PROPN/[]/PROPN` ↔ `fatih/NOUN/[]/NOUN` |
| 3.50 / 3.50.57 | **Celal Doğan**, G.Saray'ı ve F.Bahçe'yi… | `doğan/PROPN/[]/PROPN` ↔ `doğan/NOUN/[]/NOUN` |
| 3.60 / 3.60.11 | Mircea Lucescu yabancı, **Fatih Terim** ise yerli. | `fatih/PROPN/[]/PROPN` ↔ `fatih/NOUN/[]/NOUN` |

Bunlar kişi adını destekleyen **ajan incelemesiyle pozitif adaylar**. Üç belge var ama iki farklı kök var; üç farklı kök diye sayılmadı. 3.50.60'taki ikinci Celal Doğan kaydı aynı belge olduğu için bağımsız destek sayısına eklenmedi. Eski `inner_group` bilgileri korunur; gelecekte belge ayrımı gözetilmeden fit havuzuna aktarılamazlar.

Bu örnekler kök türünü öğrenmek için ileride ayrı bir görevde değerlendirilebilir. Ancak Selanikli'nin WITH türetimi, ortak ADJ son türü ve 0.149 puanlık mevcut yarışmasını doğrudan sınamazlar. Son tür eşliğini sessizce kaldırıp "yeni Selanikli benzerleri bulduk" denmedi.

## Karar ve sınır

- Önceki sıkı sözleşmede başka belgelerden **yeni temiz pozitif: 0**.
- Ayrı yalın-ad görevine aday: **3 kayıt / 3 belge / 2 kök**.
- Şüpheli kaynak referansları, temiz pozitif veya hazır NOUN düzeltmesi olarak eğitime eklenmedi.
- P21, eski etiketler, sonuçlar, kelime sınırları ve ID'ler değiştirilmedi. DEV/CALIB/kapalı TEST açılmadı; çalışma TRAIN kayıtlarıyla sınırlıydı.
- Yeni deney veya BASLAT.cmd hazırlanmadı. Mevcut başlatıcı tamamlanan P153 paketine yönelir; tekrar çalıştırılması gerekmiyor.

Bu, mevcut **erişilebilir ve çok adaylı TRAIN eğitim önbelleğinin** aramasıdır; bütün olası Türkçe metinlerde veya henüz değerlendirilmemiş kaynaklarda örnek olmadığı iddiası değildir. Sonraki model işi yapılacaksa yalın kök türü bilgisinin türetilmiş yola aktarımı açıkça ayrı bir deney olarak tasarlanmalı ve A3 değiştiğinde modele özgü A2 tekrar fit edilmelidir.

`candidate-catalog.json` sıkı 8 kaydı, `source-evidence.json` kaynak cümle/etiketleri, `review.json` sınıflamayı; `related-catalog.json` ayrı 739 kaydı, `related-examples.json` seçilen 3 örneği; `receipt.json` hash doğrulamalarını içerir.
