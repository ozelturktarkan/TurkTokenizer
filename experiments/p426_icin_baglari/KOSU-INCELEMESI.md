# P426 · “İçin” bağlantılarının koşu incelemesi

18 Aralık 2026 · Koşu sonucu (yerel kayıt) · 143 satırlık tablo (yerel kayıt) · Karar izleri (yerel kayıt)

**“İçin → başlarına” bağını ANY ve COMMON askıya aldı.** P425’in diğer iki doğal inceleme adayı her yöntemde açık kaldı. Sonraki karşılaştırma için COMMON’ı temel almayı öneriyorum. Dört ana örnekte de beklenen uyarıyı veriyor ve olumsuz geniş zamanla yarışan iki okumayı ayrı incelemeye bırakıyor.

## Aynı 143 bağlantıda sonuçlar

P424’ün eşgüdüm engeli korunuyor. Başlangıç, P425’te bu engel kaldırıldığında hesaplanan koşullu EK kararları. Önceden askıdaki 15 bağ hiçbir yöntemde açılmadı. Her satır aynı 128 açık varsayımla ayrı ayrı karşılaştırıldı.

| Yöntem | Yeni askı | Tekrarsız yeni askı | Toplam askı | Açık kalan |
|---|---:|---:|---:|---:|
| Önceki EK | 0 | 0 | 15 | 128 |
| MAK · mastar yolu | 74 | 74 | 89 | 54 |
| ALL · bütün adaylar aynı dış yapıda | 79 | 79 | 94 | 49 |
| COMMON · en az bir tam yol ve tüm adaylarda ortak fiilimsi eki | 98 | 97 | 113 | 30 |
| ANY · en az bir tam yol | 100 | 99 | 115 | 28 |

COMMON, 128 varsayımın %76,56’sını ek olarak askıya aldı. Bunların 35’inde “için” ile önerilen baş bitişik, 63’ünde arada sözcük var. Bu oran kuralın eriştiği kapsamı gösterir. Doğru çözüm oranı veya düzeltilen hata sayısı ölçülmedi.

## Yöntemler neden ayrıştı?

| Sol bağlam ve önerilen öbek | Tam tanık / tüm adaylar | Bağı askıya alan yöntemler |
|---|---:|---|
| açıklamak için biraz konu dışına | 4 / 4 | MAK, ANY, COMMON, ALL |
| yeltenmemesi için onu | 1 / 1 | ANY, COMMON, ALL |
| söylediğim için beni | 3 / 5 | ANY, COMMON |
| yansıtmadıkları için başlarına | 7 / 17 | ANY, COMMON |

“Yansıtmadıkları” sözcüğünün 17 adayında da -DIK olayı var. Yedi aday aranan iyelik yapısıyla sonlanıyor. Diğer on yolda dış katman değişiyor. ALL bu nedenle bağlantıyı açık tutuyor. Cümlede “dışa yansıtmadıkları için” neden bildiren bir öbek oluşturuyor. “Başlarına” sonraki “bir iş gelmemişti” yapısına bağlanıyor. Bu örnekte ortak ek kanıtı yararlı oldu.

ALL’ın açık bırakıp COMMON’ın askıya aldığı 19 bağın 17’sinde -DIK ve iyelik, ikisinde -ma / -me ve iyelik tanığı var. İkinci gruptaki sözcükler “kurabilmeleri” ve “kullanabilmeniz”. -AcAK ve iyelik için bu 143 bağda tanık çıkmadı. Bu yapının başarımı hakkında sonuç çıkaramıyoruz.

## COMMON sonrasında kalan 30 bağ

30 adres, 29 farklı içerik ve dokuz belge var. “Tek bir öğe için verileri…” bağlamındaki iki kaydın içerik imzası aynı. [İnceleme kaydında](kosu_incelemesi.json) 30 adresin tamamı ve ön grupları bulunuyor.

| Grup | Bağ | Sonraki inceleme |
|---|---:|---|
| “hissetmem için” ve “izlemem için” | 2 | İsim-fiil + birinci tekil iyelik ile olumsuz geniş zaman + birinci tekil kişi yarışıyor. Yalnız ANY bu ikisini askıya aldı. |
| “düzenleme ve silme için”, “standart sapma için” | 2 | İyeliksiz -ma / -me yolu var. Olumsuz emir ve ad okumaları ayrıca değerlendirilmeli. |
| “Bunu için okul alışverişi…” | 1 | Olası kaynak yazımı sorunu. Özgün metin korunmalı. |
| Diğer bağlamlar | 25 | “Bu komut için”, “dosyalar ve klasörler için”, “sokak köpekleri için” gibi ad öbekleri ile ilgeç sınırı incelenmeli. |

Bu gruplar ajan taslağıdır. “Aranan fiilimsi yok” sonucu, sözcüğün hiçbir fiilimsi adayının olmadığı anlamına gelmez. P426’da -ma / -me için iyelik şartı aranıyor.

## Kontroller ve öneri

“Bizim düşüncemiz” ve “teröristlerin liderlerini” bütün sütunlarda açık kaldı. “İçin rahat olsun” örneğinde ikinci tekil iyelik, “Su için” örneğinde ikinci çoğul emir yolu korunuyor. “Senin için”, “Çalışmak için” ve “Yemek için” kesitlerinde ilgeç yolu mevcut. Beş kurma örnekte yalnız aday varlığı ve uyarı kontrol edildi. Doğru adayın seçildiği iddiası yok.

**P427 önerisi** — 30 adresi tek pakette inceleyelim. İki -mem örneğini fiil ve isim-fiil yarışması için ayrı ölçelim. İyeliksiz -ma / -me ve ad öbeği bağlamlarını karşılaştırırken yalnız “için” yüzeyinden karar vermeyelim. “Bunu için” kaydını kaynak kontrolünde tutalım. Önceki 15 askı, dört örnek, iki doğal ve beş kurma kontrol korunmalı.

## Kayıt denetimi

[Denetim betiği](kosu_denetimi.py) deney modüllerini çalıştırmadan P425 adresleri, 209 kaynak, 14 paket dosyası, altı koşu çıktısı, beş sütunun sayımları, aday izleri ve kontrol kayıtlarını karşılaştırır. [Koşu makbuzu](runs/20261217T235255293585Z/receipt.json) 23 yapısal sınama kaydediyor. [Denetim makbuzu](kosu_inceleme_makbuzu.json) ayrı saklandı.

Koşu yeniden başlatılmadı. P21 ve eski sonuçlar değişmedi. Eğitim yapılmadı, kapalı TEST kullanılmadı.
