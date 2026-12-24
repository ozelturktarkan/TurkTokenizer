# P570 · Dar koşul net 14 kazanım, geniş koşul net 25 kayıp

[Sonuç](SONUC.md) · Kayıp listesi (yerel kayıt) · Gerekçeler (yerel kayıt) · Üçüncü yol (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json) · [Makbuz](kosu_inceleme_makbuzu.json)

P570, P569’un kabul kararını sabit tutarak aynı kökle başlayan iki adaydan diğerinin seçilmesinin ne sonuç vereceğini inceledi. Kayıplar yalnız bu karşılaştırma kopyalarında görülüyor. Ana çıktıya yeni bir kural uygulanmadı.

| Koşul | Belirtme / 16 | İyelik / 4 | Kazanım | Kayıp | Eski doğrudan korunan | Toplam doğru | Yanlış kabul |
|---|---:|---:|---:|---:|---:|---:|---:|
| P569 sabit | — | — | — | — | 22.021 | 22.021 | 388 |
| Dar | 11 | 4 | 15 | 1 | 22.020 | 22.035 | 374 |
| Geniş | 15 | 4 | 19 | 44 | 21.977 | 21.996 | 413 |

Dar koşul 16 kararı değiştiriyor. DEV’de yedi kazanım ve bir kayıp, P225’te sekiz kazanım ve sıfır kayıp var. Geniş koşul 65 kararı değiştiriyor. DEV’de sekiz kazanım ve 40 kayıp, P225’te 11 kazanım ve dört kayıp var. Geniş koşuldaki iki belirsiz değişim kazanım ve kayıp hesabına girmiyor. Aynı 165 konumdaki iki sonuç birbirine eklenmez.

Her iki koşulda 27 engelleme, 46 kazanım, 42 geri kazanım ve panelin 515 kararı korundu. 489 tarihsel eşleşmenin 484’ü doğru kabul ve beşi BPE. 28.285 dış konum değişmedi. İki koşulda da 4.634 BPE, 1.297 belirsiz kabul ve 110 bölünme var.

## Hata kaynakları

- Geniş koşul, dar koşula dört kazanım eklerken 43 ek doğruyu bozuyor. Yalnız etkin bir eylemden yola çıkan zayıf nesne kuralı iki kazanıma karşı 35 kayıp veriyor. Tek başına ilgi eki altı kayıp getiriyor. Bu iki kanıtı tek başına seçim gerekçesi yapmamak gerekir.
- Dar koşuldaki tek kayıp `DEV/3.100.3/98:103` adresindeki “krizi”. “Bir çatışmanın … derin bir krizi tetiklemesiyle” yapısında “çatışmanın” yan cümlenin öznesi, “krizi” ise “tetikleme”nin nesnesi olarak okunabiliyor. Kaynak üçüncü tekil iyelik, dar öneri belirtme. Etiket incelemeye değer. Kaynak puanında kayıp korunuyor.
- Aynı kural “fikri” örneğinde bir kazanım sağlıyor. İki örneği birlikte ertelemek kayıtlı tabloda 14 kazanım ve sıfır kayba karşılık gelir. Bu yalnızca sonuç sonrası aritmetiktir. Yeni bir deney veya genelleme kanıtı değildir.
- `DEV/3.320.5/127:134` adresindeki “notları” için P21’de kaynağın istediği çoğul ad ve üçüncü çoğul iyelik yolu var. Kimlikler 37856, 222970 ve 224134. Mevcut seçim üçüncü tekil iyelik. Alternatif belirtme. İki koşul da mevcut kararı koruyor. “Ekonomik verilerin varolan notları desteklediğini” bağlamında “verilerin” yan cümle öznesi, “notları” nesne olarak yorumlanabilir. Kaynağın adaylarda bulunması ve bağlama uygunluk ayrı sorulardır.
- Dar koşulun kalan beş fırsatı “şekeri”, “numaraları”, “topluluğu”, “hızı” ve “yolu”. Bunlar kaynakla eşleşme fırsatıdır. Dilbilgisi açısından ayrıca incelenebilir.

## Yayın için öneri

Bu örnekler üzerinde yeni kural aramayı burada durdurmayı öneriyorum. P570’in geniş koşulunu dışarıda tutalım. Dar koşulu araştırma bulgusu olarak belgeleyelim. P569, P568 kararlarını değiştirmedi. Bu ikisinin geliştirme tablosunda P185’e göre 46 ek doğru ve 27 daha az yanlış kabul var. Bunların yeni metin üzerinde aynı sonuçları üretmesi ayrıca doğrulanmalı.

Yerel seçili giriş P21 (yerel kayıt). [P185](../p185_plural_owner/model.py) araştırma ortamında çalışan ayrı bir seçenek. [P563](../p563_uc_sistem_dev_web/SONUC.md) bunu uçtan uca ölçtü. Eski yayın aracı (yerel kayıt) P119 tabanlı Rust dağıtımı ve P129 araştırma sonuçları için yazılmış. Yeni adayın sürüm kimliğini, bağımlılıklarını, temiz kurulumunu, geri çözümünü ve arşivle birebir tutarlılığını doğrulamadan P568 veya P570 sayılarını paket başarımı olarak sunmamak gerekir. P200’deki %0,753 göreli kayıp azalması P185’in ayrı dil modeli pilotuna aittir.

Bu ajan incelemesi, 20261224T000601079683Z koşusunun 1.051 kaynak, 13 paket dosyası ve 23 çıktı özetini, 69 kayıtlı sınamayı ve 28.450 adresi kontrol etti. DEV ve P225 geliştirme verisidir. Etiketler korunmuştur. Deney yeniden çalıştırılmadı, eğitim ve kalibrasyon yapılmadı. Kapalı TEST açılmadı. Yayın veya sürüm değişikliği yapılmadı.
