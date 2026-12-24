# P435 · TRAIN denetimi

## Aynı sayılmaması gereken birimler

- P15 kaynağındaki her konum adresiyle saklanır. P21'in eski kaynak değerlendirmesine uygun biçimde en az bir harf veya rakam içerenler sözcük paydasına girer.
- P21 source_view ve boundaries tam sözcüğü çalışma birimiyle eşler. Korumalı, bölünmüş ve morfoloji dışı konumlar ayrıca sayılır. Ham dizin, çalışma birimi ve boşluk hariç sıra aynı sayı olmak zorunda değildir.
- P20’nin mühürlü 863 sınır incelemesi kullanılır. Tek çekirdeğe fiziksel olarak hizalandığı kaydedilen 128 konumda bir sözcük ve çevresinde yalnız noktalama aranır. Kaynak sözcük paydasında bunlar hâlâ bölünmüştür. P20 tanıkları yeniden üretilmez. P21’in tam ve iç referans sıklıkları sözcük, yol ve tekrar sayısı düzeyinde doğrulanır.
- Kaynak anahtarı P21'in source_path işlevinden gelir. Bu işlev P12 incelemesini de içerir. P23 veya sonraki ajan önerileri eklenmez. Eksik etiket, desteklenmeyen dönüşüm, önbellek yokluğu ve eksik arama ayrı tutulur. Temsil edilebilen, tam hizalı, sınırdan geçen ve araması tamamlanan sözcükler karşılaştırma paydasıdır.

## Aday ile seçici

P424'ün okuyucusu P11 TRAIN önbelleğine P21 farkını uygular. Anahtar kök, kök türü, sıralı olaylar ve sonuç türünü içerir. Yokluk durumunda aday kümesi boş mu, kök var mı, aynı türde mi, aynı yol var mı diye ayrılır. Bu ayrım, sözlüğün tamamına ilişkin bir yokluk iddiası vermez. Referans etiketinin hatalı olma ihtimali de saklıdır.

Kayıtlı P21 örnekleri her cümlede adres, imza, birim, anahtar, grup ve sözcük düzeyinde kontrol edilir. Kaynak anahtarı adaylar içinde olsa bile tek adaylı bir konum sıralayıcı örneği değildir. P21’in iç öğrenme bölümündeki eski açıklar ve kayıtlı geri kazanımlar tarihsel karşılaştırmadır.

İç öneriler yalnız P21'in önceden ürettiği inner-aligned-source dosyasından alınır. Erişilebilir hedef varken başka yol önerilmesi, öneri çıkmaması, hedefin adaylarda bulunmaması ve değerlendirme dışında kalması ayrı sayılır. Bu kayıtlar geliştirme amaçlıdır. A2 kabulü, üretim doğruluğu ve bağımsız başarı ölçülmez. Yeni puan veya eşik hesaplanmaz.

## Bağlar

P434 ana kümesi ve içindeki 34 uyarı ile 86 karşı örnek, P429’un ayrı 29 kontrolü ve P417’nin iki adres grubu bağımsız başlıklarla verilir. Her iki sözcükte referans erişilebilirse P434’teki aynı aday çiftinin iki anahtarı birlikte taşıyıp taşımadığı sınanır. Tek uç eşleşmeleri ayrıca sayılır. Sözcük etiketleri tamlama bağı için altın standart değildir. P417’nin eski sınıfları değişmez. İlgili kaynak etiketi ile daha sonraki inceleme hedefi farklı olabilir.

İmza ve belge ayrımları P21’in kayıtlı belge planından gelir. Çapraz içerik ve eski ham imza dışlamaları birlikte uygulanır. Kapalı TEST veya yeni veri açılmaz. Eğitim ve kalibrasyon onay bekler.
