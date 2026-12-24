# P444 · Algoritma çalışmasında ne kaldı?

18 Aralık 2026 · P443 sonuna kadar kaydedilen kanıtlar · 62 dalın tablosu (yerel kayıt) · Sayım verisi (yerel kayıt) · [Sayım yöntemi](sayim.py) · [P438 ölçütü](../p438_dal_denetimi_archive/YONTEM.md)

**1.315 kart 19 dil ailesinde 62 koşullu kural dalına bağlandı. 58 dal doğrudan sınama bekliyor. Dört dalın kısmi kanıtı var.** Tam otomatik olarak doğrulanmış dal sayısı sıfır. Bu nedenle dört dalın da açık soruları var.

## Hangi sayı neyi gösteriyor?

| Birim | Sayı | Açıklama |
|---|---:|---|
| Eski sözcük inceleme kuyruğu | 0 | P416 ve P417’deki eski form ve konum listesi kapandı. |
| Kural dalı | 62 | P416’da koşullar ve aday süzgeçleri tanımlandı. Tam otomatik bağlam çıkarımı ayrı bir iş. |
| Doğrudan kısmi kanıt | 4 | K03.1, K03.2, K04.2, K05.4 |
| Doğrudan sınamayı bekleyen | 58 | 22 yalnız sözdizimi, 25 hem sözdizimi hem anlam, 11 yalnız anlam veya gönderge |
| P444’ün izlediği eski ad çiftleri | 8 | Dört örnekte ikişer çift. Bu sayı dal toplamına eklenmez. |
| Ayrı kontroller | 3 ve 52 | Yazım önerileri ile eski aday eksikliği adresleri birbirinden ayrıdır. |

[Arşiv](../p416_ortak_morfolojik_kurallar_archive/SONUC.md) 81.643 adres içeriyor. Kart dayanakları bağlamlarla birlikte 67.629 farklı adrese ulaşıyor. Bunları yeniden sözcük sözcük inceleme kuyruğuna almadık. Aynı adres, kanıt veya işaret farklı dallarda geçebiliyor. Kart sayısından bekleyen sözcük, koşu veya süre çıkarılamaz.

## P438 sonrasında neler değişti?

Doğrudan sınama için dalın açıkça çalıştığı koşullu kayıt veya yapay dal sınaması arandı. Bir alt koşulu gözlemek bütün dalı çalıştırmaya yetmiyor. Tam doğrulama doğal metinde koşulların kendiliğinden çıkarılmasını, doğru ilişki veya yolun korunmasını ve karşı örneklerde hata riskinin ölçülmesini gerektiriyor. P438’in sınıflandırmasını bu ölçütle korudum. P439–P443’ten gelen ek kanıtlar tabloda ayrı sütunda.

- **K03.1 ve K03.2** aynı tamlamanın iki ucu. [P441](../p441_ad_zamir_ayrimi/KOSU-INCELEMESI.md) ve [P443](../p443_sen_se_uzak_bas/KOSU-INCELEMESI.md) ad ile zamir rekabetini ve iki uzak başı inceledi. P443’te 17 örnekten yalnız K2’de iki ayrı kişi uyumlu konum yarıştı. P444 bu boşluğu hedefliyor.
- **K04.2** için [P439](../p439_iyelik_kisi/KOSU-INCELEMESI.md) on, [P440](../p440_ozel_ad_iyelik/KOSU-INCELEMESI.md) bir kaynak çiftini geri getirdi. Önceden birlikte bulunabilen 161 çiftte koruma 150’den 161’e çıktı. Çoğul iyelik ve hatalı tamlayan riski açık.
- **K05.4** için yapay çoğul ve ilgi sınaması var. Doğal örnekte etkinleşme ve ikinci kişi rakibiyle karşılaştırma bekliyor.
- **K05.5, K04.3 ve K18.1** gibi komşu dallar için bileşen kanıtları arttı. Açık “senin” örneği örtük sahibin kimliğini belirlemiyor. [P442’deki](../p442_iyelik_hal_obek/KOSU-INCELEMESI.md) hâl beklentileri elle yazıldı. P443’ün öbek denetimi de her yan cümlenin sınırını kendiliğinden çıkarmıyor. Bu gelişmeleri yeni bir tam dal başarısı olarak saymadım.

## Sonraki ortak çalışmalar

[P417](../p417_baglam_isaretleri_archive/SONUC.md) 98 farklı işaretin 131 kullanımını eşledi. 12 işaretin yüzey ve adaylardan okunabileceği belirlendi. Geriye kalan işaret türleri 44 sözdizimi ve 42 anlam veya gönderge başlığı. Bir kısmının dar uygulamaları denendi. Bunlar 86 ayrı deney gerektirmiyor.

Yalnız sözdizimi isteyen 22 dalın 15’inde iki, yedisinde bir bağ kalıbı gerekiyor. Gerekli biçim koşulları sağlanabildiğinde bu yedi dalı beş ortak bağ üzerinden sınayabiliriz.

| Ortak bağ | Dallar | İlk karşılaştırma |
|---|---|---|
| Niteleyicinin ada bağlanması | K15.3, K16.2 | -CA ve gelecek zaman sıfat-fiili için ad başını fiilden ayır. |
| Ortak zaman sınırı | K11.1, K11.2 | Geniş zaman ikilemesinin iki üyesini aynı olayla ilişkilendir. |
| İşlem adı | K08.4 | Olumsuz eylem adı ile komut okumasını ayır. |
| Eylemler arası bağ | K13.6 | -maksızın / -meksizin biçiminin hangi yükleme bağlandığını bul. |
| Eylemin tarzı | K15.2 | -CA biçiminin eylemi mi, adı mı nitelediğini sınayacak karşı örnekler kullan. |

P444 sonrasında öncelik önerim, iyelik çalışmasındaki baş aramasını niteleyici ve ad ilişkisine taşıyarak K15.3 ile K16.2’yi birlikte sınamak. P444 sonuçları bu önceliği değiştirebilir. P444 değerlendirmesi henüz bu sayımda yok. Sayım bir eğitim ön koşulu veya bağımsız başarı ölçümü getirmiyor.
