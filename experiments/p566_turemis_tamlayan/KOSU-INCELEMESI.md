# P566 · “Yarışmasına” için yanlış kabul engellendi

[Koşu raporu](SONUC.md) · Değişen tek karar (yerel kayıt) · 752 konum (yerel kayıt) · Kalan yanlış kabuller (yerel kayıt) · [İnceleme sayımları](kosu_incelemesi.json) · [Doğrulama kaydı](kosu_inceleme_makbuzu.json)

**P565’e göre tek çıktı değişti.** “Güzellik yarışmasına girecek” içindeki “yarışmasına” P185’in BPE kimliklerine döndü. 28.449 konum aynı kaldı. Doğru kaybı ve yeni yanlış kabul yok.

## Hedef ve sınır

Sol sözcükte “güzel” sıfatından -lik ile “güzellik” adı türemiş. P565 tamlayanı denetlerken ad kökü aradığı için bu kanıtı kaçırmıştı. Donmuş doğal sıklıklarda “yarışma” iki kez eksiz ad olarak kayıtlı. Seçili fiil yolu bu yazımda gözlenmemiş. P566 iki kanıtı birlikte kullandı.

Kaynak “yarışma + sı + na” çözümünü istiyor. P21 aday listesi yalnız “yarış + ma + sı + na” yolunu içeriyor. DEV/3.139.193/80:91 adresinde P565’in yanlış kabulü engellendi. BPE çıktısı doğru morfolojik kabul sayılmadı. Aday eksikliği sürüyor.

## Kuralın kapsadığı örnekler

| Grup | Konum | P566 doğru | P566 yanlış | Belirsiz | BPE | P565 ile aynı |
|---|---:|---:|---:|---:|---:|---:|
| Üçüncü tekil iyelik ve yönelme | 32 | 28 | 0 | 0 | 4 | 31 |
| Diğer eylem adları | 720 | 533 | 7 | 19 | 161 | 720 |
| Toplam | 752 | 561 | 7 | 19 | 165 | 751 |

Kural yalnız P185’in BPE’ye gönderdiği ve P565’in kabul ettiği eylem adlarını geri çevirebilir. 752 konumun beşi bu koşulu karşıladı. “Konuşmamaya”, “korkmamasını”, “öğrenmen” ve “alman” sözcüklerindeki doğru kabuller korundu. Kalan 747 örnekte bu müdahale kapalıydı. Grup dışındaki 27.698 konumun tamamı aynı kaldı.

Yedi eski yanlışın dördünde kaynak yol adaylar arasında yok. Bunlar “ödemesiyle”, “şişirmeyi”, “görünmemesi” ve “dönüştürme”. “Olmaları”, “verme” ve “alınması” örneklerinde doğru aday var. Yedisi de P185’ten gelen kabuller.

## Adres ve çıktı kimlikleriyle koruma

| İzlenen sonuç | DEV | P225 web | Korunan |
|---|---:|---:|---:|
| P565 doğru kabulü | 19.563 | 2.458 | 22.021/22.021 |
| P185’e ek kazanım | 41 | 5 | 46/46 |
| P565’te geri alınan doğru | 41 | 1 | 42/42 |
| P185’in yanlışını önleyen BPE kararı | 10 | 7 | 17/17 |

İkinci ve üçüncü satırlar ilk satırın içindedir. P185’in 21.975 doğru kabulü aynı kaldı. P185’e göre tam yolda net 46 ek doğru kabul, 17 daha az yanlış kabul ve 29 daha az BPE dönüşü var. P564 bağlamın eklediği dört yanlışın tamamı artık P185’in BPE yolunda. “Yarışmasına” P185’te zaten BPE’de olduğu için P185’e göre 17 engellemeye eklenmez.

Panelde P545 adayları ve P563 kimlikleriyle 489/489 tarihsel öneri doğrulandı. 484 çıktı beklenen kimliklerle doğru kabul edildi. “Yerindedir”, “kaybettiği”, “gönderdiğin”, “kazandığın” ve “Katılmayan” BPE’de kaldı. Panelin diğer 26 konumunda yanlış kabul sürüyor. 515 adresin tamamı P565 ile aynı.

## Sonraki inceleme için arşiv bulgusu

P566’nın kalan 398 yanlış kabulü P185’ten geliyor. Bunların 145’i DEV, 253’ü P225 web verisinde. Aşağıdaki gruplar kayıtlı P185 yolunun kaynakla ilk ayrıldığı noktayı gösterir.

| Ayrım | Konum |
|---|---:|
| Doğru aday eksik | 99 |
| Aday var, kök metni farklı | 76 |
| Aday var, kök metni aynı, kökün sözcük türü farklı | 120 |
| Aday var, kök metni ve türü aynı, yolun devamı farklı | 103 |

P563 kayıtlarında P185, A ve B aynı 397 konumda aynı aday anahtarını seçmiş. Kabuller ve retler farklılaşabiliyor. Tek istisna webdeki “ister” örneği. A kolu kaynakta verilen bağlacı önermiş, iki yeni kolun güven kapısı da BPE’ye dönmüş. Kayıtlı seçenekler arasında çoğunluk oyu bu örneği de kurtaramıyor.

Bir sonraki incelemede 299 adaylı konumda doğrudan aday ve bağlam farklarına, 99 eksik adayda yanlış kabulün nasıl önlenebileceğine bakılması önerilir. Bu ayrım ölçüm içindir. Gerçek kararda kaynak etiketi bilinmez.

## Doğrulama kapsamı

20261223T222438493711Z koşusunun 885 kaynağı, 13 paket dosyası, 18 çıktısı ve 47 kayıtlı ön sınaması kontrol edildi. Bu inceleme mevcut dosyalardan yapılan ajan değerlendirmesidir. Yeni koşu, eğitim, kalibrasyon, üretim değişikliği veya kapalı TEST erişimi yok. Sonuçlar geliştirmede kullanılan DEV ve P225 kapsamındadır. Kuralın başka örneklerdeki başarısı henüz bilinmiyor.
