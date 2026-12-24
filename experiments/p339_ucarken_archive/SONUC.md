# P339 · Üç “uçarken” örneği

[Desen kayıtları](DESENLER.md) · [D550–D559 ve gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · 19 konum (yerel kayıt) · [Kaynaklar](KAYNAKLAR.md) · [Sayımlar](summary.json) · [Makbuz](receipt.json)

**Üç örnek için de uç + ar + ken öneriyorum.** Bir kuşun havalanması, bir kente doğru yolculuk ve bir bölgenin üzerinden geçiş, her cümlede süren bir uçuşa işaret ediyor.

| TRAIN konumu | Uçuşun ipucu | Aynı sırada ne oluyor? |
|---|---|---|
| [Desen kayıtları](DESENLER.md) | “Kuş birden havalandı” | Aynı kuş neredeyse kadının kulağına sürtünüyor. |
| [Desen kayıtları](DESENLER.md) | “Naiorobi’ye doğru” | Anlatıcı 20 güne ne kadar çok şey sığdırdığını düşünüyor. |
| [Desen kayıtları](DESENLER.md) | “Seddülbahir’e kadar o toprakların üzerinde” | Anlatıcı, isimsiz kahramanları düşünmeden durmanın olanaksız olduğunu söylüyor. |

İlk iki cümlede uçuşu ve öteki eylemi aynı özneyle ilişkilendirdim. Üçüncüde önceki “içinde bulunduğum küçük uçak” ve “uçakta olduğumuz için” ifadeleri anlatıcının yolcu olduğunu gösteriyor. “Uçarken de” bütün yargıya zaman veriyor. “Olanaksızdı” yükleminin öznesi “o isimsiz kahramanları düşünmeden durabilmek” öbeği. Bu yüzden burada özne ilişkisini açık bıraktım.

## Kaynak ve P21

| Okuma | P8 ve P15 | P21 yolu | Kimlikler |
|---|---|---|---|
| Kaynağın seçtiği | `uçar+Adj^DB+Verb+Zero^DB+Adverb+While` | `uçar/ADJ + CONV_KEN` | 65802 + 223366 |
| Önerilen | `uç+Verb+Pos+Aor^DB+Adverb+While` | `uç/VERB + TAM_AOR + CONV_KEN` | 65823 + 224230 + 223366 |

İki yol da her adresteki sekiz anahtar arasında. Adaylar (yerel kayıt) P21 değişiklik dosyasının 3733. satırından doğrulandı. Sıklık tabloları üç adreste de sıfatı gösteriyor. Üçü de iç eğitim grubunda. INNER, CALIB, DEV ve P259 değerlendirme kayıtlarında tam “uçarken” eşleşmesi yok. Buradan A3 hata sayısı çıkarılmadı.

[Desen kayıtları](DESENLER.md) içinde bir “uçarken” daha var. Kaynak, “uçar” bileşenini VERB olarak etiketleyip “parçalandı” yüklemine bağlıyor. Sözlük biçimini de “uçar” veriyor. Bu örnek ana üç konuma eklenmedi.

## Desen çıkarırken iki kontrol

- **Yönü ve ek sınırını ayrı denetle.** “Doğru” veya “üzerinde” sonrasında son üç harfi “ken” olan 13 kullanım bulundu. 11’i P322’de While etiketli. İki “Gökova’ya doğru yelken” örneğinde “yelken” bir ad. [Desen kayıtları](DESENLER.md)
- **Olumsuzluğu bütün öbekte yorumla.** “Düşünmeden durabilmek de olanaksızdı” ifadesi kahramanların ister istemez düşünüldüğünü anlatıyor. “Düşünmeden” için dokuz kullanım aynı kaynak etiketini taşıyor. P262 ve P263 ile bağlantıları yan kayıtlarda (yerel kayıt) sakladım. Yeni bir “-meden” kararı vermedim.

## Sıfat köklü 19 konum tamamlandı

| Aşama | Biçim | Konum | Kaynak sıfat yolu var | Önerilen fiil yolu var |
|---|---|---:|---:|---:|
| [P337](../p337_gecerken_archive/SONUC.md) | geçerken | 13 | 13 | 13 |
| [P338](../p338_acarken_archive/SONUC.md) | açarken | 3 | 0 | 3 |
| P339 | uçarken | 3 | 3 | 3 |
| **Toplam** | | **19** | **16** | **19** |

[Desen kayıtları](DESENLER.md) 13 belge ve 18 farklı cümle metni var. “Güllü geçerken” cümlesi iki adreste tekrarlanıyor. 19 fiil önerisinin üçü bu aşamada eklendi. Arşiv 301 yeni adresle 39.481 benzersiz adrese ve 559 karta ulaştı.

**P340 önerisi** · [P336’nın 120 ad köklü konumuyla](../p336_ken_pattern_archive/SONUC.md) bu 19 konumu birlikte karşılaştıralım. 139 adres (yerel kayıt) içinde önceki 119 ve şimdiki 19 öneri ile yazımı açık kalan 2.1.6106/8 ayrı izlenmeli.

Bütün öneriler uygulanmamış ajan taslağıdır. P21, eğitim etiketleri, modeller ve eski sonuçlar korundu. Deney veya eğitim başlatılmadı. Kapalı TEST açılmadı.
