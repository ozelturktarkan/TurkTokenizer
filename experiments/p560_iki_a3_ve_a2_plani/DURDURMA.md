# 9/3 erken durdurma · Karar taslağı

[Plan](README.md) · [P543 süreleri](../p543_kontrollu_a3/KOSU-INCELEMESI.md) · Önceki optimizasyon (yerel kayıt)

## Neyi ölçüyoruz?

P543, bütün öğrenme matrisini kullanan L-BFGS-B ile çalıştı. Bir adımda kayıp ve türev birkaç kez hesaplanabilir. Aynı adımda yapılan bu hesaplar tek tek sabır artırmaz. Gelecekte iki kol için de en fazla 250 tamamlanmış yineleme ve 500 amaç işlevi çağrısı öneriyorum. İki sınırdan ilkine ulaşınca durulur. Eski gradyan ve işlev toleransları da etkin kalır.

Her **beş tamamlanmış yinelemede** bir doğrulama yapılır. Optimizasyon arada sonlanırsa son geçerli ağırlık bir kez değerlendirilir. Aynı yineleme iki kez sayılmaz. İlk doğrulama başlangıç kaydını kurar. Kol başına en fazla 50 değerlendirme olur. Tam aralıklarla 9 değerlendirme 45, 3 değerlendirme 15 yinelemeye karşılık gelir.

- Birincil ölçü doğal doğrulama örneklerinde doğru adayın negatif log olasılığıdır. Önce her belge içinde örnekleri, sonra 17 belgeyi eşit ağırlıkla ortala. Düşük değer daha iyi.
- 1.8 belgesi 10.247 örneğin 3.657’sini taşıyor. Bu nedenle durdurmada belge ortalaması seçildi. Tüm örneklerin ortalaması, doğru ilk seçim sayısı ve belge bazında kayıp da kayda geçer.
- Joker için öğrenme tarafında yalnız doğal örneklerin ortalama çapraz entropisi izlenir. Yardımcı kayıp ve L2 düzenlemesi bu göstergeye girmez. İki taraf da aynı geçerli ağırlıkla hesaplanır.
- Durdurma grubunun etiketleri gradyana, özellik seçimine, sıklık tablosuna, A2’ye veya eşik seçimine girmez. Bu karşılaştırmada durdurma örnekleriyle sonradan yeniden eğitim yapılmaz.

## İki sayaç

İlk geçerli doğrulama veya önceki en iyi belge kaybından **en az 0,0001** daha düşük kayıp, yeni en iyi kayıt sayılır. Ağırlıkları ve doğrulama bilgisini atomik kaydet, iki sayacı sıfırla. Küçük dalgalanmaların kayıt sırasını değiştirmemesi için bu tolerans iki kolda da sabittir.

Yeni en iyi sonuç gelmediğinde normal sayacı bir artır. Aynı değerlendirmede aşağıdaki dört koşul birlikte sağlanırsa jokeri bir artır. Herhangi biri sağlanmazsa yalnız jokeri sıfırla.

1. Doğal öğrenme kaybı bir önceki değerlendirmeye göre düştü.
2. Doğrulama belge ortalaması bir önceki değerlendirmeye göre en az 0,0001 arttı.
3. Doğrulama belge ortalaması en iyi değerin en az `max(0,001, 0,01 × en iyi değer)` kadar üzerinde.
4. En iyi kayda göre 17 belgenin en az 9’unda kayıp en az 0,0001 arttı.

Joker 3’e ulaşırsa hemen dur. Aksi durumda normal sayaç 9’a ulaşırsa dur. Aynı anda dolarlarsa ikisini de günlüğe yaz ve ana neden olarak jokeri kaydet. Düz seyreden doğrulama kaybı tek başına jokeri çalıştırmaz. Bu eşikler önceden önerilen ilk ayarlardır. P543 kayıtlarında bu doğrulama serisi bulunmadığından geçmişe dönük kazanç veya süre kısalması hesaplanamaz.

## Beklenen davranış örnekleri

| Durum | Normal | Joker | Karar |
|---|---:|---:|---|
| İlk geçerli ölçüm | 0 | 0 | En iyiyi kaydet |
| Beş değerlendirme ilerleme yok, kötüleşme serisi yok | 5 | 0 | Devam |
| Sonraki değerlendirmede anlamlı iyileşme | 0 | 0 | Yeni en iyiyi kaydet |
| Sekiz başarısız değerlendirme, son ikisinde dört koşul birlikte | 8 | 2 | Devam |
| Sonraki ölçümde yeni en iyi | 0 | 0 | İki sayacı sıfırla |
| Üç ardışık doğrulanmış kötüleşme | en az 3 | 3 | Jokerle dur |
| Dokuz başarısız ölçüm, joker dolmadı | 9 | 0–2 | Normal dur |

## Günlük ve kayıt sözleşmesi

Her kol için ayrı en iyi kayıt ve son kayıt tutulur. Her ölçümde kol, yineleme, amaç çağrısı, değerlendirme sıra numarası, süre, doğal öğrenme kaybı, belge ve örnek ortalamaları, kötüleşen belge sayısı, en iyi yineleme, iki sayaç, karar nedeni ve dosya özeti yazılır. Gelecek başlatıcıda aşağıdaki gibi satırlar beklenir. Bunlar örnek metinlerdir.

```text
A · yineleme 25 · yeni en iyi · kayıt doğrulandı · sabır 0/9 · joker 0/3
A · yineleme 50 · ilerleme yok · sabır 5/9 · joker 1/3
A · yineleme 55 · yeni en iyi · kayıt doğrulandı · sabır 0/9 · joker 0/3
B · yineleme 95 · joker 3/3 · dur · en iyi kaydı geri yükle
```

Doğal yakınsama, normal durma, joker veya bütçe sınırında en iyi doğrulanmış ağırlığı geri yükle. Dağıtım biçimi float32 olduğu için kontrol kaybını kaydedilecek float32 kopyanın puanlarından hesapla. Okuma sonrasında ağırlık özetini, aday seçimlerini ve kaybı tekrar doğrula. Bütçe dolarsa yakınsama sağlandı diye raporlama. Sayısal hata, bozuk kayıt, sıfır geçerli adım veya başarısız çizgi aramasında ilgili kolu durdur. İki kol da geçerli olmadan A2 karşılaştırmasına geçme.

Yalnız ağırlık kaydı, L-BFGS-B’nin iç geçmişini içermez. Kesinti halinde tam çözücü durumu saklanmadıysa kesilen kol aynı başlangıçla yenilenir. Tamamlanmış ve doğrulanmış diğer kol korunur. P543 kaynakları yerinde değiştirilmeyecek.
