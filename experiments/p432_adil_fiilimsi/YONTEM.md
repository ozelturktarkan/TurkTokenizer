# Adıl nesnenin sağındaki uyumlu başı aramak

P430’da önerilen sağ baş bazen belirtme durumundaki bir adıl olabilir. Örneğin “annesinin onu desteklemesi” içinde “onu” nesne, “desteklemesi” olası baştır. P432 her iki yorumun izini saklar. P431 kararları veya veri değişmez.

## Kapsam

3.532 TRAIN bağında P430’un kesintisiz en çok beş sözcüklük sağ aralığı ile P431’de aday çiftinde kullanılan gerçek ilgi anahtarları korunur. Ana grup sekiz adıl uyarısıdır. Aynı kümede doğrudan belirtme durumunda adıl adayı bulunan, P430’un yüklem desteğini alamayan 11 adres ayrı ölçülür. Kalan 3.513 bağlantı arka plan sayımına dahildir. P429’un 29 adresi ayrı kontrol kümesidir. P417’nin ayrılmış adreslerini kanıt olarak kullanmak yasaktır.

## Adayın biçimi ve aralık

P420’nin person_head koşulu kullanılır. Tek bir isim yolunda -ma / -me, -DIK veya -AcAK, varsa adlaşma, iyelik ve varsa dış hâl aranır. P431’deki çiftte tamlayanın izin verdiği kişi ile yeni başın iyeliği eşleşmelidir. Eski başın adıl okumasında doğrudan belirtme aranır. Bir adayın eki başka bir adayın göreviyle birleştirilmez.

| Ölçüt | Koşul |
|---|---|
| ANY | Sağ aralıkta iyelikli fiilimsi adayı |
| MATCH | Ayrıca ilk tamlayanla kişi uyumu |
| OBJECT | Ayrıca ilk başta doğrudan belirtme durumunda adıl |
| ADJACENT | OBJECT ve hemen sağda yeni olası baş |
| LOCAL | Bitişik ya da arada yalın zarf veya -Ip zarf-fiili |
| EXTENDED | LOCAL veya arada bir yalın ad, isteğe bağlı olarak bu adın önünde bir zarf ya da -Ip |
| PREDICATE | EXTENDED ve olası yeni başın daha sağında P430’dan kalan çekimli fiil kanıtı |

ADJACENT ve sonrasındaki sütunlarda, olası başa kadar veya aynı konumda P430’dan kalan bir çekimli fiil varsa yerel yorum yapılmaz. ANY, MATCH ve OBJECT daha uzak veya engelli adayları da gösterir. Yalın ad geçişi birleşik eylem olasılığına duyarlıdır. Birleşik eylem olduğu varsayılmaz. Adıl için yüklem desteği bulunmasını şart koşmanın etkisi ayrı sütunda tutulur.

Geçişler yalnız aday anahtarlarına bakar. Kişi uyumu bir özne veya tamlama ilişkisinin kesin doğrulaması değildir. Sonuçlar geliştirme gözlemidir. Hiçbir sözlük, eğitim, model ya da üretim değişikliği yapılmaz.
