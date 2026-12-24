# P543 · İki A3 kolunun koşu incelemesi

**İki eğitim de tamamlandı.** 6 dakika 35 saniyelik toplam süre kayıtlara uyuyor. A, eski P21 iç modelini bayt düzeyinde yeniden üretti. B ana değerlendirmede dört ek kaynak eşleşmesi getirdi. Diğer iki grupta bu artış tekrarlanmadığı için A’yı referans olarak tutmayı ve büyük eğitimi bekletmeyi öneriyorum.

[Koşu sonucu](SONUC.md) · Günlük (yerel kayıt) · 21 değişiklik (yerel kayıt) · [Ayrıntılı sayımlar](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Süreyi ne açıklıyor?

P543 daha önce hazırlanmış P21 adaylarını, etiketlerini ve seyrek özellik matrisini okudu. A1 aday üretimi, sözlük ve kural geliştirme, veri hazırlama, tam veriyle son eğitim, A2 kalibrasyonu ve BPE eğitimi bu koşunun kapsamında yok. Geçmişte harcanan günlerin hangi işe dağıldığını bu kayıtlardan çıkaramayız. Karşılaştırılabilir eski A3 süreleri ise mevcut.

| Kayıt | Yineleme | Optimizasyon süresi |
|---|---:|---:|
| P8 eski seçici (yerel kayıt) | 100 | 82,0 sn |
| P19 iç A3 (yerel kayıt) | 162 | 143,5 sn |
| P20 iç A3 (yerel kayıt) | 143 | 130,2 sn |
| P21 iç A3 (yerel kayıt) | 166 | 147,9 sn |
| P21 tam veriyle A3 (yerel kayıt) | 169 | 165,6 sn |
| P543 A (yerel kayıt) | 166 | 152,7 sn |
| P543 B (yerel kayıt) | 149 | 137,7 sn |

En yakın karşılık P21 iç A3. P543 A aynı 189.155 doğal örneği, 853.727 aday satırını ve 576 yardımcı örneği kullandı. Eski iç eğitimle ilk ve son amaç değerleri, yineleme sayısı ve ağırlık dosyası aynı. Ayrılan üç rolde 20.927 seçimin hiçbirinde eski iç modelle fark yok. B aynı veri ve ayarlarla sıfırdan başladı. 17.213 doğal aday satırına ek özellik geldi. B’nin ek 20.672 ağırlığının tümü sıfırdan farklı.

İki optimizasyon toplam 290,3 saniye, geri kalan hazırlık, denetim, puanlama ve dosya işlemleri yaklaşık 104,9 saniye sürdü. Her iki kol da L-BFGS-B gradyan toleransına ulaştı. 250 yineleme üst sınırdı. Günlükteki 160 çağrı ile B’deki 149 yineleme uyumlu. Bir yinelemede amaç fonksiyonu birden fazla kez hesaplanabilir. 9/3 durdurma ve en iyi ara ağırlığı seçme uygulanmadı.

## A ile B karşılaştırması

| Ayrılmış rol | Örnek | A doğru | B doğru | B kazancı | B kaybı | Net |
|---|---:|---:|---:|---:|---:|---:|
| İç değerlendirme, ana ölçüm | 7.053 | 6.790 | 6.794 | 5 | 1 | +4 |
| A2 için ayrılan | 6.754 | 6.507 | 6.506 | 3 | 4 | −1 |
| Eşik için ayrılan | 7.120 | 6.883 | 6.877 | 1 | 7 | −6 |
| Üç rol birlikte, yalnız tanı amaçlı | 20.927 | 20.180 | 20.177 | 9 | 12 | −3 |

Ana ölçüm %96,271’den %96,328’e çıktı. Fark +0,057 yüzde puan. 17 belgenin beşinde net artış, birinde net düşüş oldu. Ana grupta doğru adayın ortalama negatif log olasılığı 0,123226’dan 0,123428’e yükseldi. Bu ölçütte düşük değer daha iyi. Üç rolde de bu değer B’de biraz daha yüksek. Ana grupta ölçülen ortalama puanlama süresi A’da 0,964 ms, B’de 0,984 ms. Bu tek koşunun süresi, bağımsız bir hız ölçümü sağlamaz.

A3 burada yalnız doğru yolun adaylar arasında olduğu çok adaylı örnekleri sıralıyor. Bu yüzdeler tüm metindeki morfolojik kabulü, BPE kullanımını veya dil modeli başarımını ölçmüyor. Gruplar daha önce incelenmiş iç veri. A2 ve eşik grupları ek tanı sağlıyor. Ana değerlendirme paydasını değiştirmiyoruz.

## Ana grupta hangi kararlar değişti?

| Sözcük | A’dan B’ye değişim | Kaynakla uyum |
|---|---|---|
| gelir **getirecek** tahvil | Çekimli gelecek zamandan sıfat-fiile | Kazanım |
| **anlattıkları** | Kök ve çoğul çözümlemesi değişti. B, anlat- kökü ile çoğul ve 3. tekil iyelik seçti. | Kazanım |
| **çok** şeyler | Zarftan belirleyiciye | Kazanım |
| **karşı** tepkiden | Edattan sıfata | Kazanım |
| **Düzce** | Sıfattan özel ada | Kazanım |
| **istedikleri** takdirde | Sıfat-fiilin sıfat yolundan çoğul ad yoluna | Kayıp |

İki işaretle adayları ayrışan 105 örnekte A 98, B 99 eşleşme verdi. 16 “-madan / -meden” örneğinde iki kol da 14 eşleşmede kaldı. 89 “-CA” görünümünde 84’ten 85’e çıkıldı. Tek değişiklik Düzce. Burada “-ce” özel adın son harfleri. Bu örnekten üretken bir -CA ek kuralının öğrenildiği çıkarılamaz. Yeni yazımlardaki 1.092 → 1.093 ve sözlükte bulunan yeni köklerdeki 80 → 81 de aynı Düzce konumundan geliyor. Bu kazanımı bir kez sayıyoruz.

Üç rolde 307 işaretli konumda 2 kazanım ve 1 kayıp var. Kaynağa göre Düzce ve geldiğince kazanıldı, ahmakça kaybedildi. “Elimden geldiğince” kaydındaki ikinci tekil iyelik hedefi ayrıca dil incelemesine değer. Kaynak etiketleri korundu. Kalan 20.620 işaretsiz konumda 7 kazanım ve 11 kayıp görüldü. B’de ortak sütunların ağırlıkları da yeniden öğrenildiği için ek işaret bulunmayan sözcüklerde karar değişebiliyor.

## Önceki kararlar ve sonraki adım

- P541 kuralının kaybettiği 83 eski seçici doğrusunun tümü A ve B tarafından korundu.
- Yalnız P541 kuralının doğru bulduğu 17 konumda A 0, B 1 eşleşme verdi. Kazanım “getirecek”. O konumda iki işaret de yok. Kalan 16 örneği iki kol da kaçırdı.
- 908 kayıtlı konumun 699’unda sıralama yapıldı. A 671, B 672 eşleşme verdi. 209 tek adaylı konum başarıya eklenmedi. Kontroller kendi rollerinin içinde sayıldı.

### P544 önerisi

Kayıtlı ağırlıklarla, yeniden eğitim yapmadan, B’de ek sütunların puan katkısını ortak ağırlıkların değişiminden ayıralım. Aynı adaylar üzerinde B’nin ek sütunları açık ve kapalı puanlarını karşılaştırmak, özellikle Düzce ve diğer iki işaretli kararın neden değiştiğini gösterebilir. İşaretsiz 18 değişikliği kontrol olarak izleyelim. Bu yöntem ek sütunların puanlama anındaki etkisini ayırır. Özellikler baştan çıkarılsaydı öğrenmenin nasıl değişeceği ayrı bir sorudur.

Koşu ve inceleme sırasında üretim sürümü değişmedi. İnceleme 5.250 kaynağı, 18 paket dosyasını, 15 çıktıyı, 28 sınamanın kayıtlarını ve 36 grubun karar sayımlarını doğruladı. İnceleme sırasında eğitim tekrarlanmadı. A2 kalibrasyonu yapılmadı ve kapalı TEST açılmadı.
