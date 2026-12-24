# P361 · Dört “oluşacak” örneği

17 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Desenler](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Dört cümlede de “oluşacak” için sıfat-fiil öneriyorum.** Her cümlede açık bir baş ad var. İkisinde hemen sağda, birinde parantez ve belirleyiciden sonra, birinde de beş sözcüklük bir tutar ifadesinin sonunda yer alıyor.

| Örnek | Nitelediği ad | Aradaki bölüm | Öbeğin cümledeki işi |
|---|---|---|---|
| [Desen kayıtları](DESENLER.md) | ciro, olası ortak kapsamda kâr | — | Verginin kaynağını bildiriyor. |
| [Desen kayıtları](DESENLER.md) | devalüasyon | `) bir` | “Sebep olmaz” yargısının öznesi. |
| [Desen kayıtları](DESENLER.md) | bedeli | toplam 168 milyon dolarlık bir | Neyin ödeneceğini belirtiyor. |
| [Desen kayıtları](DESENLER.md) | buhar | — | “Sağlayacaktır” yükleminin öznesi. |

## Kararı belirleyen bağlar

**Ciro ve kâr** birlikte verginin kaynağını anlatıyor. Önceki cümlede de vergi kaybından söz ediliyor. “Oluşacak” yalnız “ciro”yu nitelese de iki ada birden uzansa da sözcüğün görevi aynı. Kaynaktaki “kardan” yazımını bağlamda “kârdan” olarak okudum. Yazımı korudum.

**Devalüasyon** örneğinde parantez içindeki sözcüğü diğer seçeneğin yerine koyabiliyoruz. “Yapılacak bir devalüasyon” ve “oluşacak bir devalüasyon” aynı baş ada bağlanıyor. P15 ilkini sıfat-fiil, ikincisini çekimli fiil olarak etiketlemiş. “Yapılacak”taki edilgenlik bu görev ortaklığını etkilemiyor.

**Bedeli** örneği, sağda görülen ilk ad etiketinde durmanın sakıncasını gösteriyor. Kaynak “toplam”ı ad olarak işaretlemiş. “Neyi ödemeyi reddetti?” sorusu ve “oluşacak bir bedeli ödemeyi reddetti” kısaltması asıl bağlantıyı gösteriyor. “Bedeli”nin iyelik ve belirtme durumu adayları ayrı bir inceleme konusu. Bu sözcüğe yeni etiket vermedim.

**Buhar** örneğinin hemen öncesinde su dolu kabın fırına konması anlatılıyor. “Ekmeğin pişerken sertleşmemesini ne sağlayacaktır?” sorusuna “böylece oluşacak buhar” yanıt veriyor. Ana yüklem “sağlayacaktır”.

## Kaynak ve P21

Dört P15 kaydı da `oluş+Verb+Pos+Fut+A3sg` etiketini taşıyor. Önerdiğim `oluş+Verb+Pos^DB+Adj+FutPart+Pnon` dört aday listesinde de mevcut.

| P21 anahtarı | ID dizisi | Yorum |
|---|---|---|
| TAM_FUT + AGR_3_SING → VERB | 38698 + 224206 + 223729 | Kaynak |
| **PART_FUT → ADJ** | **38698 + 223207** | Önerilen sıfat-fiil |
| PART_FUT → NOUN | 38698 + 223207 | Adlaşmış okuma |

Son iki çözüm aynı fiziksel diziyi taşıyor. Bu nedenle taslakta (yerel kayıt) son türü ve kanonik anahtarı da sakladım. Baş ad her örnekte açık olduğundan ADJ yolunu tercih ettim.

## Eğitimdeki önemli ayrım

[P360’taki “oluşacak ekonomik kayıplarımız”](../p360_olusacak_artacak_archive/SONUC.md) ile birlikte P15 TRAIN’deki beş kullanım incelendi. **P361 dört yeni tercih ekliyor.** Önceki öneri yeniden sayılmadı.

- P361’de “ciro” örneği iç değerlendirmeye ait. Kayıtlı P21 seçimi kaynakla aynı çekimli yolu almış. P259 aynı seçimin dökümünü içeriyor.
- Diğer üç örnek iç eğitimde. Bu adreslerde işaretli hedefler var. Bunlardan modelin ne seçeceği çıkarılamaz.
- Doğal iç eğitimde “oluşacak” için üç çekimli hedef, sıfır sıfat-fiil hedefi var. Üç taslak da uygulanırsa bu sayı dağılımı tersine döner. Bu yalnızca koşullu etiket sayımı (yerel kayıt). Model başarımı hakkında sonuç vermiyor.

Beş örneğin beşinde de bir baş ad bulunması, her yeni “oluşacak” için sıfat-fiili zorunlu kılmıyor. Aynı kökten “bir ortam kimlik uyumsuzluğu oluşacaktır” örneği çekimli kullanımı gösteriyor. Burada ayrıca bildirme eki var. Gelecekteki incelemelerde yalın “oluşacak”ın çekimli kullanımını da karşılaştırmak yararlı olur.

## Durum ve devam

Kararlar (yerel kayıt) ajan taslağıdır. Kaynaklar, P21, eğitim işaretleri, modeller ve ham sınırlar değişmedi. Kapalı TEST açılmadı. Yeni seçici hatası veya bağımsız doğruluk oranı hesaplanmadı.

Arşiv **59.123 adrese ve 779 karta** ulaştı. Sabit listedeki (yerel kayıt) 13 konum ve 9 yazım korunuyor. Dört hedef bu listenin dışındaydı.

**P362 için** [Desen kayıtları](DESENLER.md) örneklerini öneriyorum. Soru parçacığı ile olası başlık sınırı, çekimli fiili ayırt etmek için iki farklı bağlam sağlıyor. Sıradaki iki kayıt (yerel kayıt) hazır.
