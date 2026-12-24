# P274 · “İstemeden” ile “farkına varmadan” aynı şeyi mi anlatıyor?

15 Aralık 2026 · [Beş inceleme kartı](INCELEME.md) · Öneriler (yerel kayıt) · [Özet](summary.json) · [Makbuz](receipt.json)

**Beş konumda da zarf-fiil yolunu öneriyorum.** Üç “istemeden” örneğinde gönüllülük veya niyet, iki “farkına varmadan” örneğinde farkındalık öne çıkıyor. Bir kişi istemediği bir işi bilinçli yapabilir. Bir sonucu amaçlamamış olsa bile ortaya çıktığında fark edebilir.

| Konum | Metindeki ipucu | En güçlü okuma | Olay hakkında ne söyleniyor? |
|---|---|---|---|
| R070 · 2.1.3614/19 | isteyerek veya **istemeden** | Kasıtlı ve kasıtsız yükleme iki olasılık. | “Yükleyebilir” belirli bir yüklemenin gerçekleştiğini söylemiyor. |
| R072 · 3.314.42/13 | sanayicinin **istemeden** … zorlandığını | Baskı altında gönülsüzlük. | Konuşmacının baskı iddiası aktarılıyor. İşin yapılıp yapılmadığı belirsiz. |
| R073 · 3.321.27/50 | – **istemeden** – meydana çıkarmışlardır | Yazar sonucu amaçlanmamış olarak sunuyor. | Sonucun ortaya çıktığı yazarın iddiası. Araştırmacıların gerçek niyeti bilinmiyor. |
| R111 · 1.2.748/18 | bunu farkına **varmadan** yaparız | Kişi kendi davranışının hesaplı olduğunu fark etmiyor. | Geniş zamanda bir genelleme yapılıyor. |
| R112 · 1.8.120/14 | farkına **varmadan** mezara bir adım yaklaşıyorlardı | Kişiler süren değişimi fark etmiyor. | Anlatıcı geçmişteki yaklaşmayı anlatıyor. Varış bildirmiyor. |

## Aynı çözümleme, farklı yorumlar

**R072’de istemeyen kim?** “İstemeden” tırnağın dışında kaldığı için konuşmacının sözü kazara söylemiş olması da düşünülebilir. “Sanayicinin … zorlandığını” yapısı ve baştaki “zorluyorlar” ifadesi, gönülsüzlüğün sanayiciye bağlanmasını destekliyor. İki yorumda da sözcük bir eylemin nasıl gerçekleştiğini niteliyor.

**R073’te amaçlanan ne?** Çizgiler arasındaki “istemeden” çıkarılınca yazarın sonuç iddiası kalıyor. Ara söz, yazarın bu sonuca yüklediği niyeti gösteriyor. Sonucun amaçlanmamış olmasıyla istenmeyen bir sonuç olması arasındaki ayrım kesinleşmiyor. Araştırmacıların sonucu fark etmediklerine ilişkin kanıt yok.

**R111 ve R112’de “varmak” neye bağlanıyor?** R111’de “bunu” sözcüğü önceki “hesaplı hareket ederiz” ifadesine dönüyor. “Farkına varmadan” çıkarıldığında “hem bunu yaparız” kalıyor. R112’de “farkına” sözcüğü “varmak” ile, “mezara” ise “yaklaşmak” ile bağ kuruyor. “Mezara varmadan önce” yorumu “farkına” sözcüğünü bağlantısız bırakır. İlk bölümdeki “bırakmadan” ayrı bir konum ve bu önerinin dışında.

## Zaman örneği neden ayrı?

R070 ile R071 aynı belgede ve aynı “istemeden” adaylarına sahip. R070’te “isteyerek veya istemeden” iki seçenek sunuyor. R071’de “bu tür bir sertifikayı **istemeden önce**” ifadesinde istenen nesne sertifika. “Önce” ek bilgi sağlama ile talep arasındaki sırayı kuruyor. R071 yalnız karşılaştırma için kullanıldı. Tam yol kararı açık kaldı.

## Sonraki incelemelerde kullanılabilecek ölçüt

Önce hedef sözcüğün hangi fiile ve kime bağlandığını belirle. Ardından dört soruya ayrı yanıt ver.

1. Kişi bunu yapmak istiyor mu?
2. Ortaya çıkan sonucu amaçlıyor mu?
3. O anda davranışının veya sonucun farkında mı?
4. Yüklem ne bildiriyor? Olasılık, aktarılan iddia, genelleme ve süren olay farklı çıkarımlara izin verir.

Metnin yanıtlamadığı soruları açık bırak. Anlamdaki bir belirsizlik, iki okuma da aynı zarf-fiil yoluna çıkıyorsa morfolojik öneriyi tek başına engellemiyor.

## Kayıt ve doğrulama

Karşı okumalar (yerel kayıt) kararlar yazılmadan önce kaydedildi. Önceki hedefler biliniyordu. İnceleme verisinde (yerel kayıt) beş farklı TRAIN belgesindeki beş konum, P266’nın ilk notları, hedef sözcüklerin bağlandığı ifadeler ve R071 karşılaştırması bulunuyor.

| Kayıtlı yol | Öneri | Korunan kök kimliği | Konumlar |
|---|---|---|---|
| iste + me + den | iste + meden | `ZL:11229` | R070, R072, R073 |
| var + ma + dan | var + madan | `ZL:25172` | R111, R112 |

Her konumda P15 kaynak adayları ve P21 eğitim aralığında iki yol da doğrulandı. `VN_MA + CASE_ABL` yerine `CONV_MADAN` öneriliyor. Kök, tür ve yazılış korunuyor. Yeni bir aday veya anlam etiketi modele eklenmedi.

[P273’teki](../p273_madan_obligation/SONUC.md) 36 öneriyle birlikte ilk 50 konumun **41’i için ajan taslağı var, 9’u açık**. Altı anlam sorusu ile B05’in kökü, B06’nın öznesi ve R023’ün tabanı kaldı. Sayılar model başarısını ölçmüyor. Kaynak, eğitim maskesi, P21, A1 sözleşmesi ve A2/A3 korundu. Deney, eğitim veya puanlama yapılmadı. Kapalı TEST açılmadı.

## P275 önerisi

R084–R086’daki “zaman kaybetmeden” ve “vakit kaybetmeden” kullanımlarını inceleyelim. “Hemen” anlamının hangi bağlamlarda öne çıktığını, “ümitlerimizi kaybetmeden” ve “özgünlüğünden hiçbir şey kaybetmeden” örnekleriyle karşılaştıralım.
