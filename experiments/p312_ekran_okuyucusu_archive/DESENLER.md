# P312 · İki “Ekran Okuyucusu’nun” örneği

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

D280’deki iki konum ana incelemedir. Aynı adres başka kartlarda da görünebilir. Köşeli ayraçlar incelenen sözcüğü gösteriyor. Adresten sonraki sözcük indisi sıfırdan başlıyor. Öneriler uygulanmamış ajan taslağıdır.

## D280 · Ekran Okuyucusu’nun · iki kullanım

[İnceleme](SONUC.md) · 2 konum

**Programın adı iki cümlede hangi görevi üstleniyor?**

İki cümlede de program, alt cümledeki eylemi yapan özne. Biri okuma eylemini, diğeri sesin kullanılmasını anlatıyor. İkisi de “Ekran Okuyucusu” adının sonuna ilgi eki getiriyor.

İki konum aynı belge ve aynı yazılıştan geliyor. Kaynak etiketlerini korumayı öneriyoruz. Mevcut P21 adayıyla kök uyuşmazlığı iki konumda da sürüyor.

Önce program adının sınırını ve hangi eyleme bağlandığını bul. Kök türünü, adın içindeki iyeliği ve dış hâli ayrı göster.

| Adres | Kaynak satırı | Bağlantı | Eylem biçimi | P21 |
|---|---|---|---|---|
| 2.1.5323/1 | 192935 | okumasını | oku + ma + sı + nı | ROOT_GAP |
| 2.1.5387/1 | 193859 | kullandığı | kullan + dığ + ı | ROOT_GAP |

Özgün seçim alanları (yerel kayıt) · İlişkiler ve kararlar (yerel kayıt)

## D281 · Bilgileri okumasını sağlayabilir

[İnceleme](SONUC.md) · 10 konum

**Okuyucusu’nun hangi sözcükle iyelik bağı kuruyor?**

“Okumasını” içindeki oku + ma + sı + nı dizisinde -sı, ilgi ekli özneye bağlanıyor. Okuyan Ekran Okuyucusu, okunan ise ekrandaki bilgiler. Sağlanabilen şey okuma eyleminin tamamı.

“Bilgileri” ve “okumasını” iki ayrı eyleme bağlanan nesneler. Daha sonra gelen “klavyenin” başka bir yan cümle başlatıyor.

İlgi ekli adı hemen yanındaki sözcüğe bağlama. Araya sıfat ve nesne girse de adlaşmış eylemdeki iyeliği kontrol et.

### 2.1.5323/1 · Okuma eyleminin öznesi

> Ekran [Okuyucusu'nun] ekrandaki bilgileri okumasını sağlayabilir , klavyenin belirli tuş vuruşlarına nasıl tepki vereceğini ayarlayabilir ve belirli görsel öğelerin görüntülenip görüntülenmeyeceğini denetleyebilirsiniz .

“Ekrandaki bilgileri” okuyan program. “Okumasını” bir eylem adı. Üzerindeki -sı, ilgi ekli özneyle bağ kuruyor. Son -nı, okuma olayını “sağlayabilir”in nesnesi yapıyor. “Bilgileri” ise okuma eyleminin nesnesi. Sonraki “klavyenin” ayrı bir öbek başlatıyor.

| Adres | Sözcük | P15 seçimi |
|---|---|---|
| 2.1.5323/0 | Ekran | ekran+Noun+A3sg+Pnon+Nom |
| 2.1.5323/2 | ekrandaki | ekran+Noun+A3sg+Pnon+Loc^DB+Adj+Rel |
| 2.1.5323/3 | bilgileri | bilgi+Noun+A3pl+Pnon+Acc |
| 2.1.5323/4 | okumasını | oku+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Acc |
| 2.1.5323/5 | sağlayabilir | sağla+Verb+Pos^DB+Verb+Able+Aor+A3sg |
| 2.1.5323/7 | klavyenin | klavye+Noun+A3sg+Pnon+Gen |
| 2.1.5323/10 | vuruşlarına | vur+Verb+Pos^DB+Noun+Inf3+A3pl+P3sg+Dat |
| 2.1.5323/13 | vereceğini | ver+Verb+Pos^DB+Noun+FutPart+A3sg+P3sg+Acc |
| 2.1.5323/14 | ayarlayabilir | ayarla+Verb+Pos^DB+Verb+Able+Aor+A3sg |

**İç bağ** · Ekran Okuyucusu’nun → okuma**sı**. Okunan nesne “ekrandaki bilgileri”.

**Dış bağ** · Bütün okuma olayı “okuması**nı** sağlayabilir” yapısında belirtme eki alıyor.

## D282 · Kullandığı sesin hızını

[İnceleme](SONUC.md) · 8 konum

**İki ilgi eki aynı cümlede nasıl ayrılıyor?**

Program adı “kullandığı” içindeki -ı ile bağ kuruyor. “Kullandığı” sıfat-fiili ses adını niteliyor. “Sesin” ise hızını, şiddetini ve aralığını sözcüklerindeki iyeliğin tamlayanı.

Değiştirilen üç özellik sese ait. Program, o sesi kullanan özne. “Okuyucusu’nun” ile “sesin” farklı bağlar kuruyor.

Önce sıfat-fiil öbeğini sınırla. Sonraki ilgi ekini birbirine bağlı tüm iyelikli adlarla eşleştir.

### 2.1.5387/1 · Sesi kullanan program

> Ekran [Okuyucusu'nun] kullandığı sesin hızını , şiddetini veya aralığını değiştirebilirsiniz .

“Kullandığı” sıfat-fiilinin öznesi Ekran Okuyucusu. Son -ı bu özneyle bağ kuruyor. Sıfat-fiil “ses” adını niteliyor. “Sesin” üzerindeki ilgi eki ise “hızını”, “şiddetini” ve “aralığını” sözcüklerindeki iyelikle eşleşiyor. Değiştirilebilenler bu üç özellik.

| Adres | Sözcük | P15 seçimi |
|---|---|---|
| 2.1.5387/0 | Ekran | ekran+Noun+A3sg+Pnon+Nom |
| 2.1.5387/2 | kullandığı | kullan+Verb+Pos^DB+Adj+PastPart+P3sg |
| 2.1.5387/3 | sesin | ses+Noun+A3sg+Pnon+Gen |
| 2.1.5387/4 | hızını | hız+Noun+A3sg+P3sg+Acc |
| 2.1.5387/6 | şiddetini | şiddet+Noun+A3sg+P3sg+Acc |
| 2.1.5387/8 | aralığını | aralık+Noun+A3sg+P3sg+Acc |
| 2.1.5387/9 | değiştirebilirsiniz | değiş+Verb^DB+Verb+Caus+Pos^DB+Verb+Able+Aor+A2pl |

**İç bağ** · Ekran Okuyucusu’nun → kullandığ**ı**. Bu sıfat-fiil “ses” adını niteliyor.

**Dış bağ** · Sesin → hız**ı**nı, şiddet**i**ni veya aralığ**ı**nı. Üç özellik de “değiştirebilirsiniz”in nesnesi.

## D283 · Ekran Okuyucusu ve diğer programlar

[İnceleme](SONUC.md) · 9 konum

**İlgi eki olmadığında aynı araç adı nasıl çözümleniyor?**

2.1.5383/3 konumunda “Ekran Okuyucusu” ve “diğer programlar” birlikte “okuyabilirler”in öznesi. Ad yalınken de -su var. P21’in üç yolundan biri kaynağın oku + yucu + su çözümlemesini karşılıyor.

Öbür iki yol aynı yazılışı farklı biçimde açıklıyor. Kaynakla uyumlu olan yolun sunulması, modelin bu yolu seçtiğini göstermiyor.

Aynı araç adının yalın biçimini temel alarak adın içinde kalan -su ile sonradan gelen -nun ekini ayır.

> Evet , Ekran [Okuyucusu] ve diğer programlar ekrandaki metinleri , düğmeleri , menüleri , dosya adlarını ve diğer öğeleri ve hatta tuş vuruşlarını sesli okuyabilirler .

“Ekran Okuyucusu ve diğer programlar” birlikte özne. Yalın biçimde -su korunuyor. Üç yoldan biri oku- türetimiyle eşleşiyor.

| Kayıtlı yol | Fiziksel parçalar | Kimlikler | P21 hedef anahtarıyla aynı mı? |
|---|---|---|---|
| okuyucu/NOUN + POSS_3_SING → NOUN | Okuyucu + su | [6619, 224069] | Hayır |
| oku/VERB + V_AGENT + POSS_3_SING → NOUN | Oku + yucu + su | [38507, 224315, 224069] | Evet |
| oku/VERB + V_INHERENT + ZERO_NOUN + POSS_3_SING → NOUN | Oku + yucu + su | [38507, 223419, 224069] | Hayır |

## D284 · Kaynak ve tek fiziksel yol

[İnceleme](SONUC.md) · 3 konum

**İki kesmeli örnekte hangi parçalar uyuşuyor?**

P8 ve P15’te üçer seçenek var. İkisi oku- fiilinden türetimi Prop etiketinin farklı sıralarıyla veriyor. Biri Okuyucu özel adını kullanıyor. Kaynak her iki konumda türetimi seçmiş. Tek fiziksel yol Okuyucu + su + kesme + nun.

İki gösterimde de üçüncü tekil iyelik ve ilgi ortak. Kök, kök türü, türetim ve son sözcük türü farklı. P21’de kaynağın beklediği tam yol yok. İki ROOT_GAP kaydını seçici hatası saymadık.

Kaynakta Prop bilgisi türetim sonrasında da bulunabiliyor. Kaynak etiketini, kanonik anahtarı ve yüzeydeki parçaları ayrı tut.

| P8 ve P15 seçeneği | İlk etiket olarak seçilen konum | Kök gösterimi |
|---|---|---|
| Okuyucu+Noun+Prop+A3sg+P3sg+Gen | 0 | Özel ad |
| oku+Verb+Pos^DB+Noun+Agt+A3sg+P3sg+Prop+Gen | 2 | Fiilden ad |
| oku+Verb+Pos^DB+Noun+Agt+Prop+A3sg+P3sg+Gen | 0 | Fiilden ad |

| Kayıt | Anahtar | Yüzey yorumu |
|---|---|---|
| P21’in beklediği kaynak yolu | oku/VERB + V_AGENT + POSS_3_SING + CASE_GEN → NOUN | Oku + yucu + su + nun |
| Önbellekteki tek yol | okuyucu/PROPN + POSS_3_SING + CASE_GEN → PROPN | Okuyucu + su + ’ + nun |

Önbellekteki tek yolun kimlikleri · [239244, 224069, kesme, 223551]. Kesme, kök ve eklerden ayrı bir yerleşim parçası. Kaynak yolu fiziksel olarak sunulmadığından ona kimlik dizisi atanmadı.

İki kaynak satırının seçimleri, özgün kayıt ve P12 alanlarıyla eşleşiyor. P12 sözlük eşlemelerinde oku veya okuyucu için bir şablon yok. Kök ve son türü farklı olan iki anahtar, etiket sırasını değiştirerek eşitlenemez.

## D285 · Okuyucu ailesi · 18 konum

[İnceleme](SONUC.md) · 18 konum

**Sözlük maddesi ve türetilmiş sözcük aynı ekleri alabiliyor mu?**

Kesmesiz 15 konumun sekiz yazılışında hem oku + yucu yolu hem okuyucu ad kökü var. Kaynak her seferinde türetimi seçmiş. Türetimden sonraki ek kimlikleri iki yolda da aynı. Yedi konumda sonraki ek dizisi boş, sekizinde en az bir ek var.

İki yolun dış eklerinin eşleşmesi tüm çözümlemeyi eşitlemez. Örnekler yedi belgeden geliyor. İnsan, rol ve uygulama adları farklı bağlamlarda kullanılıyor.

Gelecekte sözcük maddesi olarak okuyucu, türetim olarak oku + yucu, bağlama göre de adın görevi tutulabilir. Bu öneri eğitim etiketlerine uygulanmadı.

| Yazılış | Konum | Kaynak yolunun parçaları | Aynı çekimdeki ad yolu | Ortak dış ek kimlikleri |
|---|---|---|---|---|
| okuyucular | 2 | oku + yucu + lar | okuyucu + lar | [222970] |
| Okuyucu | 4 | Oku + yucu | Okuyucu | Ek yok |
| okuyucu | 3 | oku + yucu | okuyucu | Ek yok |
| okuyucuların | 2 | oku + yucu + lar + ın | okuyucu + lar + ın | [222970, 223533] |
| Okuyucular | 1 | Oku + yucu + lar | Okuyucu + lar | [222970] |
| Okuyucusu | 1 | Oku + yucu + su | Okuyucu + su | [224069] |
| okuyucumuz | 1 | oku + yucu + muz | okuyucu + muz | [224093] |
| okuyucularımla | 1 | oku + yucu + lar + ım + la | okuyucu + lar + ım + la | [222970, 224027, 223975] |

15 adresteki yol çiftleri ve UD alanları (yerel kayıt) ayrı saklandı. BOUN TRAIN içinde “okuyucular” ve “okuyucusu” örnekleri lemma alanında okuyucu, MISC alanında DerivedFrom=oku taşıyor. Bu, iki bilginin birlikte tutulabildiğini gösteriyor. Bu örnekler hedef cümlelere etiket sağlamıyor.

## D286 · Yönetici’yi veya Okuyucu’yu

[İnceleme](SONUC.md) · 6 konum

**Aynı sözlük girdisi kesmeli rol adında nasıl kullanılıyor?**

“Okuyucu’yu” seçmek eyleminin nesnesi. P8’de ad kökü seçilmiş. Önbellekteki tek yol Okuyucu + kesme + yu. Bu yol ve “Okuyucusu’nun” aynı 113. satırdaki okuyucu girdisinden geliyor.

Rol adında -su yok ve kesme kökün hemen ardından geliyor. Program adında -su kesmeden önce. Rol adındaki “oku tıklatın” ifadesinde kaynak “oku” sözcüğünü ok + u olarak etiketliyor.

Özel adın sözlük girdisini ve kesmenin yerini birlikte denetle. Bir rol adındaki kök seçimini aynı sözcükle kurulan bütün araç adlarına taşıma.

> Yönetici'yi veya [Okuyucu'yu] seçmek için oku tıklatın .

| Kullanım | Sözlükten gelen okuma | Kök kimliği | Kayıtlı parçalar |
|---|---|---|---|
| Okuyucu'yu | ROOT_NAME | 297279 | Okuyucu + ’ + yu |
| Okuyucusu'nun | INFLECTED_TITLE | 239244 | Okuyucu + su + ’ + nun |

| Adres | Sözcük | P15 seçimi |
|---|---|---|
| 2.1.837/0 | Yönetici'yi | Yönetici+Noun+A3sg+Pnon+Prop+Acc |
| 2.1.837/1 | veya | veya+Conj |
| 2.1.837/3 | seçmek | seç+Verb+Pos^DB+Noun+Inf1+A3sg+Pnon+Nom |
| 2.1.837/5 | oku | ok+Noun+A3sg+Pnon+Acc |
| 2.1.837/6 | tıklatın | tıklat+Verb+Pos+Imp+A2pl |

S04 sözlüğü (yerel kayıt) 113. satırda okuyucu adını içeriyor. İki özel ad okumasının kaynak sözlük kimliği aynı. Fiziksel kök kimlikleri farklı.

## D287 · Okumasını ve kullandığı

[İnceleme](SONUC.md) · 22 konum

**Alt cümledeki eylemler başka yerlerde de aynı biçimde mi etiketlenmiş?**

İki “okumasını” örneğinde de eylem adı, üçüncü tekil iyelik ve belirtme var. 20 “kullandığı” konumunun 15’inde kaynak sıfat, beşinde ad çözümlemesi vermiş. Hedef cümlede nitelediği “ses” açıkça yazılı.

P21’de “okumasını” tek yolla, “kullandığı” 15 yolla kayıtlı. 15 yol sayısı ile 15 sıfat etiketi ayrı sayımlardır. Üstverisi olmayan tek yollu konumlarda yazılışın tam sıklık kaydı ve önbellek karşılaştırıldı.

Sıfat-fiilin nitelediği açık bir ad bulunup bulunmadığına bak. Salt biçim sıklığından sözcük türünü çıkarma.

| Yazılış | P15 seçimi | Konum | Önbellekte yol |
|---|---|---|---|
| kullandığı | kullan+Verb+Pos^DB+Noun+PastPart+A3sg+P3sg+Nom | 5 | 15 |
| kullandığı | kullan+Verb+Pos^DB+Adj+PastPart+P3sg | 15 | 15 |
| okumasını | oku+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Acc | 2 | 1 |

| Hedefe bağlı sözcük | Kaynakla uyumlu yol | Parçalar | Kimlikler |
|---|---|---|---|
| okumasını | oku/VERB + VN_MA + POSS_3_SING + CASE_ACC → NOUN | oku + ma + sı + nı | [38509, 223150, 224063, 223469] |
| kullandığı | kullan/VERB + PART_DIK + POSS_3_SING → ADJ | kullan + dığ + ı | [23600, 223380, 224054] |

Okumasını ve Okuyucu’yu için sözcük bazında önbellek ile tam sıklık kaydı aynı anahtarı gösteriyor. Bu iki biçim için konuma özgü bir sıralama kararı varsaymadık.

## D288 · Kesmeli ilgi biçimleri · 25 konum

[İnceleme](SONUC.md) · 25 konum

**Türetimli ve ilgi ekli diğer özel adlarda da tek yol mu var?**

Kaynakta Agt, Prop ve P3sg taşıyıp Gen ile biten 25 kesmeli TRAIN konumunun ikisi Ekran Okuyucusu’nun. Bu iki konumda birer yol ve ROOT_GAP, kalan 23 konumda sıfır yol ve NO_NATIVE_PATH var.

Küme kaynakta Agt etiketinin bulunmasına göre seçildi. Sonuçları tüm kesmeli adlara genelleyemeyiz. 25 sayısı hedefleri de içeriyor.

Boş aday listesini, aday olduğu hâlde beklenen kökün bulunmadığı durumlardan ayrı say.

| Yazılış | Konum | İlk çözümleme | Son yol | Boşluk türü |
|---|---|---|---|---|
| Yöneticisi'nin | 9 | 0 | 0 | NO_NATIVE_PATH |
| Görüntüleyicisi'nin | 7 | 2 | 0 | NO_NATIVE_PATH |
| Düzenleyicisi'nin | 1 | 2 | 0 | NO_NATIVE_PATH |
| İzleyicisi'nin | 6 | 2 | 0 | NO_NATIVE_PATH |
| Okuyucusu'nun | 2 | 1 | 1 | ROOT_GAP |

## D289 · Olay Görüntüleyicisi ve Kapanma Olayı Görüntüleyicisi

[İnceleme](SONUC.md) · 27 konum

**Görüntüleyicisi ile biten bütün adlar aynı aracı mı gösteriyor?**

Teknik belgede 26 konumda “Olay Görüntüleyicisi”, birinde “Kapanma Olayı Görüntüleyicisi” geçiyor. 19 kesmeli konumda son yol yok. Sekiz kesmesiz konumda kaynak anahtarı mevcut.

Aynı son sözcüğü paylaşan iki ad, ayrı bağlamlarda incelenmeli. İki “Görüntüleyicisi’ndeki” örneğinde bulunma ekinden sonra -ki de var. Yedi ilgi örneği D288’de de yer alıyor.

P313’te önce 26 adın çekimlerini eşleştir. Uzun adı ayrı karşılaştırma olarak tut ve -nde ile -ndeki biçimlerinin bağlandığı sözcükleri incele.

| Olay Görüntüleyicisi · son sözcük | Konum | Kaynak anahtarı adaylarda |
|---|---|---|
| Görüntüleyicisi'ndeki | 2 | 0 |
| Görüntüleyicisi'nde | 3 | 0 |
| Görüntüleyicisi | 7 | 7 |
| Görüntüleyicisi'ni | 7 | 0 |
| Görüntüleyicisi'nin | 7 | 0 |

| Adres | Bağlam | P15 kaynak etiketi | P21 kaydı |
|---|---|---|---|
| 2.1.5543/2 | Kapanma Olayı [Görüntüleyicisi] tarafından sağlanan verileri  | görüntüle+Verb+Pos^DB+Noun+Agt+A3sg+P3sg+Nom | Aday üstverisi |

[Kaynak ve yöntem](KAYNAKLAR.md) · Aday kanıtı (yerel kayıt) · [Sonuç](SONUC.md)
