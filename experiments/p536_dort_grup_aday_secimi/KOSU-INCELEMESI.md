# P536 · Dört grupta aday seçimi

**Koruma hedefi için dar koşulu (`dar36`) öneriyorum.** P535’in dört ana daldaki 6.884 kaynak eşleşmesinin tamamını korudu ve 34 yeni eşleşmeyle 6.918’e ulaştı. Geniş ortak koşul (`ek36`) 50 kazandı, 5 kaybetti ve 6.929’a ulaştı. İki seçim de araştırma kaydıdır. Üretime aktarım yapılmadı.

[Koşu raporu](SONUC.md) · [42 çıktının makbuzu](runs/20261222T215914338807Z/receipt.json) · Karar farkları (yerel kayıt) · Dar koruma (yerel kayıt) · Önerilen inceleme (yerel kayıt)

## Karşılaştırma

| Ölçü | P535 | P536 dar | P536 geniş |
|---|---:|---:|---:|
| Eski 6.884 konumda korunan | 6.884 | 6.884 | 6.879 |
| Yeni eşleşme | 0 | 34 | 50 |
| Kayıp | 0 | 0 | 5 |
| Dört ana dalda eşleşme | 6.884 | 6.918 | 6.929 |
| 7.632 puanlanabilir tek öneride kaynak uyumu | %90,20 | %90,64 | %90,79 |
| İlk 363 konumdan açık kalan | 363 | 329 | 313 |
| K02.2 ve K04.2’de kayıplar dahil açık | 363 | 329 | 318 |
| Dört ana dalda açık | 748 | 714 | 703 |
| Puanlanamayan 18 konumda değişim | 0 | 0 | 1 |

P535’in 28 kazanımının tamamı iki koşulda da korundu. 27.512 cümledeki 295.907 uygun TRAIN konumunda, 5.828 etkin adres dışında yeni seçim farkı yok. 100 çelişki ve 373 eski kontrol değişmedi. Kişi, zarf ve risk sayaçları başlangıçla aynı kaldı. P536 raporundaki “Ortak” satırı geniş koşuldur.

## 363 kaynak yolu

| Önceki durum | Adres | Önerildi | Seçime girdi | Dar eşleşme | Geniş eşleşme |
|---|---:|---:|---:|---:|---:|
| Eski seçenek | 37 | 37 | 21 | 14 | 21 |
| İnceleme önerisi | 93 | 93 | 0 | 0 | 0 |
| K02.2 öneri eksiği | 139 | 95 | 15 | 12 | 15 |
| K04.2 öneri eksiği | 94 | 71 | 15 | 8 | 14 |
| Toplam | 363 | 296 | 51 | 34 | 50 |

67 kaynak yolu öneri dışında kaldı. 245 yol yalnız incelemeye girdi. 51 yol seçim için yeterli kanıt aldı. Geniş koşulda bu 51 yolun 50’si seçildi. “Kuran’ı” örneğinde `kuran + CASE_ACC` ile `kura + POSS_2_SING + CASE_ACC` aynı düzeyde kaldığı için önceki iyelikli seçim korundu. 363 konumun aşamaları (yerel kayıt)

**93 inceleme önerisinde hiçbir kazanım yok.** İki “tetikleyicinin görevi çalıştırmasıdır” örneğinde (2.1.361/16, 2.1.365/18) sağdaki yol `çalış + VOICE_CAUS + VN_MA + POSS_3_SING + COP_GENERAL + AGR_3_SING`. [P533’teki fiilimsi denetimi](../p533_kok_tur_ve_hal/bag.py) son türü ADJ veya NOUN olan yolları kabul ediyor. Ek fiil yüzünden bu iki yol VERB ile bitiyor. P536 bağlam kaydında (yerel kayıt) bu nedenle eylem adı ve ettirgenlik işaretleri kapalı. Bu bulgu iki konumla sınırlı.

## Dar ve geniş koşulun ayrıldığı 24 adres

Dar koşulun kazandığı 34 eşleşmenin tümü genişte de var. Geniş koşuldaki 24 ek değişim dört gruba ayrılıyor.

- **16 ek eşleşme** içinde altı zamir kullanımı yer alıyor. Kazanımların ikisi “bunu” biçiminin aynı yakın bağlamdaki ayrı adresleridir.
- **5 kayıp** iki arayüz komutunda ve üç türetim kararında oluştu. “Devam’ı” ve “Son’u” örneklerinde `devam` ve `son` yerine `deva` ve `so` seçilip son harf iyelik sayıldı. İki “olasılıkla” ile “hastalığınız” örneğinde sıfattan türetimin yerine doğrudan ad kökü seçildi. Kayıplar (yerel kayıt)
- **2 farklı yanlış** “iki restoranın özelliği” ile “Kitabın özelliği” örnekleridir. Doğrudan ad kökü kaynakla uyumlu hâle geldi. İyelik ve kaynakta işaretlenen belirtme arasındaki uyuşmazlık sürdü. İki adres (yerel kayıt)
- **1 puan dışı değişim** “sorumluluğu” örneğinde gerçekleşti. Kaynak adayındaki tür eksikliği (`pos_gap`) nedeniyle bu değişimi kazanıma veya kayba katmadım.

### Kaynak yorumu

İnceleme için işaretlenen dört adres (yerel kayıt) ajan taslağıdır. “Toprak bir kaptan yiyor” örneğinde iki koşul da kaynakla eşleşen “kaptan” adını seçti. Bağlam “kap + tan” ayrılma okumasını destekliyor. “Onun Venüs’ü ile sizin Mars’ınız” örneğinde geniş koşul belirtmeyle kaynak eşleşmesi kazandı. Paralel tamlayanlar iyelik okumasını destekliyor. İki “özelliği” örneğinde de açık tamlayanlar iyeliği destekliyor. Bu yorumlarla etiketleri veya sayıları değiştirmedim.

## P537 için öneri

28 ayrı adres (yerel kayıt) içinde 24 koşul farkı, “Kuran’ı” eşitliği, iki “görevi” ve “kaptan” kontrolü var. Dört grubu aynı deneyde incelemeyi öneriyorum. On ad ve türetim kararı, beş kesmeli biçim, on başka kazanım ve üç bağlam kontrolü. İlk 24 adresin içinde yer alan “sorumluluğu” puan dışında tutulmalı. Korumada dar koşulun 6.918 eşleşmesi, ek kazanımda geniş koşulun getirdiği 16 konum izlenebilir. 6.934 sayısı iki listenin birleşimidir, henüz tek bir koşulda ölçülmüş sonuç değildir.

Kullanıcı koşusundaki 76 sınama geçti. Kayıtlı sonuçların makbuzu, adresler ve sayaçlar kontrol edildi. Tarama veya eğitim başlatılmadı. Yüzdeler mevcut TRAIN verisindeki dört ana dalın puanlanabilir tek önerileriyle sınırlıdır. Bağımsız doğruluk veya görülmemiş sözcüklere aktarım ölçülmedi.
