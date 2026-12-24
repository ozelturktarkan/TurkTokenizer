# P533 · Yöntem ve ölçüm

## Kapsam

Temel seçim P532 koşusu `20261222T191736517757Z` içindeki `ek32` yoludur. Hazırlık, önceki makbuzu, inceleme eklerini, TRAIN girdilerini ve paket dosyalarını özet değerleriyle sabitler. Koşu P21 kilidini doğrular. 27.512 cümlede 364.498 birimin sırası denetlenir. 295.907 uygun konumun 11.613’ü ana alanda, 284.294’ü dış karşılaştırmadadır. Önceki kararlar bütün kayıtlı alanlarıyla eşleşmelidir.

K02.2 ve K04.2 için geçerli, tek bir P532 önerisi varsa kurallar çalışır. 4.483 ve 1.345 konumun toplamı 5.828’dir. Çoklu, çelişkili ve sessiz kararlar sabit kalır. Aynı cümledeki yeni seçimler birbirini beslemez. Karar işlevi kaynak yolunu, hangi adreste hata bulunduğunu, başarı durumunu ve dört fark grubunu almaz. Kısıtlı bir aday kümesi verilirse yeni seçim o küme içinde olmalıdır.

## Dört kuralın karşılaştırılması

| Koşul | Aranan kanıt |
|---|---|
| `ek32` | P532’nin yeniden hesaplanan seçimi |
| `eksiz33` | Eksiz biçim, ön niteleyici, iyelikli baş, yalın adın farklı çekimlerdeki desteği |
| `ekli33` | İsim-fiil veya sıfattan ad türetimiyle dış çekimin aynı yolda bulunması, sınırlı geniş zaman karşılaştırması |
| `tur33` | Aynı kökte adlaşmış sıfat, eylem adı, zamir veya ad yüklemi |
| `hal33` | Aynı kök ve iç çekimde üçüncü tekil iyelik ile belirtme, tamlayanın fiilimsiye bağlanma olasılığı |
| `dar33` | Yalnız güçlü kanıtlı tek rakip |
| `ek33` | En yüksek kanıt düzeyindeki tek rakip |

Her kuralın tek başına etkisi aynı temel öneriyle karşılaştırılır. En yüksek düzeyde iki farklı aday kalırsa ya da uygun kanıt bulunamazsa P532 korunur. Düzeyler kural önceliğidir, olasılık değildir. Karar gerekçeleri ve rakip anahtarlar izlere yazılır. Yeni anahtar üretilmez.

P526 komşuluk sınırlarıyla solda ve sağda en çok ikişer sözcük okunur. Örneğin “Al’ın kamyonu sürmesini” yapısında sağdaki eylem adı ve iyelik aynı adayda aranır. Araya tek açık zarf girerse bu kanıt zayıf sayılır. Edilgen fiilimsi bu bağ için yeterli sayılmaz. “İçin” sonrasında görülen bir sözcük yalnız bu komşulukla iyeliğe çevrilmez. Kısa pencere uzak bağı çözmeyebilir. Bir adın yerleşik anlamı ile üretken türetimi aynı yüzeyde yarışabilir. Bu yüzden yeni önerilerin mevcut doğru yollara etkisi ayrıca ölçülür.

## Puanlama ve denetim

Karar izleri kapandıktan sonra P435 kaynaklarıyla puanlama yapılır. Önceki 481 uyuşmazlıkta önce kök, ardından başlangıç ve bitiş türleri, sonra ek zinciri karşılaştırılır. Kök farklıysa kaynakta ek bulunmasına göre iki grup ayrılır. Ek zinciri grubunda 106 iyelikten belirtmeye, 16 belirtmeden iyeliğe fark vardır. Dört ölçüm grubu ayrık, dört kuralın etki alanları örtüşebilir.

- Ana alanda 7.632 puanlanabilir tek önerinin 6.766’sı eşleşiyor. Yeni sayı, 6.766 üzerine kazanımlar eklenip kayıplar düşülerek doğrulanır. Başka bir yanlışa geçiş ayrıca görünür. Kaybı gizlemek için tek öneri sessize veya çokluya çevrilmez.
- 18 aday eksiğinde yedi tür, altı yol ve beş kök eksikliği vardır. Etkin alana girerler, seçici doğruluğu hesabına girmezler. İki eski gelecek kök eksiği ayrı izlenir.
- 1.014 gelecek konumunda 639 eşleşme, 373 açık uyuşmazlık ve iki aday eksiği sabittir. Önceden işaretlenmiş 78 konumun 52’si açıktır. İki “bakacak” kaydı aynı seçim ve farklı kaynak yollarıyla korunur.
- 373 açık konum bütün kalan yanlışları temsil etmez. Başlangıçtaki 866 uyuşmazlığın diğer 12’si bu kontrol ile 481 odağının dışındadır. Sekiz eski etiket şüphesi odağın alt kümesidir. Kaynaklar yeniden etiketlenmez.
- 100 çelişki, 1.834 kişi, 41 zarf, 257 panel eşleşmesi ve 17 eski risk tekrar kontrol edilir. Kontrol kümelerinin kesişimleri vardır. Rapor tüm koşullarda korunan doğruları, olası zararları ve çözülemeyen örnekleri gösterir.

Sonuçlar mevcut TRAIN üzerinde geliştirme gözlemidir. Koşunun tamamlanması yeni kuralların kabul edildiği anlamına gelmez. Üretim ve eğitim kararı değişmez.
