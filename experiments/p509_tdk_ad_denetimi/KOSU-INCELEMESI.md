# P509 · TDK ad kanıtı ve kök sınırı

**318 sorgunun tamamı yanıtlandı.** 305 ad için beklediğimiz türde sözlük kanıtı bulundu. 90 hedefin tamamında kaynak çözümle eşleşen bir okuma açıldı. Aynı işlemi önceki doğru seçimin yerine zorunlu uygulasaydık 69 doğru önerinin 66’sı kaynak anahtarından uzaklaşacaktı. Önerim, ad bilgisini özgün yolun yanında saklamak ve çekim kararını ayrı değerlendirmek.

[Koşu sonucu](SONUC.md) · [Yöntem](YONTEM.md) · 90 hedef (yerel kayıt) · 69 doğru öneri (yerel kayıt) · 89 eski seçimin karşılaştırması (yerel kayıt) · [Denetim sayıları](kosu_incelemesi.json)

## 1. Sözlük neyi doğruladı?

| Kayıtlı TDK yanıtının değerlendirmesi | Ad | Konum |
|---|---:|---:|
| Aynı yazımda uygun isim kanıtı | 305 | 783 |
| Aynı yazımda farklı tür | 2 | 2 |
| Yazım farklı | 5 | 11 |
| Özel ad işareti nedeniyle bekletildi | 2 | 3 |
| Açık sonuçsuz yanıt | 4 | 8 |
| **Toplam** | **318** | **807** |

Destek açılmayan 13 ad (yerel kayıt) için 24 konum var. *dakikalık* ile *kurbanlık* yanıtlarında yalnız sıfat etiketi görüldü. *Alevilik* ve *Müslümanlık* özel ad işareti taşıyor. Beş yazım farkının tamamı düzeltme işaretinden geliyor. Örneğin yedi konumdaki *fedakarlık* için dönen madde *fedakârlık*. Sözcükleri otomatik olarak eşitlemedik. Dört sonuçsuz kayıt bu koşudaki tekil sorguları anlatıyor.

## 2. Hedeflere aktarım

[P508’de](../p508_train_lik_aktarimi/KOSU-INCELEMESI.md) 90 hedef zaten sözlük kanıtı olmadan biçimsel uyuşma gösterdiği için seçilmişti. TDK bu 17 adın tamamına isim kanıtı sağladı. 90 konumun hiçbirinde kaynak anahtarı P21’in özgün listesinde yoktu. Ek okuma, aday listesine ya da üretim sistemine yazılmadı. **90/90, seçilmiş hedeflerin sözlük desteğini ölçüyor.** Buradan genel model doğruluğu hesaplanamaz.

| Hedefte açılan ek okumalar | Konum |
|---|---:|
| Yalnız bir yeni okuma | 33 |
| Belirtme veya üçüncü tekil iyelik | 32 |
| İkinci veya üçüncü tekil iyelik | 22 |
| İlgi veya ikinci tekil iyelik | 2 |
| İkinci çoğul iyelik veya ek fiilli iki okuma | 1 |

Son dört satır birlikte 57 belirsiz konum. Bunların 56’sında iki, “edebiyatçılığınız” örneğinde üç yeni okuma var. Tek yeni okuma çıkan 33 konumun 23’ü aynı “aracılığıyla” yazımında. Bu 33 konumda özgün adaylar da duruyor.

Geniş inceleme geçmişinin dışındaki **sekiz adın 17 konumunun tamamı** destek aldı. Bunlar liderlik (8), imparatorluk (2), milliyetçilik (2), edebiyatçılık, algınlık, sahanlık, doktorluk ve avcılık. Yalnız “milliyetçiliğe” tek yeni okuma verdi. Diğer 16 konumda hedefle birlikte rakip var.

Bu grubun ölçütü geçmiş inceleme kayıtlarıdır. P436’nın iç eğitim geçmişi dışında kalan tek örnek “ezikliği”. Kayıtlı doğru öneride başlangıç *ezik + lik*, TDK görünümünde *eziklik*. İyelikle biten yorum ikisinde de mümkün. Tek örnekten eğitimde görülmemiş kökler hakkında genelleme yapılamaz.

## 3. Kontrollerdeki riskin kaynağı

717 kontrol, kaynakla biçimsel eşleşme göstermeyen konumlardan seçildi. TDK kanıtı alan 693 kontrolde yeni rakip görünmesi bu seçimle ilişkili. 24 kontrolde ek okuma açılmadı. Aşağıdaki gruplar 693 konumu birer kez sayar.

| Yeni rakibin kaynağı | Konum |
|---|---:|
| Kaynak yolu özgün adaylarda var ve kendisinden yeni bir görünüm çıkıyor | 630 |
| Kaynak yolu özgün adaylarda var, rakip yalnız başka bir adaydan çıkıyor | 24 |
| Kaynak yolu özgün adaylarda yok | 39 |

630 konumda kaynak yolundan üretilen görünüm, türetme sınırından sonraki olayları ve son türü koruyor. Örneğin *üye + lik + e* ve *üyelik + e* aynı yönelme ekini taşıyor. İki gösterimin kök ve olay anahtarları farklı. Ek bir okumanın kaynakla ayrışması, dil bilgisi hatası veya gerçekleşmiş yanlış seçim olarak sayılmamalı.

**69 doğru öneri 717 kontrolün içinde.** Özgün 69 yol da yerinde. 68 konumda yeni rakip çıktı. Önceden adaylarda bulunan bir ek görünüm yoktu.

- 66 konumda rakip doğrudan eski doğru yolun kendisinden geliyor. Bunların 12’sinde tek ek okuma, 54’ünde iki ek okuma var. Doğrudan gelen görünüm çekim zincirini korurken kök sınırını değiştiriyor.
- “kaçakçılığında” ile “kendiliğinden” için rakip yalnız başka adaydan geliyor. İkinci örnekte kayıtlı seçim zarf, TDK destekli seçenekler *kendilik* adıyla başlıyor.
- “fedakarlığı” için madde yazımı farklı olduğundan yeni görünüm açılmadı.

## 4. Kayıtlı seçimlerin yerine yazılsaydı

807 konumdan 89’unda eski öneri kayıtlı. Her konum için yalnız o önerinin kendi yolundan çıkan ek okumaya baktık. 86 konumda tam birer görünüm vardı. Kalan üçünde eski yolun korunacağını varsaydık.

| Eski öneri | Konum | Hedefle yeni eşleşme | Eski eşleşme kaybı |
|---|---:|---:|---:|
| Doğru | 69 | 0 | 66 |
| Hedef adaylarda var, başka yol seçilmiş | 8 | 0 | 0 |
| Hedef özgün adaylarda yok | 12 | 11 | 0 |

Bu varsayımda net fark **11 − 66 = −55** tam anahtar eşleşmesi olurdu. Eşleşen 11 konumun tümü 90 hedef içinde. Eski seçimin bulunmadığı 79 hedef için bu hesap yapılmadı. A3 tekrar puanlanmadı ve A2 kabulü ölçülmedi.

Tek yeni okuma koşulu da koruma sağlamıyor. Tüm grupta tek ek okumalı 153 konumun 33’ü hedef, 120’si kontrol. Eski öneriye sahip bu tür konumlarda beş olası kazanıma karşı 12 eski doğru yol risk altında.

## 5. P510 önerisi

**Tek pakette aynı 807 konumun kök sınırını ve çekim zincirini ayrı karşılaştıralım.** Tam anahtar ölçüsünü koruyalım. TDK görünümünü özgün yolun yanında tutup 630 kontrolün kaçında farkın yalnızca üretken türetme ile madde başı gösterimi arasında kaldığını, başka adayların getirdiği kişi ve hâl farklarından ayıralım. 57 çoklu hedefi ve 69 doğru öneriyi aynı pakette izleyelim. Sonucu aday eleme veya etiket değiştirme talimatı olarak kullanmayalım.

Altı bağlamı (yerel kayıt) ayrıca işaretledim. Beş “başkanlığında” ve bir “uzaklığında” kaydında kaynak ikinci tekil iyelik ve bulunma veriyor. “Aziz Yıldırım’ın başkanlığında” gibi açık üçüncü kişi tamlayanları, üçüncü tekil iyelik okumasını destekliyor. “kendi başkanlığında” için daha geniş bağlam gerekebilir. Bunlar ajan inceleme notları. Hiçbir kaynak etiketi düzeltilmedi ve altı örnek 90 hedeften çıkarılmadı.

## Denetim

[Koşu makbuzu](runs/20261221T201600768479Z/receipt.json) ile 12 çıktı, 3.348 kaynak, 18 paket dosyası ve kayıtlı 40 sınama doğrulandı. TDK yanıt kayıtları (yerel kayıt), sorgu önbelleği, 1.363 fiziksel iz, 538 yazım ve 807 adres karşılaştırıldı. P508’in iki eski rakipli doğru önerisi bu gruba eklenmedi.

Ajan taslağı ve iç TRAIN incelemesi. Yeni sorgu, deney tekrarı, eğitim, kalibrasyon veya kapalı TEST kullanımı yok. [Kararlı P21](../early/P021/README-STABLE.md), 345.127 kimlik, sözlük, etiketler ve üretim korundu. P503 kararı (yerel kayıt) sürüyor.
