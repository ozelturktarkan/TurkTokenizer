# P504 · TDK ön sözlük ve fiil istemleri

431 madde ve tür çiftinin 11 tanesi için yerel TDK kayıtları aynı türü gösteriyor. Bu çiftler 42 konuma karşılık geliyor. 416 çift için bu pakette sorgu kaydı yok. Henüz yeni aday üretilmedi, etiket veya model değiştirilmedi.

## Ön sözlük

P503’ün 5.733 yeni ve karşılaştırılabilir yazım konumunda kaynak yolu bulunmayan 767 örnek incelendi. Kök veya türü eksik 635 konum 48 belgeye ve 423 farklı madde başına ait. Kök ve türü zaten kayıtlı olan 132 konum ayrı tutuldu.

| Yerel kanıt | Çift | Konum | Kök eksik | Tür eksik | Belge | Özel ad konumu |
|---|---:|---:|---:|---:|---:|---:|
| sonuç yok | 2 | 7 | 4 | 3 | 2 | 0 |
| sorgulanmadı | 416 | 573 | 402 | 171 | 48 | 149 |
| tür destekli | 11 | 42 | 24 | 18 | 13 | 0 |
| tür farklı | 2 | 13 | 0 | 13 | 4 | 0 |

S04’teki 83 sorgu ve elle seçilmiş 14 madde sorgusu kullanıldı. Aynı belge birkaç satırda yer alabilir. “Sonuç yok” yalnız kayıtlı sorguyu anlatır. TDK’de tür bulunması çekimli bir yolun üretilebildiğini göstermez.

## Fiil istemleri

15 fiilin açıkça işaretli anlamlarıyla 2117 bitişik çift kayda girdi. Dışlanan cümleler TRAIN toplamına girmedi. Geniş kol herhangi bir açık istemi, ortak kol tek fiil kökü ve işaretli anlamlarda ortak hâli arar. İki kol da tüm adayları korur.

| Grup | Kol | Çift | Destekli küme | Alternatif ayıran | Sol kaynak adaylarda¹ | Sol destek | İki uç² | Yanlış tek |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| TRAIN | genis | 2117 | 719 | 177 | 708 | 638 | 568 | 32 |
| TRAIN | ortak | 2117 | 59 | 5 | 57 | 54 | 54 | 1 |
| öğrenme | genis | 1859 | 641 | 163 | 631 | 569 | 503 | 27 |
| öğrenme | ortak | 1859 | 52 | 5 | 50 | 47 | 47 | 1 |
| iç | genis | 258 | 78 | 14 | 77 | 69 | 65 | 5 |
| iç | ortak | 258 | 7 | 0 | 7 | 7 | 7 | 0 |
| iç_yeni | genis | 48 | 28 | 4 | 27 | 25 | 24 | 0 |
| iç_yeni | ortak | 48 | 2 | 0 | 2 | 2 | 2 | 0 |
| belirtme_iyelik | genis | 138 | 118 | 118 | 116 | 57 | 47 | 23 |
| belirtme_iyelik | ortak | 138 | 4 | 4 | 3 | 1 | 1 | 1 |
| sağ_doğrulandı | genis | 1611 | 642 | 158 | 633 | 568 | 568 | 29 |
| sağ_doğrulandı | ortak | 1611 | 59 | 5 | 57 | 54 | 54 | 1 |
| dışlanan | genis | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dışlanan | ortak | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

¹ Boş olmayan destek kümeleri içinde sol kaynak yolu P21 adaylarında bulunan konum sayısı.
² Soldaki kaynak hâli, sağdaki kaynak fiil kökünün açık istemiyle uyuşuyor. Bu sayı gerçek cümle bağının veya anlamın doğrulandığı anlamına gelmez.
Alt gruplar örtüşür. Belirtme ve iyelik satırı solda iki okumanın da bulunduğu konumları gösterir.

## Eski seçimin yerine tek destekli yol geçseydi

| Grup | Kol | Kıyaslanabilir | Olası düzeltme | Olası bozulma | Net |
|---|---|---:|---:|---:|---:|
| iç | genis | 7 | 0 | 4 | -4 |
| iç | ortak | 0 | 0 | 0 | 0 |
| iç_yeni | genis | 1 | 0 | 0 | 0 |
| iç_yeni | ortak | 0 | 0 | 0 | 0 |
| belirtme_iyelik | genis | 4 | 0 | 2 | -2 |
| belirtme_iyelik | ortak | 0 | 0 | 0 | 0 |
| sağ_doğrulandı | genis | 6 | 0 | 3 | -3 |
| sağ_doğrulandı | ortak | 0 | 0 | 0 | 0 |

Yalnız iç geliştirmede eski seçim kayıtlı, kaynak yolu erişilir, birden fazla adayı bulunan ve tek aday desteklenen konumlar kıyaslandı. Kıyas sayısı sıfırsa o grupta etki ölçülemedi. Uyuşmayan adaylar elenmedi. A2 kabulü ölçülmedi. Otomatik seçim için öneri yok.

Bu çalışma önceki geliştirme örneklerine ve sınırlı sözlük kayıtlarına dayanan ajan taslağıdır. P21, etiketler ve üretim sabit. Eğitim, kalibrasyon, ağ sorgusu ve kapalı TEST kullanımı yok.

Ön sözlük (yerel kayıt) · 635 konum (yerel kayıt) · 132 yol (yerel kayıt) · Fiil istemleri (yerel kayıt) · Bağlar (yerel kayıt) · Etki (yerel kayıt) · [Makbuz](runs/20261221T001750489811Z/receipt.json)
