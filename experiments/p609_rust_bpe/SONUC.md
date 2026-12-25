# P609 · TürkTokenizer v0.2.0-rc.2 ve BPE

**P129 soru doğruluğu** · RC2 destekli model %98,8889 · sade Qwen BPE %99,5926 · fark -0,7037 yüzde puan.

**P200 metin devamı** · Haberlerde RC2’nin düz BPE’ye göre göreli kayıp azalması %+0,7875. RC2 daha düşük kayıp verdi.

## Gerçek token dizileriyle devam tahmini · P200

Daha düşük bit/bayt daha iyi. Göreli kazanç, BPE kaybından RC2 kaybı çıkarılıp BPE kaybına bölünerek hesaplandı. Pozitif değer RC2 lehine.

| Haberler | RC2 bit/bayt | Düz BPE | P185 | RC2 − BPE |
|---|---:|---:|---:|---:|
| 201 | 3,7616 | 3,7885 | 3,7650 | -0,0269 |
| 202 | 3,7846 | 3,8088 | 3,7835 | -0,0243 |
| 203 | 3,8292 | 3,8684 | 3,8309 | -0,0391 |
| Ortalama | 3,7918 | 3,8219 | 3,7931 | -0,0301 |

| Panel ve fark | Bit/bayt | %95 belge aralığı | İlk kol lehine | Göreli kazanç |
|---|---:|---|---:|---:|
| Haber · RC2 − BPE | -0,0301 | [-0,0378, -0,0227] | 3/3 | %+0,7875 |
| Haber · P185 − BPE | -0,0288 | [-0,0362, -0,0212] | 3/3 | %+0,7525 |
| Haber · RC2 − P185 | -0,0013 | [-0,0027, +0,0001] | 2/3 | %+0,0353 |
| DEV · RC2 − BPE | -0,0181 | [-0,0255, -0,0104] | 3/3 | %+0,5031 |

P185’in eski göreli kazancına göre değişim +0,0350 yüzde puan. 512 HTV-News belgesi, 7.868 hedef baytı ve 4.000 eşlenmiş belge örneklemesi kullanıldı. Yön kararı için üç tohumun da aynı yönde olması ve fark aralığının sıfırı dışlaması gerekiyor.

| Girdi | Örnek | RC2 token | BPE token | P185 token | P185’ten farklı dizi | BPE’ye göre token azalması |
|---|---:|---:|---:|---:|---:|---:|
| TRAIN | 3072 | 58706 | 66811 | 58705 | 41 | %+12,1312 |
| DEV | 512 | 10128 | 11208 | 10122 | 16 | %+9,6360 |
| Haber | 512 | 10463 | 11527 | 10461 | 6 | %+9,2305 |

Sabit P198 mimarisinde 3.072 TRAIN başlangıcı, iki epoch, 384 güncelleme ve 80.834 hedef baytı kullanıldı. Eşleşen başlangıç ve sıradaki P200 BPE ile P185 kayıtları yeniden kullanıldı. Token sayısı ve tahmin kaybı farklı ölçülerdir.

## Aynı sorularda Qwen3 ve RC2 desteği · P129

Üç tohum ve aralık sade BPE kolunu işaret ediyor.

| Kol | IID % | Yeni sözcük % | Sıra % | Bileşim % | OOD % | OOD hata |
|---|---:|---:|---:|---:|---:|---:|
| RC2 seçimi + sabit ilişkiler | 99,9444 | 98,5556 | 99,1944 | 98,9167 | 98,8889 | 120 |
| Qwen BPE | 99,9444 | 99,3333 | 99,9444 | 99,5000 | 99,5926 | 44 |
| Eski graph | 99,9444 | 98,0000 | 99,6944 | 99,0278 | 98,9074 | 118 |
| Eski morph | 99,9722 | 97,3333 | 99,8333 | 98,0000 | 98,3889 | 174 |
| Eski shuffled | 99,8889 | 98,1111 | 99,5556 | 97,8611 | 98,5093 | 161 |

| Tohum | RC2 doğru | BPE doğru | Kazanım | Kayıp | Fark (puan) |
|---|---:|---:|---:|---:|---:|
| 12911 | 3552 | 3586 | 13 | 47 | -0,9444 |
| 12923 | 3571 | 3580 | 16 | 25 | -0,2500 |
| 12937 | 3557 | 3590 | 9 | 42 | -0,9167 |
| Toplam | 10680 | 10756 | 38 | 114 | -0,7037 |

| RC2 destekli kolun farkı | Yüzde puan | %98,33 bağlam aralığı |
|---|---:|---|
| Qwen BPE | -0,7037 | [-1,0155, -0,3889] |
| Eski morph | +0,5000 | [+0,1296, +0,8704] |
| Eski shuffled | +0,3796 | [+0,0370, +0,7500] |
| Eski graph | -0,0185 | [-0,3241, +0,3056] |

BPE karşısında erişilebilir en yüksek artış 0,4074 puan. P129’un +10 puanlık eski hedefi bu tavanda erişilemez. Sayısal fark ile eski hedefin sağlanması ayrı değerlendirilir.

Değerlendirme bağlamlarında 12967 morfolojik seçim, 556 BPE sözcüğü ve 9894 değişen özellik kümesi var. Şema dışı işaret sayısı 0.

Qwen BPE kimlikleri ve P129 ilişki kenarları sabit. Aday birleşimi yerine RC2’nin kabul ettiği yolun tür ve ek bilgisi kullanıldı. Sade BPE ve diğer eski kollar P129 kayıtlarından geldi. Eski graph ile fark özellik değişimini incelemeye yarar. Sade BPE farkı, ilişki bilgisinin de bulunduğu sistemin toplam farkıdır.

OOD, 1.200 bağlamdaki 3.600 sorunun üç sabit tohumda tekrarından oluşur. 10.800 karar bağımsız soru sayısı değildir. Üç OOD grubu eşit ağırlıklı. 10.000 örneklemede bağlamlar eşlendi. Üç eski kontrol için P129’un Bonferroni düzeltmesi kullanıldı. Eski graph farkı tanısaldır.

## Kapsam

P129 sentetik soruları ve P200 haberleri daha önce kullanıldı. İki sonuç farklı görev ve BPE tabanlarına aittir. Aralıklar sabit tohumlarda belge veya bağlam değişimini ölçer. Genel Türkçe başarımı ya da bağımsız test sonucu çıkarılamaz. Kapalı TEST kullanılmadı. Rust paketi, P21, A1, A2 ve A3 değiştirilmedi.
