# P521 · Dört dalın koşu incelemesi

**P522 için dar koşulu karşılaştırma temeli olarak öneriyorum.** Dar koşul 5.038 eski doğrunun 5.016’sını korudu ve 590 tek yanlışı doğrudan düzeltti. Çoklu öneriden doğru tek yola geçen 357 konumla birlikte net kazanç 925 doğru tek öneri oldu. Geniş koşul 219 ek doğru tek öneri getirdi, ancak 316 ek eski doğruyu kaybetti. Kullanıcının koruma hedefi açısından dar koşul daha uygun. Bu öneri üretim seçimini değiştirmiyor.

[Koşu raporu](SONUC.md) · 89 uyuşmazlık (yerel kayıt) · 947 yeni eşleşme (yerel kayıt) · Geniş koşula özgü farklar (yerel kayıt) · [İnceleme sayıları](kosu_incelemesi.json)

## 11.613 ana konum

| Ölçüm | P520 E | Dar | Geniş |
|---|---:|---:|---:|
| Kaynakla eşleşen tek öneri | 5.038 | 5.963 | 6.182 |
| Kaynakla uyuşmayan tek öneri | 2.192 | 1.669 | 1.280 |
| Değerlendirilebilir tek önerilerde uyum | %69,68 | %78,13 | %82,85 |
| Korunan eski doğru | 5.038 | 5.016 | 4.700 |
| Eski doğrudan yanlışa | 0 | 22 | 169 |
| Eski doğrudan ertelemeye | 0 | 0 | 169 |
| Tek yanlıştan doğruya | 0 | 590 | 956 |
| Tek yanlıştan ertelemeye | 0 | 0 | 224 |
| Çokludan doğru tek yola | 0 | 357 | 526 |
| Çokludan yanlış tek yola | 0 | 45 | 99 |
| Önceki çoklu listeden kaybolan doğru yol | 0 | 9 | 52 |
| Net doğru tek öneri artışı | 0 | +925 | +1.144 |

Yüzdeler kaynak yolu bulunan tek öneriler üzerinden hesaplandı. Çoklu listeden gelen 357 ve 526 yeni eşleşmenin hiçbirinde doğru yol E’nin kısa listesinde yoktu. Doğru aday donmuş P21 kümesinde zaten mevcuttu. Kural, bu adayı tekrar değerlendirdi. Yeni aday üretilmedi.

Geniş koşulun 394 ertelemesi 224 eski yanlış, 169 eski doğru ve bir ölçülemeyen tek öneriden oluşuyor. Bu nedenle yanlış sayısındaki düşüşün tamamı gerçek düzeltme olarak okunamaz.

## Dar koşuldaki 1.036 değişiklik

| Dal | Değişen | Tek yanlış düzeldi | Çokludan doğru | Eski doğru kaybı | Çokludan yanlış | Yanlıştan başka yanlışa |
|---|---:|---:|---:|---:|---:|---:|
| K02.2 · Tür adı | 389 | 325 | 50 | 1 | 2 | 11 |
| K16.2 · Gelecek sıfat-fiili | 4 | 4 | 0 | 0 | 0 | 0 |
| K15.3 · Niteleyen -CA | 570 | 201 | 307 | 13 | 43 | 6 |
| K04.2 · Yalın iyelikli baş | 73 | 60 | 0 | 8 | 0 | 5 |
| **Toplam** | **1.036** | **590** | **357** | **22** | **45** | **22** |

Dar koşulun değiştirdiği 1.036 kararın 947’si kaynakla eşleşti. 89 uyuşmazlığın 67’si yeni yanlış tek öneri, 22’si önceden de yanlış olan bir tek önerinin başka bir yanlışla değiştirilmesi. Ana grupta kalan 1.669 yanlış tek önerinin 1.580’i dar koşulda hiç değişmedi. 89 sayısı yalnız değişen kararları kapsar.

- K15.3, 89 uyuşmazlığın 62’sini içeriyor. 13 kayıp altı “yavaşça”, dört “hafifçe” ve üç “sıkça” konumunda. Kaynak türetilmiş yolu korurken dar koşul eksiz zarfı önerdi. “Açıkça” için kaynak ve öneri zarf türünde buluşabiliyor, ama kök ve ek zinciri farklı. Tam yol uyumunu yalnız sözcük türüyle değerlendirmek bu farkı gizler.
- K04.2’de kaybedilen sekiz eski doğru, yedi “tarihi” ve bir “fikri” örneği. “O günün tarihi olmasını” bağlamında dar koşul sıfatı seçmiş, kaynaktaki iyelikli ad yolunu kaybetmiş.
- K02.2’de tek eski doğru kaybı “tüm aktarım işlemi” bağlamında. Kaynak birinci tekil iyelikli yolu, dar koşul eksiz “aktarım” adını kullanıyor. Bu konum kaynak etiketi açısından da incelenmeli.
- K16.2’de dört değişiklik de doğru. Sadece dört örnekten genelleme çıkarılamaz.

**Kaynak tutarlılığı ayrıca incelenmeli.** “Kulübün resmi sitesinde” (`3.110.14/24`) için kaynak sıfatı, “kulübünün resmi sitesinden” (`3.220.53/5`) için belirtme hâlindeki “resim” adını seçmiş. “Bir resmi görüntülemek için resmi çift tıklatın” (`2.1.977/10`) ise nesne kullanımına karşılaştırma sunuyor. Kaynakla uyuşmamak tek başına dilbilimsel hata kanıtı değildir. Hiçbir etiket değiştirilmedi.

## Geniş koşulun ek etkisi

Dar koşulun 1.036 değişikliğinin tamamı geniş koşulda aynen kaldı. Geniş koşul ek 1.189 konumu değiştirdi. Aşağıda yalnız bu ek değişiklikler gösteriliyor.

| Dal | Ek değişiklik | Yeni doğru tek | Kaybedilen eski doğru | Net doğru tek farkı |
|---|---:|---:|---:|---:|
| K02.2 | 553 | 425 | 45 | +380 |
| K16.2 | 190 | 74 | 102 | −28 |
| K15.3 | 192 | 34 | 6 | +28 |
| K04.2 | 254 | 2 | 163 | −161 |
| **Toplam** | **1.189** | **535** | **316** | **+219** |

K02.2’deki ek kazanım güçlü bir inceleme adayı. K04.2’de 163 kaybın tamamı erteleme, K16.2’de 102 kaybın tamamı yanlış tek öneri. Bu ayrım, aynı genişletmeyi bütün dallarda uygulamakla ilgili riski gösteriyor. Dal bazında yeni bir birleşim bu koşuda sınanmadı.

## 295.907 konum ve eski seçici

Üç koşulun tablosu (yerel kayıt) sırayla P520 E, dar ve geniş sonuçları içeriyor. Ana grup dışındaki 284.294 konumda fark yok. Kural tasarımı bu alanı sabit tutuyor. Bu kontrol kapsamın taşmadığını gösterir.

| Ölçüm | P520 E | Dar | Geniş |
|---|---:|---:|---:|
| Tüm taramada doğru tek | 5.877 | 6.802 | 7.021 |
| Tüm taramada yanlış tek | 2.538 | 2.015 | 1.626 |
| Eski seçici ile karşılaştırılabilen tek öneri | 870 | 908 | 891 |
| Eski seçicinin düzelebilecek hatası | 14 | 14 | 13 |
| Eski seçicinin doğru kararına ters öneri | 246 | 193 | 150 |
| E’ye göre yeni risk | 0 | 9 | 30 |
| E’ye göre ortadan kalkan risk | 0 | 62 | 126 |

Dar koşulun 947 yeni eşleşmesinde eski seçici 92 konumda zaten doğruydu. Kalan 855’inde kayıtlı seçici karşılaştırması yoktu. Dolayısıyla +925 net doğru öneri artışı, çalışan modelin 925 hatasının düzeldiği anlamına gelmiyor. İki koşulun da otomatik olarak seçicinin üzerine yazılmasını önermiyorum.

1.834 korunan kişi kararına ters tek öneri çıkmadı. Önceki 41 zarfın 31’i korundu, P520 E’de kaybolan 10 zarf geri gelmedi. Paneldeki 257 eski doğru seçime ters iki öneri her üç koşulda da aynı kaldı. 100 eski çelişki (yerel kayıt) seçim yapılmadan izlendi. Bunların 11’i ana grupta. Çelişkilerin hiçbiri çözülmüş sayılmadı.

## P522 için öneri

Dar koşulun değiştirdiği 1.036 konumu tek deneyde ele al. 89 uyuşmazlığı incelerken 947 eşleşmeyi kontrol grubu olarak izle. Eksiz aday, türemiş yol, iyelik ve belirtme arasındaki ayrımı sağdaki adın gerçek görevi ve yüklem bağlantısıyla denetle. 89 uyuşmazlığın içindeki dokuz yeni seçici riskini ve dokuz çoklu destek kaybını ayrıca izle. Bu iki dokuzlu grubun bir ortak adresi var.

Konum listelerini yalnız ölçüm için kullan. Kaynak tutarlılığı şüpheli örnekleri ayrı raporla. Dört dalın 11.613 ana konumu ile 295.907 konumun tamamında gerilemeyi yeniden ölç. P521’in 1.580 değişmemiş yanlışı ve 100 eski çelişkisi açık kalıyor.

[Koşu makbuzu](runs/20261222T130521180288Z/receipt.json), 11 çıktı, 3.862 kaynak, 16 paket dosyası ve kayıtlı 48 sınama doğrulandı. İzler P520 E ile aynı adreslerde karşılaştırıldı. Koşu klasörü ile tamamlanma kaydı arasındaki süre yaklaşık 71 saniye. Bu inceleme iç TRAIN sonuçlarına dayalı ajan taslağıdır. Deney yeniden çalıştırılmadı. [P21](../early/P021/README-STABLE.md), etiketler ve fiziksel seçimler korunuyor. Eğitim kararı (yerel kayıt) geçerli. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
