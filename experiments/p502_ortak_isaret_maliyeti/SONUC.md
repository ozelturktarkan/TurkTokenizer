# P502 · Ortak işaretler ve maliyet

27512 TRAIN cümlesindeki 364498 kaynak konumundan 295907 konum karşılaştırıldı. 97841 konumda en az bir dal için biçim kanıtı kaydedildi.

Ortak uzlaşıdan tek aday ve bağlam koşuluna geçildiğinde 5246 yeni kaynak desteği, 2 kayıp, 0 tekten çokluya geçiş ve 49 yeni çelişki var. 1866 yeni yanlış tek öneri çıktı.

## Tekil konumlar

| Koşul | Öneri | Tek | Çoklu | Çelişki | Kaynak erişilir | Destek | Doğru tek | Yanlış tek | Aday eksik | Diğer |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| yuzey | 914 | 636 | 278 | 2316 | 798 | 187 | 106 | 430 | 110 | 6 |
| bicim | 31087 | 15125 | 15962 | 2563 | 30665 | 30025 | 14413 | 446 | 412 | 10 |
| ortak | 5407 | 2941 | 2466 | 0 | 5334 | 3699 | 2194 | 703 | 70 | 3 |
| yol | 13059 | 8447 | 4612 | 49 | 12954 | 8943 | 5840 | 2537 | 102 | 3 |

Uygun konumların 287389 tanesinde kaynak yolu mevcut. 8050 konumda eksik, 468 konumda bu karşılaştırma yapılamıyor. Destek, kaynak yolunun öneri kümesinde bulunmasıdır. Çelişkide öneri ertelenir. Çoklu kümede desteğin bulunması tekil seçim başarısı göstermez.

## Önceki kayıtlarla karşılaştırma

P496 ve P498’in 547 ayrı öneri adresinden 509 tanesi aynı yazımla uygun. Eski grubun dışında kalan önerilerin kaynağa aykırı olanları ayrıca sayıldı.

| Koşul | Önceki grup dışında | Dışarıda yanlış tek | Kayıtlı seçiciyle kıyaslanan tek | Olası düzeltme | Olası bozulma |
|---|---:|---:|---:|---:|---:|
| yuzey | 858 | 409 | 51 | 2 | 41 |
| bicim | 31013 | 425 | 1599 | 2 | 46 |
| ortak | 5337 | 689 | 298 | 3 | 72 |
| yol | 12877 | 2431 | 865 | 14 | 246 |

P435’te hem seçici kararı hem de erişilir kaynak yolu bulunan konumlarda tek öneri onun yerine geçseydi oluşacak fark gösteriliyor. A2 kabulü ölçülmedi.

P500’ün 423 sol ucunda 5 çoğul uzlaşısı var. K05.4 için 360 olası biçim bulundu. Aynı sağ adrese uzlaşıyla 5, tek aday kanıtıyla 310 bağ kuruldu. Son grupta sol kaynak yolu erişilir 303 konumun 271 tanesi desteklendi. Sağ uç doğruluğu bu sayıya girmiyor.

55 yazım ve aday kontrolü ayrıldı. İzlenen diğer 23 konumun 2 tanesinde son koşul öneri veya çelişki üretti.

## Yerel maliyet ve karar

Tarama 42.315 s duvar süresi, 42.156 s işlemci süresi aldı. Hazırlık ve önbellek 8.594 s, biçim 14.336 s, bağlam 2.128 s, birleştirme 1.163 s. İz sonrası karşılaştırma yaklaşık 13.829 s. Bu süreler yerel toplu taramaya aittir. Üretimde istek başına gecikme ölçülmedi.

Kayıp, yeni yanlış tek öneri, çelişki veya eski doğru öneriye risk var. Belirsiz durumları açık tut.

Dallar için kısmi bağlam varsayımları kullanıldı. Bu bir ajan taslağı ve geliştirme incelemesidir. P21, adaylar ve etiketler korundu. Model puanı, eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST kullanımı yok.

Koşullar (yerel kayıt) · 18 dal (yerel kayıt) · Geçişler (yerel kayıt) · Konumlar (yerel kayıt) · Kontroller (yerel kayıt) · Maliyet (yerel kayıt) · [Makbuz](runs/20261220T232853451625Z/receipt.json)
