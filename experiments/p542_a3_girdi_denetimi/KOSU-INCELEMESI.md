# P542 koşu incelemesi · A3 girdileri

**İlk kontrollü karşılaştırmaya iki işaret öneriyorum.** `-madan / -meden` ile `-ca / -ce / -ça / -çe` görünümlerini adayın türü ve ek dizisiyle birlikte sınayalım. Bu iki işaretin aynı sözcüğün adaylarını ayırma olanağı, iç A3 öğrenme rolündeki 189.091 hizalı örneğin 2.880’inde var (%1,52). Bu sayı modelin kaç yeni doğru bulacağını göstermez.

[Koşu sonucu](SONUC.md) · 98 işaret (yerel kayıt) · Eğitim rolleri (yerel kayıt) · Kayıtlı kararların kesişimi (yerel kayıt) · 24 ek yolu (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json)

## Matris ve veri ayrımı

`20261223T013539949913Z` koşusunun 46 sınama kaydı, 14 çıktısı, 16 paket dosyası, 5.203 kaynağı ve önceki taramaya ait dört dosyanın özetleri doğrulandı. 27.512 cümledeki 295.907 uygun konumun izleri ilk koşuyla birebir aynı. Cümlelerin 68’inde P21 matrisinin örnek sırası ile kaynak sırası ayrışmış. Cümle ve konum kimliğiyle eşleştirdikten sonra 210.096 örnekte aday sırası farkı, 944.360 aday satırında özellik farkı bulunmadı.

- 210.096 eski örneğin 210.009’u P501 alanıyla hizalandı. Kalan 87 örneğin 86’sı yalnız sözcüğün bir bölümüne hizalanmış, biri ayrılmış kontrolde. Hizalanan 14 örnek de rol dışındaki 11 cümlede kaldı.
- Dört etkin rol arasındaki altı çiftte belge, bağlam imzası, ham sözcük dizisi ve küçük harfe çevrilen birim dizisi kesişimi sıfır. P17’nin 576 yardımcı örneğinde hedef sırası farkı ve iç değerlendirmeyle kayıtlı içerik çakışması görülmedi. 288 çift satırında yalnız matris yapısı denetlendi. Yakın anlamlı tekrarlar bu denetimin dışında kalıyor.
- Tüm uygun konumların 287.389’unda kaynak yolu adaylarda, 8.050’sinde aday eksiği var. 468 konum puan dışında. Bunları seçici uyuşmazlıklarına eklemiyoruz.

| İç rol | Eski örnek | P501 ile hizalı | Hizalı aday satırı | İki işarette ayırt edilebilir örnek |
|---|---:|---:|---:|---:|
| A3 öğrenme | 189.155 | 189.091 | 853.431 | 2.880 |
| A2 öğrenme | 6.754 | 6.743 | 29.577 | 120 |
| Eşik seçimi | 7.120 | 7.113 | 29.390 | 82 |
| İç değerlendirme | 7.053 | 7.048 | 31.491 | 105 |
| Rol dışı | 14 | 14 | 62 | 0 |

Hizalanan kayıt sayısı eğitim örneklerini azaltma talimatı değildir. İç A3 öğrenme rolünün 189.155 örneğini iki kolda da aynı tutmak ve 63 kısmi hizalamayla bir kontrol örneğinin durumunu önceden belgelemek gerekir. İki işaretin kapsamı yalnız hizalananlarda ölçüldü.

## Üç doğrudan işaret

| Sözcük sonu | Tüm uygun konumlarda | A3 öğrenme örneği | Farklı tür veya ek dizisi | İç değerlendirmede farklı tür veya ek dizisi |
|---|---:|---:|---:|---:|
| -madan / -meden | 485 | 432 | 432 | 16 |
| -ca / -ce / -ça / -çe | 3.135 | 2.450 | 2.448 | 89 |
| -maksızın / -meksizin | 24 | 0 | 0 | 0 |

A3’e doğrudan ulaşan bu üç işarette P501 ile fark yok. İki “yenilince” örneğinde adayların başlangıç türü, ek adları ve son türü aynı. Yüzey tek başına ek sınırını doğrulamaz. “Önce” de -ce ile biter.

**24 örneğin neden öğrenme desteği yok?** [P342](../p342_maksizin_archive/SONUC.md) ve [P450](../p450_maksizin_eylem/KOSU-INCELEMESI.md) kayıtları aynı 24 adresi kapsıyor. P15’teki ortak etiketin dönüşümü `CONV_MADAN` üretiyor. P21 aynı kök ve çatı dizisini koruyan `CONV_MAKSIZIN` yolunu sunuyor. Örneğin “düşünmeksizin” için beklenen ek olayı farklı. Bu nedenle 22 öğrenme ve iki iç değerlendirme konumu `path_gap` olarak kayıtlı. Bu, mevcut seçicinin yanlış karar verdiği anlamına gelmez. “Kıpırdanmaksızın” için eski çatı sorusu ayrıca açık. Hedef değişikliği bu karşılaştırmaya eklenmemeli.

**Diğer 95 işaret** içinde altı koşul, tam aramanın doğrulandığı konumlarda verilen hedef anahtarlarıyla P501’e uydu. Bu altıdan geniş zaman gövdesi için hiç olumlu gözlem yok. A3 çağrısı tam arama bilgisini almadığı için altı koşulu şimdilik ayırıyoruz. Üç işaret komşu adaylarına ve aralığa, 44 işaret sözdizimsel ilişkiye, 42 işaret anlama veya göndergeye bağlı. Son iki grupta A3 ölçümü yok.

## Eski kararlarla kesişim

P541’in 908 ortak adresi (yerel kayıt) içinde A3 öğrenme adresi yok. A2 öğrenmede 287, eşik seçiminde 289 ve iç değerlendirmede 332 adres bulunuyor. Bunların bir kısmı daha önce karar tasarımında kullanıldı. Bağımsız genelleme iddiası için uygun değiller.

| Yüzey | İkisi de eşleşti | Yalnız eski seçici | Yalnız kural | İkisi de kaçırdı | Toplam |
|---|---:|---:|---:|---:|---:|
| -madan / -meden | 2 | 8 | 2 | 0 | 12 |
| -CA | 101 | 3 | 1 | 1 | 106 |
| Bu işaretler yok | 694 | 72 | 14 | 10 | 790 |
| Toplam | 797 | 83 | 17 | 11 | 908 |

İki işaret 83 eski kaybın 11’inde, 17 kazanımın üçünde görülüyor. 100 yön değişiminin 86’sında bu yüzeyler yok. Üç yüzey işaretinden biri, dört ana dalın 650 uyuşmazlığından yalnız yedisinde görülüyor. 6.982 koruma konumunda ise 810 kez görülüyor. Bir işaretin bulunması tek başına kazanım veya kayıp kanıtı sağlamaz. 908 adresi eğitim hedefi veya örnek seçme ölçütü yapmıyoruz.

## P543 önerisi

1. Eğitimden önce aynı örnekleri ve aday sırasını kullanan iki kolun planını sabitle. Kontrol kolu P21 özellikleriyle çalışsın. İkinci kol bu iki yüzeyi aday türü ve ek dizisiyle birlikte kullansın. P21 son 2–4 harfi ve komşu sözcükleri zaten kullanıyor. Özellikle -CA için aynı bilgiyi iki kez saymamaya dikkat et.
2. İki kolun öğrenme verisi, yardımcı girdileri, bütçesi ve hedef etiketleri aynı kalsın. Eski A3, mümkünse karşılaştırma için ayrıca raporlansın. Her A3 için kendi A2’si ve ayrı eşik ölçümü gerekecek.
3. İç değerlendirmedeki 105 ayırt edilebilir örneği, toplamı, işaretsiz örneklerdeki kayıpları ve yeni sözcükleri ayrı göster. Doğru ve yanlış kabul, aday eksikleri, erteleme ve gerçek BPE kullanımını ayrı izle. Sonraki karar için belge düzeyinde belirsizlik de raporlanmalı.

P542 bir veri ve sözleşme denetimidir. Ağırlık öğrenilmedi, A2 kalibre edilmedi, P21 ve etiketler değiştirilmedi. Kapalı TEST açılmadı. Eğitim için kullanıcı kararı bekleniyor.
