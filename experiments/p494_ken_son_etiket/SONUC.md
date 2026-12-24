# P494 · Geniş zamandan sonra -ken

Fiilde CONV_KEN tercihiyle 146 yalın çiftten 146 adres tek yola indi. 293 öneri adresinde 228 tek ve 65 çoklu öneri kaldı. 389 soruda 0 kaynak yolu ve 0 P484 desteği kaybedildi.

Bunlar aynı TRAIN kayıtlarında ölçülen yol sayılarıdır. Tek yol kalması doğruluğu kanıtlamaz. Sonuçlar yalnız karşılaştırma için üretildi.

## Dört görünüm

| Tercih | Tek adres | Çoklu adres | Daralan adres | 218 soruda tek | 156 fiilde P484 ile tam eşleşme | 156 fiilde kaynak yolu |
|---|---:|---:|---:|---:|---:|---:|
| P493 | 82 | 211 | 0 | 51 | 0 | 0 |
| Fiil → CONV_KEN | 228 | 65 | 147 | 207 | 156 | 0 |
| Fiil → COP_WHILE | 228 | 65 | 147 | 207 | 0 | 0 |
| Fiil → CONV_KEN ve durum → COP_WHILE | 228 | 65 | 152 | 207 | 156 | 0 |

6.887 izde 346 öneri ve 6.541 erteleme bulunuyor. 5.966 adresin 293’ünde öneri var. 156 fiil sorusu 135 adrese karşılık geliyor. 21 “ederken” iki görevde sayılıyor. Diğer paketlerle birlikte 146 adreste yalnız son etiket farklı. Bu 156 sorunun kaynak çözümlemeleri 140 ad ve 16 sıfat kökünden başlıyor. Son etiket tercihi bu kök farkını çözemez.

## Kayıp ve koruma

| Tercih | 389 soruda kaynak kaybı | Tercih kaybı | P484 desteği kaybı | 122 kontrolde kaynak kaybı | Beş durumda kalan kaynak |
|---|---:|---:|---:|---:|---:|
| P493 | 0 | 0 | 0 | 0 | 5 |
| Fiil → CONV_KEN | 0 | 0 | 0 | 0 | 5 |
| Fiil → COP_WHILE | 0 | 159 | 159 | 0 | 5 |
| Fiil → CONV_KEN ve durum → COP_WHILE | 5 | 0 | 0 | 0 | 0 |

Kaynak ve tercih, önceki kümede bulunan bir kaynağın ya da tercih edilen adayların tümünün yeni kümeden çıkmasına göre izlenir. P484 desteği için en az bir ortak yol yeterlidir. Tam eşleşme için iki kümenin de aynı ve dolu olması gerekir.

Durum tercihi eklendiğinde beş örnekte 5 kaynak yolu kayboldu. Bu tercih ana öneriye eklenmedi. Varlık grubunda 60/60 adres dört görünümde aynı kaldı.

## Fiziksel denetim

152 adreste 33 yazım ve 161 kök ve ek grubu var. İki etiketi de taşıyan 158 grubun 158 tanesinde fiziksel ön dizi ve son yüzey doğrulandı. Doğrulanan grupların 0 tanesinde son kayıt numarası da ortak. Kayıt numaraları ve P21 yolları aynen korundu.

“Kapatırken” için kapat- ve kapa- + ettirgen seçenekleri ayrı kaldı. Ad ve sıfatlarda kök türü, “yaşındayken” için iyelik kişisi ve karşı etiketi bulunmayan özel adlar korunuyor.

## Diğer TRAIN belgelerindeki kaynak etiketleri

Kararlar kapandıktan sonra 74 belgede 132 uygun kaynak çözümlemesi bulundu. Eleme sonrası -ken ile biten 194 sözcüğün 62 tanesi iki yapının dışında kaldı. Ortak yazım, Türkçe küçük harfe çevrilince 152 adresin birinde de bulunan biçimdir.

| Yapı | Son etiket | Ortak yazım | Diğer yazım |
|---|---|---:|---:|
| fiil | CONV_KEN | 7 | 109 |
| fiil | COP_WHILE | 0 | 0 |
| durum | CONV_KEN | 3 | 13 |
| durum | COP_WHILE | 0 | 0 |

Bu tablo kaynak etiketleme alışkanlığını gösterir. Yeni sözcük başarımı veya bağımsız değerlendirme ölçülmedi.

42 yapay sınama geçti. P21, sözlük, etiketler ve üretim sabit. Üç yazım ve 52 eski aday eksikliği ayrı tutuldu. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.

152 adres (yerel kayıt) · Fiziksel çiftler (yerel kayıt) · Kalan çoklular (yerel kayıt) · 389 soru (yerel kayıt) · Kayıplar (yerel kayıt) · Kaynak kontrolleri (yerel kayıt) · 24 çift (yerel kayıt) · Ek TRAIN (yerel kayıt) · [Ölçümler](runs/20261220T213746504348Z/result.json) · [Makbuz](runs/20261220T213746504348Z/receipt.json)
