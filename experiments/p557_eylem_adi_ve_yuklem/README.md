# P557 · Eylem adlarında türetim, çoğul, iyelik ve yüklem

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · Ön kayıt (yerel kayıt) · [P556 incelemesi](../p556_kosul_kisi_ve_obek/KOSU-INCELEMESI.md)

**BASLAT.cmd** tek yerel CPU koşusu başlatır. İlerleme status.json dosyasına, günlük runs içindeki koşunun run.log dosyasına yazılır. Öneriler makbuzla kapandıktan sonra aynı hazırlıkla yeniden açıldığında korunur. Tamamlanınca SONUC.md ve BAGLANTILAR.md yayımlanır. COMPLETE yalnızca ölçüm ve dosya doğrulamasının bittiğini gösterir.

## Kapsam

P556’nın 27.512 TRAIN cümlesinden çıkardığı 109 ham geçişin tümü aynı kurala verilir. Girdi paketi bağlam, işaret, adres ve belgeyle sınırlıdır. Karar yordamına adres, hangi grubun ölçüleceği veya kaynak yolu verilmez. Öneriler kapandıktan sonra 42 eylem adı ile diğer 67 geçiş ayrılır. İlk grup 41 cümlede “halinde” öncesinde 18 ve “durumunda” öncesinde 24 kayıt içerir. Diğer 67 kayıt bağımsız olumsuz etiket sayılmaz.

| Küme | Sayı | Ölçüm |
|---|---:|---|
| Doğrudan iyelikli eylem adı | 36 | Fiil kökü ve çatıdan eylem adına giden tam zincir |
| Çoğul eki bulunan | 3 | Adın çoğulu ile iyeliğin kişisi ve sayısı |
| Ad kökünden fiilleşen | 2 | Ad ve sıfat köklü rakip yollar |
| İyeliksiz “Çakışma” | 1 | İyelikli koşul dalının kapalı kalması |

Her adayda fiilleşme, çatı, yeterlik, olumsuzluk, VN_MA, varsa sayı ve iyelik tek yol üzerinde aranır. Belirtme okuması iyelikle karıştırılmaz. Birden çok kök veya iyelik kaldığında bunlar saklanır. Yüklemin kişisi ayrı öznesi olabilen koşul adının sahibini zorla belirlemez. Kaynak yolunun bulunması, tek kök, tek sayı ve tek iyelik ayrı raporlanır.

## Bağ beklentileri

beklentiler.json önceden kaydedilmiş ajan taslağıdır. P556 sonuçları ve cümleler incelenerek hazırlanmıştır. Bağımsız insan etiketi veya genelleme ölçümü yerine geçmez.

- 37 örnekte açık yüklem konumu aranır. Bağlaçla ayrılan üç bağlamda ilk yargı esas alınır. Önceki farklı yargının alternatif olarak kalıp kalmadığı ayrıca sayılır.
- Beş durumda erteleme izlenir. İki numaralı başlık, bir ad tanımı, açık alıntı ve iyeliksiz kontrol. Erteleme, o cümlede hiçbir fiil olmadığı anlamına gelmez.
- 64 birimlik sağ pencerede işaret, virgül, kısa kapalı alıntı, başka bir koşul, eşgüdüm, ek fiil ve çekimli son sözcük incelenir. Ham yazım korunur. Kayıtlı kaynağın çekim yoluna erişilemediğinde yanlış seçim, aday yokluğu ve konum uyuşmazlığı ayrı sütunlarda görülür.
- P556’nın 25 eski yol uyumu, 16 bağsız konumu ve bir uyuşmazlığı ayrı tablolarda izlenir. “Etmektedirler” için P21’de bulunmayan tam yol bir ertelemeyle düzeltilmiş sayılmaz.

## Koruma ve dosyalar

22 doğal seçimin, önceki 17 kazanımın, 146 kontroldeki 142 eşleşmenin ve 515 paneldeki 489 eşleşmenin kayıtlı P556 kararlarıyla uyumu karşılaştırılır. Panelde iki başlangıç için tam anahtarlar ve ID dizileri denetlenir. P557 yeni bağ izini ayrı tutar ve mevcut seçiciyi değiştirmez.

Koşu dizinindeki bag_42.tsv konum ile tam yolu, ek_yollari.tsv aynı sözcüğün adaylarını, bag_izleri.json ham önerileri gösterir. acik_16.tsv, uyusmazlik_1.tsv, koruma_25.tsv ve diger_67.tsv ayrı inceleme tablolarıdır. sonuclar.json içindeki action ve replay alanları P557 sonuçlarıdır. Önceki deney tabloları karşılaştırma için aynı koşu dizininde yeniden üretilir.

P21, P185 ve P543 A kayıtları sabittir. Eğitim, A2 kalibrasyonu, etiket değişikliği, kapalı TEST kullanımı ve üretim uygulaması yok.
