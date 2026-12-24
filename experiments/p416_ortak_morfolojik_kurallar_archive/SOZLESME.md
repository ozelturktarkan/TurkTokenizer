# P416 · Ortak karar sözleşmesi

[Kural kitabı](KURALLAR.md) · [Bildirimler](kurallar.json) · [Salt okunur Python bileşeni](ortak.py) · [Kontroller](KONTROLLER.md)

Bu bileşen hazır P21 anahtarları ile **dışarıdan verilen** bağlam işaretlerini karşılaştırır. İşaretlerin ham metinden çıkarılması ve model başarımının ölçülmesi ayrı çalışmalardır. Bileşen çağrısı P21 üretim girişinde yer almıyor.

## 1. Girdi

`Rules().review(position, keys, evidence, unresolved=(), source="Ana TRAIN")` biçiminde kullanılır. Python modülü aynı dizindeki kuralları ve iki kontrol listesini okur.

- `position` arşivin tam konum kimliğidir. Yalnız kontrol ayrımı ve izleme içindir. 55 adresin kaynak başlığını değiştirmek bu ayrımı kaldırmaz. Yeni veri kümesinde aynı yerel numaralar kullanılıyorsa yeni adreslere veri kümesi öneki ver.
- `keys` aynı sözcük için mevcut kanonik anahtar dizgileridir. Her birinin yapısı `[kök, başlangıç türü, [[olay, tür], …], son tür]`. Adayları ve fiziksel parçaları çağıran katman sağlar ve saklar. Bu arayüz verilen listenin P21 kökenini kendi başına doğrulamaz.
- `evidence` bir hedefe ilişkin açıkça doğrulanmış işaretlerden oluşur. [Kural kitabındaki](KURALLAR.md) satırlarda gereken işaretler yazılıdır. Bir işaretin bulunmaması tersinin doğru olduğunu göstermez. Bilinmeyen işaret hata verir.
- `unresolved` anlamı değiştirebilecek açık sorunların kısa adlarıdır. Örneğin iki olası tamlayan, çözülemeyen alıntı sınırı veya çelişkili kök kanıtı bu listeye girer. Liste doluysa bileşen tercih üretmez.
- Veri bölümü, konum numarası, kaynak etiketi, P15 hedef dizini, önceki ajan kararı, A3 seçimi ve A2 kabulü dilsel işaret olarak kullanılamaz. Belge içi hitap biçimi kullanılacaksa ham yazımdan türetilmelidir.

## 2. İşaret nasıl verilir?

1. Sözcüğün bulunduğu ham aralığı, korumalı alanları, yan cümleyi ve alıntı sınırlarını koru. Yazımı düzeltmek yeni bir varsayım doğurur.
2. Hedefin görevini belirleyen başı ve gerekirse rakip başı işaretle. Sözcüğü izleyen ilk fiil ile yerel yüklem farklı olabilir. Eşgüdümde baş paylaşımını ayrıca denetle.
3. Her işareti somut bir gözleme bağla. `hedef_belirtili_nesne` için hangi fiilin hangi nesnesinden söz edildiği açık olmalı. Yüzeyde -ı görünmesi bu işareti doğrulamaz. `once_kapsami_dogrulandi` için zaman sözü gerçekten hedef eylemi kapsamalı. `ad_tekil_kanitli` için sahibin kişi sayısı tek başına kanıt sağlamaz.
4. Gövde ve ekleri hazır adaylar üzerinden karşılaştır. Gövde tercihinin bağımsız dayanağı yoksa yalnız işlevi kaydet. Örneğin, işlem adı okuması tanımla- ile tanım + la- arasındaki seçimi kendiliğinden çözmez.

Bu semantik işaretler henüz elde üretilen önkoşullar. Bağlamı çözümleyen bir modelin başarısı gibi yorumlanamazlar.

## 3. Birleştirme

Bir dalın `requires` listesindeki bütün koşullar sağlandığında o dal etkinleşir. Aday koşullarının anlamı aşağıda.

| Alan | İşlem |
|---|---|
| root, final | Başlangıç veya bitiş türü verilen kümeden biri olmalı. root burada kök türüdür. |
| has | Bütün olaylar bulunmalı. |
| any | En az bir olay bulunmalı. |
| none | Bu olayların hiçbiri bulunmamalı. |
| seq | Olaylar yazıldığı sırada ve bitişik gelmeli. |
| Boş match | Yalnız ilişki notu verir. Adayları daraltmaz. |

Etkin dalların aday kümelerinin kesişimi alınır. Kartların sayısı, sürümü ve aynı örneğin kaç defa geçtiği sonucu ağırlıklandırmaz. G01–G05 denetimleri oy kullanmaz. Ham metin, kapsam ve kanıtın doğrulanması dış katmanın sorumluluğundadır.

**Örnek akıl yürütme.** “Tekel’in içki bölümünü … satmak” içinde satmak fiilinin nesnesi bölümünü. İyelik ile dış belirtme hâli birlikte gerekir. K03 iyelikli başı, K04 belirtme hâlini sınırlar. İkisinin birlikte etkin olması yalnız her iki ilişkiyi taşıyan yolları bırakır. Hangi kişinin iyeliği olduğu hâlâ çözülemiyorsa K05 için ek kanıt gerekir.

**Karşı örnek.** “Bu bölümü seçin”de nesne bağı açık olabilir, ama “bu” bir tamlayan belirtmez. “Evin o bölümü”nde ise “evin” bir iyelik bağı kurar. Birinci örneğin kararını ikinciye taşımamak gerekir.

## 4. Çıktı

| Durum | Anlamı |
|---|---|
| control_only | Yazım veya eski aday eksikliği kontrolü. Dal çalıştırılmaz. |
| no_candidates | Aday listesi boş. Seçici hatası çıkarılmaz. |
| unsupported_reading | Etkin bir dalı karşılayan mevcut yol yok. Dal kimliği saklanır. Eksikliğin nedeni ayrıca denetlenir. |
| abstain | İşaret yetersiz, yalnız ilişki gözlenmiş, adaylar çelişiyor, birden çok yol kalıyor veya açık sorun bildirilmiş. |
| draft_only | Tek uyumlu anahtar kaldı. Bu yalnızca bir ajan taslağıdır. |

`compatible` verilen adaylardan alınır. Birden çok yol kaldıysa sıra herhangi bir üstünlük belirtmez. Sonuçta otomatik kabul ve eğitim değişikliği yok. P21 kimliği, A3 sıralaması ve A2 güven kararı değişmez.

## 5. Kapsam sınırı

19 ailedeki 62 dal, kartların ortak yapısını ifade eden başlangıç sözleşmesidir. Her kartın bütün ayrıntılarını kapatan bir dilbilgisi iddiası yok. Herhangi bir dalı geçmiş etiketler üzerinden başarı testine dönüştürmedim. Bağımsız ölçüm için tasarımda kullanılmamış ve örtüşmesi kontrol edilmiş belge gerekir.
