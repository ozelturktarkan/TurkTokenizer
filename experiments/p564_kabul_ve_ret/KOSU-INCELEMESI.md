# P564 · Hangi kararlar iyileşti, hangileri kaybedildi?

[Koşu raporu](SONUC.md) · Değişen 112 karar ve bağlamları (yerel kayıt) · [İnceleme sayımları](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**Dar kural net 18 doğru kazandırdı ve yanlış kabul sayısını 5 azalttı. Bağlam kuralı net 4 doğru kazandırdı ve yanlış kabul sayısını 13 azalttı.** Her iki kural da bazı eski doğru kabulleri BPE’ye gönderdi. P185 deney tabanı, P21 kararlı sürüm olarak korunuyor.

## 28.450 konumda P185 karşılaştırması

| Ölçüm | P185 | Dar | Bağlam |
|---|---:|---:|---:|
| 66 fırsattan kazanılan | 0 | 31 | 46 |
| 110 yanlış kabulden engellenen | 0 | 6 | 17 |
| 110 içinde kalan yanlış | 110 | 104 | 93 |
| 21.975 doğru kabulden aynı kimliklerle korunan | 21.975 | 21.962 | 21.933 |
| 4.218 ortak ret içinde korunan | 4.218 | 4.205 | 4.176 |
| Eski doğrudan BPE’ye giden | 0 | 13 | 42 |
| Yeni yanlış kabul | 0 | 1 | 4 |
| Toplam doğru kabul | 21.975 | 21.993 | 21.979 |
| Toplam yanlış kabul | 415 | 410 | 402 |
| Belirsiz kabul | 1.297 | 1.297 | 1.294 |
| BPE | 4.653 | 4.640 | 4.665 |

Her kolda 110 bölünmüş konum da var. Engellenen yanlışlar BPE’ye döndü. İki kural P185’in A3 seçimini sabit tuttu. Bütün doğru kayıpları 258 hedefin dışındaki 4.218 konumdan geldi. Hedefleri tek başına değerlendirmek bu maliyeti gizlerdi.

Dar kuralın 51 karar değişikliği bağlam kuralının 112 değişikliğine aynı kimliklerle dahil. Bağlamın 61 ek değişikliğinde 15 yeni doğru, 29 eski doğru kaybı, 11 ek yanlış engelleme, üç ek yanlış kabul ve üç belirsiz kabulün BPE’ye dönüşü var.

## 66 fırsat ve 110 eski yanlış

- P185’in “verdiği”, “evini” ve “yönettiği” için seçtiği yol farklı. “konuşmalarını” ve “kaldığı” için eski engel korundu. Geriye aynı yoldan incelenebilir 61 konum kaldı. Dar kural bunların 31’ini, bağlam 46’sını aldı. Bağlamın kalan 20 fırsatı içinde bu beş sınır ve 15 ek kanıt eksiği bulunuyor.
- İki kuralın da kazandığı 26 konum “çok” zarfı. Dar kuralın 31 kazanımı altı farklı kökte, bağlamın 46 kazanımı 19 farklı kökte görüldü. “çok” dışındaki kazanımlar sırasıyla beş ve 20. Bu dağılım görülmemiş köklerde başarım kanıtı sağlamıyor.
- 110 yanlışın 79’unda referans yolu adaylar arasındaydı. Engellenen altı ve 17 yanlış bu gruptan geldi. Adayı eksik diğer 31 yanlış iki kolda da sürdü. Bağlamda böylece doğru adayı olan 62 ve olmayan 31 eski yanlış kaldı.
- 148 yeni kabul olasılığı içindeki 65 aday eksiğinde dar kural bir, bağlam dört yeni yanlış verdi. İkisinde de “sonraki” var. Bağlam ayrıca “yarışmasına”, “camiinde” ve “balıkçınıza” örneklerini kabul etti. Doğru adayın bulunduğu 13 riskli konumda ve dört belirsiz konumda iki kural da BPE’yi korudu.

“Daha sonraki turlarda” ve “11 Eylül'den sonraki durumunu” örneklerinde seçilen yol aynı. İlkinde kaynak “sonra”yı ad, ikincisinde ilgeç kökü ve adlaşma ile gösteriyor. İkinci yol adaylarda eksik. Bu farkı yalnız sözcük yazımından çözmeye çalışmak ilk doğruyu da riske atar.

## Kaybın kaynağı

| Bağlam kararının kayıtlı gerekçesi | Konum | Eski doğru kaybı | Yanlış engellendi | Belirsiz ret | Yeni doğru | Yeni yanlış |
|---|---:|---:|---:|---:|---:|---:|
| A ve B aynı rakipte, ek gerekçe yok | 28 | 25 | 0 | 3 | 0 | 0 |
| P546 ve en az bir seçici aynı rakipte | 19 | 13 | 6 | 0 | 0 | 0 |
| Gelecek zaman ve sıfat-fiil | 5 | 4 | 1 | 0 | 0 | 0 |
| Çekimli eylem adı, eğik hâl ve niteleyici | 11 | 0 | 0 | 0 | 7 | 4 |
| Geri kalan değişiklikler | 49 | 0 | 10 | 0 | 39 | 0 |

İlk satır yalnız “ortak rakip” gerekçesiyle kaydedilenleri kapsıyor. Başka bir kanıtla birlikte iki seçicinin anlaştığı kararlar kendi gerekçelerinde sayıldı. Tek başına bu gerekçeyi kullanmak 25 doğru kaybına yol açtı ve doğrulanmış yanlış engellemedi. Üç belirsiz tam yol “aksam”, “sandığın” ve “önler”. “sandığın” için kök referansı ise biliniyor ve P185 ile eşleşiyor.

19 konumun tamamı -DIK’li ad ve sıfat-fiil ayrımında. “Yeni ulaştığı otele” örneğinde kaynak adlaşma, “sanat dehasının ulaştığı zirve” örneğinde sıfat-fiil yolu gösteriyor. İkisinde de P185 aynı yolu seçti ve iki kural da reddetti. Birinde doğru kaybedildi, diğerinde yanlış engellendi. Bu ayrımın dilbilimsel yorumu ayrıca incelenmeli. Referanslar değiştirilmedi.

## Panel

| Denetim | P185 | Dar | Bağlam |
|---|---:|---:|---:|
| İlk 484 doğru kabulden korunan | 484 | 484 | 481 |
| Sonraki beş öneriden doğru kabul | 0 | 0 | 0 |
| 489 hedefte BPE | 0 | 3 | 8 |
| 489 hedefte kalan yanlış | 5 | 2 | 0 |
| Ayrı P546 önerisinde doğrulanan | 489 | 489 | 489 |

P546 için her hedefin kayıtlı aday anahtarı ve fiziksel kimlikleri P545 ve P563 ile denetlendi. Bu tek kontrolün sonucu üç sütun için ortak. Dar kural “kaybettiği”, “gönderdiğin” ve “kazandığın” yanlışlarını engelledi. “yerindedir” ve “Katılmayan” yanlış kaldı. Bağlam beşini de engellerken “şaşırmış”, “açabilecek” ve “alınır” doğrularını da kaybetti. Beş ek hedefte doğru kabule geçiş için seçici düzeyinde değişiklik gerekir. Panelin kalan 26 uyuşmazlığı iki kolda da sürdü. 515 panel konumunun 30'u 258 hedef içinde de yer alıyor.

## Kümelere göre net değişim

| Küme | Dar doğru | Dar yanlış | Bağlam doğru | Bağlam yanlış |
|---|---:|---:|---:|---:|
| DEV tam yol | +16 | 0 | 0 | −6 |
| P225 tam yol | +2 | −5 | +4 | −7 |
| P225 kök | −3 | 0 | −2 | −2 |

Webde 3.148 tam yol ve 3.788 kök puanlanabilir. Bu iki düzey örtüşür. Bir tam yol yanlış olsa bile kökü doğru olabilir. DEV’deki 36 belgenin 15’inde dar kural doğru sayısını artırdı, yedisinde düşürdü. Bağlam için bu sayılar 14 ve 11. Webde 512 belgenin ikisinde dar kural doğru tam yol sayısını artırdı, hiçbirinde düşürmedi. Bağlam beşinde artırdı ve birinde düşürdü.

## Öneri

P565’te ilk dört satırın 63 adresini tek deneyde ele alıp diğer 49 değişikliği karşılaştırma için tutalım. Öncelik “ortak rakip” gerekçesini tek başına kullanmanın etkisini ayırmak, ardından adlaşma ile sıfat-fiil retlerini ve dört aday eksikliğini ayrı ölçmek. Bu gruplar P564 sonuçları görüldükten sonra oluşturuldu. Karar için adres, grup veya kaynak yanıtı kullanılmamalı. Kuralların etkisini 28.450 konumda, 21.975 eski doğru ve 489 panel hedefiyle yeniden ölçmek gerekir.

## Doğrulama

20261223T215403547562Z koşusunun 809 kaynağı, 13 paket dosyası, 14 çıktısı ve 46 kayıtlı ön sınaması doğrulandı. 2.497 cümlede 28.065 sözcük birimine ait kayıtlar ile 28.450 kaynak konumu farklı sayım birimleridir. Sonuçlar mevcut DEV ve P225 geliştirme verileriyle sınırlı. Yeniden koşu, eğitim, eşik ayarı, kapalı TEST ve üretim değişikliği yapılmadı.
