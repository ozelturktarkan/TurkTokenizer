# P21'in 12 adayında karşı örnek incelemesi

Bu kayıt, önceki P165 incelemesindeki 12 adayın nedenlerini ayrıştırır. Yeni deney veya model çıkarımı yapılmadı. Önceki inceleme dosyaları, P21, P162/P165 modelleri, kaynak etiketleri ve 59 koruma örneği değişmedi.

## Netleştirilen odak

12 hedefin bağlamı, seçilen isim/özel ad yerine sıfat okumasını destekliyor. Ancak hata kaynağı aynı değil:

| Grup | Sayı | Bağlam | Sonuç |
|---|---:|---|---|
| Mikro modelin puanladığı saf ADJ–NOUN | 4 | SIFIRA YAKIN ŞANS; radikal sağın; radikal sağcılar; Sevgili kızım | Aynı kök ve boş ek zincirinde hem P21 hem mikro model NOUN seçmiş. Etkin odak bu dört kayıt. |
| P21'e dönüşte kalan ADJ–NOUN | 7 | manyetik ×6; Mazbut bir kasaba ×1 | Mikro model puanlamamış. Hedef kökler mikro sözlükte yok; P21 çıktısı taşınıyor. |
| P21 açısından ADJ–PROPN | 1 | ÇIPLAK AYAK DOLAŞIYOR | P21 PROPN, mikro model NOUN seçmiş. Saf P21 ADJ–NOUN çiftinden ayrı tutuldu. |

**Önceki geniş özetin düzeltmesi:** Manyetik ve mazbut için P165 çıktısında NOUN görülmesi, mikro ağın bu kararı öğrendiğini göstermez. Yedi kayıtta `p162_in_scope=false`, `p162_score_changed=false`; orijinal ve düzenlenmiş kollar P21 yolunu aynen koruyor. Mikro sözlükte manyetik ve mazbut kökleri bulunmuyor. `target_known` sözleşmesi bunu tek başına nöral puanlamanın dışında bırakır. İlk tetiklenen kapsam dışı dal her sözcük için kaydedilmediğinden ayrıntılı dal adı tahmin edilmedi.

Bu, donmuş P21 aday motorunda ADJ yolunun eksik olması değildir: 12 hedefin kaynak ADJ yolu mevcut kayıtta erişilebilir. Altı manyetik kaydı iki belgeden geliyor; bağımsız altı genelleme başarısı gibi sayılamaz. Mazbut tek örnekle temsil ediliyor.

## Mevcut karşı örnek ve destek kayıtları

- **Yakın:** Aynı `3.7.7` cümlesinde başlıktaki YAKIN (birim 2) NOUN, sondaki yakın (birim 44) ADJ seçiliyor. Bu, mevcut sözleşmede ADJ desteği sağlar. Harf biçimi, konum ve sözdizimi birlikte değiştiğinden yalnız büyük harfin hataya neden olduğunu kanıtlamaz. `3.248.62:26` içindeki yakınlarıyla kişi adı kullanımını destekler; ek zinciri farklıdır, eksiz yakın için sıkı karşı çift sayılmaz.
- **Radikal:** `3.99.20:6` içindeki radikal bir islam hareketi, mevcut 59 koruma örneğindendir: P21 ADJ, mikro NOUN. Buna karşılık Radikal islam (`3.99.19:0`) ve Radikal sağcı partinin (`3.121.14:0`) kaynak NOUN etiketleri, benzer niteleme işlevi nedeniyle şüphelidir. Bunlardan temiz isim karşı örneği çıkarılmadı. Taranan DEV/CALIB kayıtlarında temiz eksiz NOUN karşı bağlamı saptanmadı.
- **Sevgili:** Sevgili kızım niteleyici hitap; İkinci sevgili, Süleyman Bey'di (`3.137.19:2`) ise kişi bildiren isim okumasını destekler. İkinci cümlenin kaynak etiketi de ADJ olduğundan karşı örnek insan onaylı veya temiz kaynak etiketi değildir. Sevgili ablacığım, Sevgili oğlum ve Sevgili Karıma kayıtlarındaki NOUN etiketleri de benzer hitap işleviyle tutarsız görünüyor. Bu kaynak etiketleri değiştirilmedi.
- **Manyetik:** Manyetik kimlik tasmaları (`3.194.42:18`) P21'de ADJ seçilmiş; mikro model burada da kapsam dışı. P21'in aynı kökte doğru seçimi yapabildiği bir destek örneği var, fakat taramada gerçek eksiz NOUN karşı bağlamı bulunmadı.
- **Çıplak:** Aynı belgedeki metin içi çıplak ayak (`3.139.25:22`) iki modelde ADJ. Başlıkta PROPN seçimi ayrı kayda alındı. Bu doğal eşleşme kontrollü büyük harf deneyi veya bağımsız test değildir.
- **Mazbut:** Mazbut bir kasaba bağlamı ADJ okumasını destekliyor. Taranan kayıtlarda başka kullanımı bulunmadığı için genel bir kök kuralı üretilmedi.

Karşı örnek taraması P165'in mevcut DEV/CALIB çıktılarıyla sınırlıdır. Bir karşı bağlamın bu taramada bulunmaması dilde bulunmadığı anlamına gelmez. TRAIN veya kapalı TEST taranmadı; yeni cümle üretilmedi. İnceleme kayıtlarında altı karşı/destek örneğinin referansı şüpheli olarak işaretlendi; bunlar 12 hedefin elenmesi anlamına gelmez.

## Korunan 59 örnek

Eski `micro-regression-guards.json` dosyası SHA-256 ile byte düzeyinde korundu:

`7b9a099f82dbcdc278ef1729558dc7f76f7200eb3005cb46694f8fa9147db399`

59 kaydın tamamının P21 seçimi, önceki referans yolu ve kayıt kimliği mevcut P21/P165 çıktılarıyla yeniden karşılaştırıldı. Bunlar 59 doğru **seçim** kaydıdır; kayıtlı kabul kararı 58'inde olumludur. Yeni çalışma zamanı testi veya bir değişikliğin gerilemesiz olduğu iddiası yok; bu turda model değişmedi.

## Dosyalar ve doğrulama

- `cases.json`: 12 hedefin tam cümlesi, yolları, mikro kapsamı, sözlük bilgisi ve ayrı gerekçeleri.
- `active-focus.json`: 3 belge ve 3 kökten gelen 4 etkin ADJ–NOUN hedefi.
- `counterevidence.json`: kimlikleriyle 11 mevcut karşı/destek kaydı; kaynak şüpheleri ve zincir farkları açıkça işaretli.
- `guard-verification.json`: korunmuş 59 P21 seçiminin kayıt denetimi.
- `summary.json`, `receipt.json`: kapsam, hashler ve işlem dökümü.
- `review.py`: mevcut kayıtları okur; model/analyzer çağrısı veya eğitim içermez.

P165'in 17 çıktı özeti, önceki inceleme dosyaları ve P21'in 166 kilitli dosyası doğrulandı. Bütün dilsel kararlar **ajan incelemesidir**, bağımsız insan altın standardı değildir; `eligible_for_training=false` korunur. Yeni BASLAT, eğitim, deney, eşik veya ağırlık değişikliği yoktur.
