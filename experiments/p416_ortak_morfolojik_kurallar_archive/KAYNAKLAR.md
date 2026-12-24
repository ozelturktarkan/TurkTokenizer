# P416 · Kaynak izi ve sayım

[Sonuç](SONUC.md) · Eşleme (yerel kayıt) · [Aileler](aileler.json) · [Makbuz](receipt.json)

## Arşivin kapsamı

[İnceleme](SONUC.md) kart metinlerini, adresleri ve her adresin eski kart bağlarını sağlar. P415 makbuzunun SHA-256 değeri hazırlama kodunda sabit. P415 planındaki iki kontrol listesi P355 yazım önerileri (yerel kayıt), P410 yazım incelemesi (yerel kayıt), P411 aday kanıtı (yerel kayıt) ve P412 kök farkları (yerel kayıt) ile karşılaştırıldı.

**Eşleme yöntemi.** Kartın ele aldığı ayrım, soru, sınır ve aktarım notuna göre bir ana başlık ve gerekirse ek bağlantılar atadım. Bu sınıflama bir ajan taslağı. Her karta tek ana başlık vermek sayım kolaylığı sağlıyor. Dil kuralı, denetim ve tarihçe rolleri aynı tür kanıtı ifade etmiyor. Yalnız kontrol adreslerine bağlı kartlar ayrı bir rol alıyor. İlgili kart bağları birden çok başlıkta sayılabilir.

**Sayım birimi.** Adresler kartın `positions` alanı ile arşiv satırındaki ters bağlantı iki yönde uyuştuğunda kaydedilir. 162.083 bağlantıda 67.629 farklı adres var. 22.098 adres en az iki kartta bulunuyor. Arşivdeki 14.014 adresin kart bağlantısı yok. Bu adresler yeni iş listesi olarak yorumlanmadı. Adres tekilleştirmesi aynı metnin farklı adreslerdeki kopyalarını bağımsız kanıt hâline getirmez.

Kontrol dışı adresler (yerel kayıt) her kartın kalan bağlantılarını verir. Bu dosya farklı veri bölümlerinden, arşiv geçmişinden ve bağlam satırlarından kayıtlar içerir. Bir eğitim kümesi veya etiket listesi olarak kullanılmamalı. [Kart dizininde](kartlar.json) kontrol ayrımı izlenebilir.

## Önceki kararlarla karşılaştırmalar

- P340 (yerel kayıt) içinde 139 konumun “sorunları giderken” adresi yalnız yazım grubunda. Kalan 138 eski tercih TAM_AOR ve CONV_KEN olaylarını birlikte taşıyor.
- P391 (yerel kayıt) ile P398 (yerel kayıt) arasında 53 ortak adreste tercih edilen tam anahtarlar eşleşiyor. İki grubun birleşiminde 101 farklı adres var.
- P405 (yerel kayıt) içindeki iki ikinci inceleme, P415 (yerel kayıt) kararlarıyla aynı adresler üzerinden birleştirildi. Altı kullanım altı olarak kaldı.
- P413 (yerel kayıt) için dokuz zaman öbeği ve bir koşul ayrımı korunuyor. P414 (yerel kayıt) için teknik çatı yolu, sayı tercihi ve kapsam kararı ayrı gösteriliyor. P414’ün düşük güvenli yorumları kesin etikete çevrilmedi.

Bu karşılaştırmaların adresleri dayanak dosyasında (yerel kayıt). Önceki denetimler farklı veri bölümlerine ait. Tekrar incelenmiş DEV ve iç veriler geliştirme ve regresyon kaydı niteliğinde. Kapalı TEST açılmadı.

## Yeniden doğrulama

`arsiv.py --check` yalnızca statik dosya yapısını, kuralların şemasını, adres ayrımını, önceki kararların sayımını ve makbuzu denetler. P21’i, modeli ve aday seçimini başlatmaz. Python 3.11 ile hazırlanmıştır. Yazma kipinde eski dosyaların üstüne yazmaz. Kaynak özetleri ve üretilen dosyaların SHA-256 değerleri [receipt.json](receipt.json) içinde.
