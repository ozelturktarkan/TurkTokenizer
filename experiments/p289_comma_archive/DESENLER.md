# P289 · Virgül sınırı ve morfolojik kararlar

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kart verisi](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

“Odak” her cümlede önceki deneyin izlediği tek sözcük. “Bitişik” bir virgülün hemen solundaki veya sağındaki sözcüğü gösterir. Birden çok tabloda aynı konuma rastlanabilir. Virgülün ve sözcüğün başlangıçları özgün metinde sıfırdan sayılır.

## D61 · Boşluksuz virgül · 16 odak

[İnceleme](SONUC.md) · 16 konum

**Virgül, sözcüğün morfolojik çıktısını nasıl etkiledi?**

P243 ve P244 aynı A1, A3 ve A2 bileşenlerini kullandı. Virgülün hemen sağındaki 15 hedefin 11’i BPE’den morfolojik kabule geçti. Ek cümlede komşu “gelir” ad yolundan fiile geçti.

Altı hedef için kaynak, bağlam ve tam yol uyuşuyor. Diğer kabuller ayrı inceleme gerektiriyor. Bu 16 cümle önceden seçilmiş eğitim kayıtları.

İki harfe bitişen virgülün sınır etkisini, aday sırasını, kabulü ve son ID dizisini ayrı izle. Özgün cümleyi ve virgülü koru.

| Odak | Bağlam | P243 çıkışı | P244 önerisi | P244 çıkışı |
|---|---|---|---|---|
| TÜKETİM | ÜRETİM,TÜKETİM VE VERİMLİL | BPE [92, 768, 83, 77, 92, 2036] | tüketim/NOUN [65446] | BPE [92, 768, 83, 77, 92, 2036] |
| Ben | urşun askerlerim,Ben de tıpkı Te | BPE [465] | ben/PRON [77576] | MORPH [77576] |
| Ve | eyhaneler içinde,Ve erkekler, ö | BPE [94, 109] | ve/CONJ [68051] | MORPH [68051] |
| çarpıktır | bakışı yanlıştır,çarpıktır. | BPE [1252, 120, 368, 400] | çarpık/ADJ + COP_GENERAL + AGR_3_SING [137164, 222943, 223729] | BPE [1252, 120, 368, 400] |
| diskolara |  gezmeyi dozmayı,diskolara neyin gitme | BPE [283, 123, 611, 586] | disko/NOUN + NUMBER_PL + CASE_DAT [188797, 222970, 223480] | MORPH [188797, 222970, 223480] |
| maliyetin | hesaba katılırsa,maliyetin 2 milyon st | BPE [278, 315, 561, 269] | maliyet/NOUN + CASE_GEN [27722, 223534] | MORPH [27722, 223534] |
| Fang'a | y Tekstil Bürosu,Fang'a şunu söylem | BPE [78, 268, 111, 870] | fang/PROPN + CASE_DAT [131389, 47, 223480] | MORPH [131389, 47, 223480] |
| kaya | m alma ve toprak,kaya ve yeraltı  | BPE [288, 282] | kaya/NOUN [17243] | MORPH [17243] |
| klavye | gitar,geri vokal,klavye,kayıt asita | BPE [115, 284, 126, 314] | klavye/NOUN [233953] | MORPH [233953] |
| glomerulusa | a;Bowman kapsülü,glomerulusa kan getiren | BPE [111, 116, 119, 1015, 125, 356, 305] | öneri yok | BPE [111, 116, 119, 1015, 125, 356, 305] |
| buzula | i yamacı boyunca,buzula paralel uza | BPE [1449, 125, 284] | buzul/NOUN + CASE_DAT [111717, 223480] | MORPH [111717, 223480] |
| trona | imi-kömür madeni,trona madeni üret | BPE [817, 851] | öneri yok | BPE [817, 851] |
| hayata | Yaşlı profesör,hayata son kez, ke | BPE [1865, 311] | hayat/NOUN + CASE_DAT [221700, 223480] | MORPH [221700, 223480] |
| yükümlüye | arh edilen vergi,yükümlüye tebliğ edil | BPE [474, 433, 560, 314] | yüküm/NOUN + WITH + ZERO_NOUN + CASE_DAT [72520, 223656, 223488] | MORPH [72520, 223656, 223488] |
| içe | om: Oval biçimde,içe doğru eğiml | BPE [335, 109] | iç/NOUN + CASE_DAT [9069, 223482] | MORPH [9069, 223482] |
| gelir | maratunga,göreve gelir gelmez anne | MORPH [216933] | gel/VERB + TAM_AOR + AGR_3_SING [216957, 224237, 223729] | MORPH [216957, 224237, 223729] |

P243’te “gelir” dışındaki 15 hedef için grup sınırı kapalıydı. P244’te bu 15 hedefin her birinde sınır açıldı. A3 önerisi olan 13 konumda aynı anahtar ve fiziksel aday korundu. Diğer ikisinde iki sürümde de öneri yok. “Gelir” satırında değişen, komşusunun kabulü ve buna bağlı sıralamadır.

## D62 · Tek boşluk karşılaştırması

[İnceleme](SONUC.md) · 15 konum

**Virgülden sonra bir boşluk eklendiğinde de aynı sonuç çıktı mı?**

P243’teki tek boşluk karşılaştırmasıyla P244’ün özgün yazımdaki çıktısı 14/15 konumda aynı. Tek fark, iki virgülün arasındaki “klavye”.

“TÜKETİM” ve “çarpıktır” için puan eşik altında. “glomerulusa” ve “trona” için desteklenen yol önerilmedi. Öneri yokluğu tek başına sözlük eksikliği göstermez.

Boşluk karşılaştırması tanı amaçlı. P244 yalnız grup sınırı hesabında geçici maske kullandı. Fiziksel çıktı özgün metne ait.

| Sözcük | P243 tek boşluk | P244 puanı | Eşik | P244 özgün metin | İnceleme |
|---|---|---|---|---|---|
| TÜKETİM | BPE [92, 768, 83, 77, 92, 2036] | 0,848777 | 0,876582 | BPE | Eşik altında |
| Ben | MORPH [77576] | 0,977039 | 0,876582 | MORPH | Altı doğrulanmış yol |
| Ve | MORPH [68051] | 0,993825 | 0,876582 | MORPH | Bağlam desteği |
| çarpıktır | BPE [1252, 120, 368, 400] | 0,817596 | 0,876582 | BPE | Eşik altında |
| diskolara | MORPH [188797, 222970, 223480] | 0,951632 | 0,876582 | MORPH | Altı doğrulanmış yol |
| maliyetin | MORPH [27722, 223534] | 0,990810 | 0,876582 | MORPH | Bağlam desteği |
| Fang'a | MORPH [131389, 47, 223480] | 0,935788 | 0,876582 | MORPH | Altı doğrulanmış yol |
| kaya | MORPH [17243] | 0,990570 | 0,876582 | MORPH | Bağlam desteği |
| klavye | BPE [115, 284, 126, 314] | 0,986972 | 0,876582 | MORPH | Bağlam desteği |
| glomerulusa | BPE [111, 116, 119, 1015, 125, 356, 305] | — | — | BPE | Desteklenen öneri yok |
| buzula | MORPH [111717, 223480] | 0,908258 | 0,876582 | MORPH | Altı doğrulanmış yol |
| trona | BPE [817, 851] | — | — | BPE | Desteklenen öneri yok |
| hayata | MORPH [221700, 223480] | 0,992087 | 0,876582 | MORPH | Altı doğrulanmış yol |
| yükümlüye | MORPH [72520, 223656, 223488] | 0,881343 | 0,876582 | MORPH | Kaynak yolu A1’de yok |
| içe | MORPH [9069, 223482] | 0,988684 | 0,876582 | MORPH | Altı doğrulanmış yol |

P243 tek boşluk karşılaştırmasında yalnız hedefin önündeki virgülün ardından bir boşluk eklenmişti. P244’te özgün metin korunarak her uygun virgül sınır hesabında ele alındı. Eşik veya puan yerindeki çizgi o konumda kaydedilmiş sayısal kabul puanı bulunmadığını gösterir.

## D63 · Virgülün iki yanı

[İnceleme](SONUC.md) · 41 konum

**Sınır izni sol ve sağ sözcükleri birlikte mi açtı?**

45 virgülün 21’i iki sözcüğe bitişik. 11’inde iki taraf, dokuzunda tek taraf kabul edildi. Birinde iki taraf da BPE kaldı. İki virgüle komşu “klavye” tek sözcük olarak sayıldı.

41 ayrı konumda 30 geçiş var. Her yeni kabulün doğru olduğu varsayılmadı. Değişmeyen kimi konumlar için ayrıntılı gerekçe yalnız P251’de kayıtlı.

Virgül bazında iki tarafı, sözcük bazında tekil adresi izle. Aynı sözcüğü iki kez sayma.

| Cümle | Virgül | Sol | P244 sol | Sağ | P244 sağ |
|---|---|---|---|---|---|
| ins_875 | 6 | ÜRETİM | MORPH [67036] | TÜKETİM | BPE [92, 768, 83, 77, 92, 2036] |
| ess_1103 | 41 | askerlerim | BPE [559, 1349, 297, 296] | Ben | MORPH [77576] |
| ess_944 | 29 | içinde | MORPH [9069, 224055, 223512] | Ve | MORPH [68051] |
| ess_856 | 106 | yanlıştır | MORPH [69879, 222943, 223729] | çarpıktır | BPE [1252, 120, 368, 400] |
| bio_5 | 33 | dozmayı | BPE [108, 846, 979] | diskolara | MORPH [188797, 222970, 223480] |
| news_1889 | 159 | katılırsa | MORPH [16949, 222990, 224236, 222913, 223729] | maliyetin | MORPH [27722, 223534] |
| pop_1832 | 57 | Bürosu | MORPH [112730, 224069] | Fang'a | MORPH [131389, 47, 223480] |
| tr-wikipedia-000.conllu.xz/1360690 | 183 | toprak | MORPH [64085] | kaya | MORPH [17243] |
| tr-wikipedia-000.conllu.xz/1910675 | 23 | gitar | MORPH [217806] | geri | MORPH [217302] |
| tr-wikipedia-000.conllu.xz/1910675 | 34 | vokal | BPE [126, 119, 491] | klavye | MORPH [233953] |
| tr-wikipedia-000.conllu.xz/1910675 | 41 | klavye | MORPH [233953] | kayıt | MORPH [17432] |
| tr-wikipedia-000.conllu.xz/2006931 | 89 | kapsülü | BPE [504, 123, 424, 265] | glomerulusa | BPE [111, 116, 119, 1015, 125, 356, 305] |
| tr-wikipedia-000.conllu.xz/2006931 | 128 | damar | MORPH [161285] | glomeruldan | BPE [111, 116, 119, 1015, 658, 326] |
| tr-wikipedia-000.conllu.xz/2006931 | 173 | damar | MORPH [161285] | glomerulus | BPE [111, 116, 119, 1015, 125, 356, 123] |
| tr-wikipedia-000.conllu.xz/2544872 | 38 | boyunca | MORPH [102624] | buzula | MORPH [111717, 223480] |
| tr-wikipedia-000.conllu.xz/2607463 | 146 | sanayi | MORPH [48730] | elektrik | MORPH [210032] |
| tr-wikipedia-000.conllu.xz/2607463 | 176 | madeni | MORPH [26918, 224055] | trona | BPE [817, 851] |
| tr-wikipedia-000.conllu.xz/2675416 | 14 | profesör | MORPH [44965] | hayata | MORPH [221700, 223480] |
| tr-wikipedia-000.conllu.xz/3241947 | 131 | vergi | MORPH [68313] | yükümlüye | MORPH [72520, 223656, 223488] |
| tr-wikipedia-000.conllu.xz/3492816 | 22 | biçimde | MORPH [87516, 223500] | içe | MORPH [9069, 223482] |
| tr-wikipedia-003.conllu.xz/3382986 | 21 | Kumaratunga | BPE [83, 336, 343, 124, 291, 1152] | göreve | MORPH [218385, 223482] |

İki komşunun da BPE kaldığı örnek “kapsülü,glomerulusa”. “Vokal,klavye” ve “klavye,kayıt” satırları aynı “klavye”yi içerir. 42 komşuluk 41 tekil sözcük konumuna karşılık geliyor.

### 41 tekil konumun ID karşılaştırması

| Sözcük | P243 | P244 | P251 | P244 ve P251 |
|---|---|---|---|---|
| ÜRETİM | BPE [768, 90, 77, 92, 2036] | MORPH [67036] | MORPH [67036] | aynı |
| TÜKETİM | BPE [92, 768, 83, 77, 92, 2036] | BPE [92, 768, 83, 77, 92, 2036] | BPE [92, 768, 83, 77, 92, 2036] | aynı |
| askerlerim | BPE [559, 1349, 297, 296] | BPE [559, 1349, 297, 296] | BPE [559, 1349, 297, 296] | aynı |
| Ben | BPE [465] | MORPH [77576] | MORPH [77576] | aynı |
| içinde | BPE [718] | MORPH [9069, 224055, 223512] | MORPH [9069, 224055, 223512] | aynı |
| Ve | BPE [94, 109] | MORPH [68051] | MORPH [68051] | aynı |
| yanlıştır | BPE [1649, 400] | MORPH [69879, 222943, 223729] | MORPH [69879, 222943, 223729] | aynı |
| çarpıktır | BPE [1252, 120, 368, 400] | BPE [1252, 120, 368, 400] | BPE [1252, 120, 368, 400] | aynı |
| dozmayı | BPE [108, 846, 979] | BPE [108, 846, 979] | BPE [108, 846, 979] | aynı |
| diskolara | BPE [283, 123, 611, 586] | MORPH [188797, 222970, 223480] | MORPH [188797, 222970, 223480] | aynı |
| katılırsa | BPE [1739, 1082, 305] | MORPH [16949, 222990, 224236, 222913, 223729] | MORPH [16949, 222990, 224236, 222913, 223729] | aynı |
| maliyetin | BPE [278, 315, 561, 269] | MORPH [27722, 223534] | MORPH [27722, 223534] | aynı |
| Bürosu | BPE [74, 325, 119, 459] | MORPH [112730, 224069] | MORPH [112730, 224069] | aynı |
| Fang'a | BPE [78, 268, 111, 870] | MORPH [131389, 47, 223480] | MORPH [131389, 47, 223480] | aynı |
| toprak | BPE [674, 766] | MORPH [64085] | MORPH [64085] | aynı |
| kaya | BPE [288, 282] | MORPH [17243] | MORPH [17243] | aynı |
| gitar | BPE [340, 499] | MORPH [217806] | MORPH [217806] | aynı |
| geri | BPE [1466] | MORPH [217302] | MORPH [217299] | farklı |
| vokal | BPE [126, 119, 491] | BPE [126, 119, 491] | BPE [126, 119, 491] | aynı |
| klavye | BPE [115, 284, 126, 314] | MORPH [233953] | MORPH [233953] | aynı |
| kayıt | BPE [1856, 124] | MORPH [17432] | MORPH [17432] | aynı |
| kapsülü | BPE [504, 123, 424, 265] | BPE [504, 123, 424, 265] | BPE [504, 123, 424, 265] | aynı |
| glomerulusa | BPE [111, 116, 119, 1015, 125, 356, 305] | BPE [111, 116, 119, 1015, 125, 356, 305] | BPE [111, 116, 119, 1015, 125, 356, 305] | aynı |
| damar | BPE [1433, 266] | MORPH [161285] | MORPH [161285] | aynı |
| glomeruldan | BPE [111, 116, 119, 1015, 658, 326] | BPE [111, 116, 119, 1015, 658, 326] | BPE [111, 116, 119, 1015, 658, 326] | aynı |
| damar | BPE [1433, 266] | MORPH [161285] | MORPH [161285] | aynı |
| glomerulus | BPE [111, 116, 119, 1015, 125, 356, 123] | BPE [111, 116, 119, 1015, 125, 356, 123] | BPE [111, 116, 119, 1015, 125, 356, 123] | aynı |
| boyunca | BPE [2311] | MORPH [102624] | MORPH [102624] | aynı |
| buzula | BPE [1449, 125, 284] | MORPH [111717, 223480] | MORPH [111717, 223480] | aynı |
| sanayi | BPE [387, 380, 113] | MORPH [48730] | MORPH [48730] | aynı |
| elektrik | BPE [1954, 371] | MORPH [210032] | MORPH [210032] | aynı |
| madeni | BPE [278, 320, 113] | MORPH [26918, 224055] | MORPH [26918, 224055] | aynı |
| trona | BPE [817, 851] | BPE [817, 851] | BPE [817, 851] | aynı |
| profesör | BPE [779, 874, 404, 497] | MORPH [44965] | MORPH [44965] | aynı |
| hayata | BPE [1865, 311] | MORPH [221700, 223480] | MORPH [221700, 223480] | aynı |
| vergi | BPE [1653] | MORPH [68313] | MORPH [68313] | aynı |
| yükümlüye | BPE [474, 433, 560, 314] | MORPH [72520, 223656, 223488] | MORPH [72520, 223656, 223488] | aynı |
| biçimde | BPE [1950, 271] | MORPH [87516, 223500] | MORPH [87516, 223500] | aynı |
| içe | BPE [335, 109] | MORPH [9069, 223482] | MORPH [9069, 223482] | aynı |
| Kumaratunga | BPE [83, 336, 343, 124, 291, 1152] | BPE [83, 336, 343, 124, 291, 1152] | BPE [83, 336, 343, 124, 291, 1152] | aynı |
| göreve | BPE [741, 321] | MORPH [218385, 223482] | MORPH [218385, 223482] | aynı |

P244’te BPE kalan 11 konum için P251’deki gerekçeler aşağıda. P244’ün kaydetmediği komşu puanları P251’den geriye taşınmadı.

| Konum | Biçim | P244 odak puanı | P251 önerisi | P251 nedeni |
|---|---|---|---|---|
| ins_875@7 | TÜKETİM | 0,848777 | tüketim/NOUN | P21_LOW_PATH_CONFIDENCE |
| ess_1103@31 | askerlerim | — | asker/NOUN + NUMBER_PL + POSS_1_SING | P21_LOW_PATH_CONFIDENCE |
| ess_856@107 | çarpıktır | 0,817596 | çarpık/ADJ + COP_GENERAL + AGR_3_SING | P21_LOW_PATH_CONFIDENCE |
| bio_5@26 | dozmayı | — | — | NO_SUPPORTED_PATH |
| tr-wikipedia-000.conllu.xz/1910675@29 | vokal | — | vokal/NOUN | P21_LOW_PATH_CONFIDENCE |
| tr-wikipedia-000.conllu.xz/2006931@82 | kapsülü | — | kapsül/NOUN + POSS_3_SING | P21_LOW_PATH_CONFIDENCE |
| tr-wikipedia-000.conllu.xz/2006931@90 | glomerulusa | — | — | NO_SUPPORTED_PATH |
| tr-wikipedia-000.conllu.xz/2006931@129 | glomeruldan | — | — | NO_SUPPORTED_PATH |
| tr-wikipedia-000.conllu.xz/2006931@174 | glomerulus | — | — | NO_SUPPORTED_PATH |
| tr-wikipedia-000.conllu.xz/2607463@177 | trona | — | — | NO_SUPPORTED_PATH |
| tr-wikipedia-003.conllu.xz/3382986@10 | Kumaratunga | — | — | NO_SUPPORTED_PATH |

## D64 · Beş ek kabul ve 18 komşu

[İnceleme](SONUC.md) · 23 konum

**Kabul edilen yolların hangileri kaynakla uyuşuyor?**

23 yoldan 11’inde tam kaynak uyumu, dokuzunda bağlam desteği var. “Bürosu” ve “yükümlüye” için kaynak yolu donmuş adaylar arasında yok. “Geri” için sıfat ve zarf adayları birlikte var.

İki “damar” farklı konumlar. “Geri” için otomatik kaynakta virgül köke karışmış. Sıfat yorumu bağımsız insan doğrulaması almış bir etiket değil.

Kökü, başlangıç türünü, türetimi ve son eki ayrı karşılaştır. A1’de olmayan bir kaynak yolunu A3 hatası sayma.

| Biçim ve başlangıç | P244 tam yolu | İnceleme | Gerekçe |
|---|---|---|---|
| ÜRETİM @0 | üretim/NOUN | Kaynakla tam uyum | Başlıkta tüketim ile sıralanan yalın isim. |
| içinde @23 | iç/NOUN + POSS_3_SING + CASE_LOC | Kaynakla tam uyum | Meyhaneler içinde öbeğinde iç/NOUN, 3. tekil iyelik ve bulunma kaynakla örtüşüyor. |
| Ve @30 | ve/CONJ | Bağlam desteği | Söz başındaki ve iki ifadeyi bağlıyor. P244 yalın ve/CONJ kaydını verdi. BOUN SCONJ ve mark kullanıyor. P244'ün genel bağlaç etiketi alt türü ayırmıyor. |
| yanlıştır @97 | yanlış/ADJ + COP_GENERAL + AGR_3_SING | Bağlam desteği | Bakışı yanlıştır, çarpıktır dizisinde nitelik bildiren yüklem okuması, yanlış/ADJ + COP_GENERAL + AGR_3_SING yolunu destekliyor. Kaynak yanlış/NOUN etiketi veriyor ve -tır ek fiilini bu tokenın özelliklerinde göstermiyor. |
| katılırsa @150 | kat/VERB + VOICE_PASS + TAM_AOR + COP_COND + AGR_3_SING | Bağlam desteği | Harcamalar hesaba katılırsa, yani hesaba alınırsa. kat-ıl-ır-sa edilgen, geniş zaman, koşul ve 3. tekil okumayı destekliyor. BOUN katılır ve sa diye iki bileşen vermiş, katılır için Part etiketi var, Voice=Pass bilgisi yok. |
| maliyetin @160 | maliyet/NOUN + CASE_GEN | Bağlam desteği | Maliyetin 2 milyon sterlini bulduğu öbeğinde maliyet + CASE_GEN var. BOUN genitifi işaretliyor. Hem sözcüğü hem lemmayı baştaki virgülle kaydetmiş. |
| Bürosu @51 | büro/NOUN + POSS_3_SING | Kaynak yolu A1’de yok | Şanghay Tekstil Bürosu kurum adında kaynak büro/PROPN + 3. tekil iyelik istiyor. P244 büro/NOUN + 3. tekil iyelik yayımlıyor. İyelik doğru. Kurum adı içindeki başın türü bu referansa uymuyor. Donmuş A1'in tek yolu NOUN. |
| toprak @177 | toprak/NOUN | Kaynakla tam uyum | Toprak, kaya ve yeraltı sularının sıralamasındaki yalın toprak/NOUN. |
| kaya @184 | kaya/NOUN | Bağlam desteği | Toprak, kaya ve yeraltı sularının sıralamasında yalın kayaç adı. Kaynaktaki ka + Dat çözümü bağlama uymuyor. |
| gitar @18 | gitar/NOUN | Kaynakla tam uyum | Bas gitar öbeğinin yalın isim başı. |
| geri @24 | geri/ADV | Tür seçimi açık | Geri vokal içinde vokal ismini niteleyen kullanım ADJ okumayı destekliyor. P244 geri/ADV yayımlamış, geri/ADJ de adaylar arasında. Kaynak virgülü sözcüğe ve ger köküne katıp iyelik vermiş. Güvenilir alt tür doğrulaması olmadığı için olası A3 tür hatası. |
| klavye @35 | klavye/NOUN | Bağlam desteği | Çalgı ve görev listesinde yalın klavye adı. Kaynak lemma ve yüzeyi klavye verdiği halde Dat işaretliyor. Buradaki yönelme biçimi klavyeye olurdu. |
| kayıt @42 | kayıt/NOUN | Kaynakla tam uyum | Kayıt asitanı yazımındaki tamlamanın ilk öğesi yalın kayıt/NOUN. |
| damar @123 | damar/NOUN | Bağlam desteği | Afferent damar ve efferent damar iki ayrı konumda anatomik isim. Otomatik kaynak ikisinde de dam/VERB + geniş zaman veriyor. |
| damar @168 | damar/NOUN | Bağlam desteği | Afferent damar ve efferent damar iki ayrı konumda anatomik isim. Otomatik kaynak ikisinde de dam/VERB + geniş zaman veriyor. |
| boyunca @31 | boyunca/ADP | Kaynakla tam uyum | Her iki yamacı boyunca öbeğinde ek almayan boyunca/ADP. |
| sanayi @140 | sanayi/NOUN | Bağlam desteği | Sanayi kollarının sıralandığı cümlede yalın sanayi kökü doğal. Otomatik kaynak sanay kökü ve 3. tekil iyelik veriyor. |
| elektrik @147 | elektrik/NOUN | Kaynakla tam uyum | Elektrik üretimi tamlamasının birinci öğesi yalın isim. |
| madeni @170 | maden/NOUN + POSS_3_SING | Kaynakla tam uyum | Kömür madeni tamlamasının başında maden/NOUN + 3. tekil iyelik. |
| profesör @6 | profesör/NOUN | Kaynakla tam uyum | Yaşlı profesör öbeğinde yalın cins isim. |
| vergi @126 | vergi/NOUN | Kaynakla tam uyum | Tarh edilen vergi öbeğinde yalın isim. |
| yükümlüye @132 | yüküm/NOUN + WITH + ZERO_NOUN + CASE_DAT | Kaynak yolu A1’de yok | Verginin tebliğ edildiği kişi yükümlü. Kaynak yükümlü/NOUN + CASE_DAT istiyor. Donmuş A1'de sadece yüküm + WITH → ADJ + ZERO_NOUN → NOUN + CASE_DAT var. Yönelme doğru, sözlüksel kök ve tam yol kaynaktan farklı. Türetim Türkçede mümkün. |
| biçimde @15 | biçim/NOUN + CASE_LOC | Kaynakla tam uyum | Oval biçimde öbeğinde biçim/NOUN + bulunma eki. |

İnceleme, altı doğrulanmış sağ hedef ve “göreve” dışında kalan 23 yeni kabulü kapsar. P244’ün “gelir” değişimi iki morfolojik yol arasında olduğu için bu gruba katılmadı.

## D65 · Kumaratunga,göreve gelir gelmez

[İnceleme](SONUC.md) · 4 konum

**Virgülün yanında olmayan “gelir” neden değişti?**

P243’te “göreve” BPE kaldı. P244’te görev/NOUN + CASE_DAT yoluyla kabul edildi. Sağda “gelmez” de kabul edildiğinden önceki yönelme kuralı “gelir”i fiile taşıdı.

“Gelir”in kendi sınırı iki aşamada da açıktı. P251 dört yerel sözcüğün ID’lerini koruduğu hâlde bütün cümlenin dizisi farklı.

İlk geçişte komşulara verilen izinleri ve son yayımlanan yolu birlikte izle. “Gelir” P288’deki D58 ve D59 ile aynı adres.

> Chandrika Kumaratunga,göreve gelir gelmez annesi Sirimavo Bandaranaike'yi başbakanlığa atadı.

| Sözcük | P243 | P244 | P251 | P244 ve P251 |
|---|---|---|---|---|
| Kumaratunga | BPE [83, 336, 343, 124, 291, 1152] | BPE [83, 336, 343, 124, 291, 1152] | BPE [83, 336, 343, 124, 291, 1152] | aynı |
| göreve | BPE [741, 321] | MORPH [218385, 223482] | MORPH [218385, 223482] | aynı |
| gelir | MORPH [216933] | MORPH [216957, 224237, 223729] | MORPH [216957, 224237, 223729] | aynı |
| gelmez | MORPH [216957, 223891, 224271, 223729] | MORPH [216957, 223891, 224271, 223729] | MORPH [216957, 223891, 224271, 223729] | aynı |

“Göreve” için P244 A2 puanı 0,990386. “Gelir” için 0,990459. Sağ fiil “gelmez” için 0,991152. “Kumaratunga” BPE kaldı. P251’de komşu sözcüklerin dördü de P244 ile aynı ID dizisini verdi. Önceki kayıtlar [İnceleme](SONUC.md) ve [İnceleme](SONUC.md) kartlarında.

## D66 · gitar,geri vokal,klavye,kayıt

[İnceleme](SONUC.md) · 5 konum

**“Klavye” için tek boşluk neden yetmedi?**

Sol virgülden sonraki boşluk “klavye,kayıt” grubunu ayırmadı. P244 her iki virgülü de sınır sayınca klavye/NOUN [233953] yayımlandı.

P251’de “klavye” aynı. Bu dizide “geri” ADV [217302] yolundan ADJ [217299] yoluna geçti. P251 burada virgül ve P246 vokal kurallarını birlikte kaydetti.

Sıralamada ortadaki sözcüğün iki sınırını da kontrol et. Hedefin korunması cümlenin tamamının değişmediğini göstermez.

> Alp Ersönmez-(bas gitar,geri vokal,klavye,kayıt asitanı)

| Sözcük | P243 | P244 | P251 | P244 ve P251 |
|---|---|---|---|---|
| gitar | BPE [340, 499] | MORPH [217806] | MORPH [217806] | aynı |
| geri | BPE [1466] | MORPH [217302] | MORPH [217299] | farklı |
| vokal | BPE [126, 119, 491] | BPE [126, 119, 491] | BPE [126, 119, 491] | aynı |
| klavye | BPE [115, 284, 126, 314] | MORPH [233953] | MORPH [233953] | aynı |
| kayıt | BPE [1856, 124] | MORPH [17432] | MORPH [17432] | aynı |

P244’te “geri” için ADV ve ADJ adayları vardı. P251, P246 vokal kuralını da uygulayarak ADJ yolunu yayımladı. P251’de “vokal” için seçilen NOUN yolu düşük puanla reddedildi. Kaynağın “,geri” biçimini ve “,ger” kökünü vermesi tür seçiminin otomatik etiketle doğrulanmasını engelliyor.

## D67 · Hedef ve cümlenin tamamı

[İnceleme](SONUC.md) · 17 konum

**Odak aynı kalırken cümlenin geri kalanı değişti mi?**

16 odağın tümünde A3 yolu, rota ve ID dizisi P250 ve P251’de korundu. P244 ile tüm cümle eşleşmesi P250’de 15, P251’de dört.

Bu kart 16 odak ile tek yerel fark olan “geri”yi gösterir. 11 cümlede tüm yerel çıkışlar eşleşiyor, cümle dizisi farklı. Farkın hangi uzak sözcükte olduğu bu kayıtlardan kesinleşmiyor.

Önceki kararla uyumu ve dilbilimsel doğruluğu ayrı değerlendir. Virgüle yakın ve uzak değişimleri ayrı say.

| Odak | Virgüle bitişik tekil sözcük | P243 → P244 değişimi | P250 cümle | P251 cümle | P251 yerel fark |
|---|---|---|---|---|---|
| TÜKETİM | 2 | 1 | aynı | aynı | yok |
| Ben | 2 | 1 | aynı | farklı | yok |
| Ve | 2 | 2 | aynı | farklı | yok |
| çarpıktır | 2 | 1 | aynı | aynı | yok |
| diskolara | 2 | 1 | aynı | aynı | yok |
| maliyetin | 2 | 2 | aynı | farklı | yok |
| Fang'a | 2 | 2 | aynı | farklı | yok |
| kaya | 2 | 2 | aynı | farklı | yok |
| klavye | 5 | 4 | farklı | farklı | geri |
| glomerulusa | 6 | 2 | aynı | farklı | yok |
| buzula | 2 | 2 | aynı | farklı | yok |
| trona | 4 | 3 | aynı | farklı | yok |
| hayata | 2 | 2 | aynı | farklı | yok |
| yükümlüye | 2 | 2 | aynı | farklı | yok |
| içe | 2 | 2 | aynı | aynı | yok |
| gelir | 2 | 2 | aynı | farklı | yok |

“Yerel” sütunu P244 ile P251’in 41 bitişik sözcüğünü ve “gelir gelmez” çiftini karşılaştırıyor. P250 için panel odağının çıktısı ve tüm cümle eşleşmesi kayıtlı. P250’ye diğer sözcükler için ayrı fark atamadık.

## D68 · Panel dışındaki beş metin

[İnceleme](SONUC.md) · 10 konum

**Aynı yönlendirme başka hangi kayıtlarda görünüyor?**

P251’de dört ek “gitar,geri” biçimi ve bir “Fukuyama,ürünlerin” örneği var. İki “geri” zarf, ikisi sıfat olarak yayımlandı.

DEV kaynağında “Fukuyama,ürünlerin” tek sözcük olarak kayıtlı. Sağ tarafın kabulünü bütün kaynak sözcüğü için başarı saymadık. Bu beş metin P244 paneline eklenmedi.

Sınır kararı ile “geri vokal” kuralını ayrı izle. Arşivde mevcut D08 adresleri korundu.

| Bağlam | Sözcük | P185 çıkışı | P251 seçimi | P251 çıkışı | Kural |
|---|---|---|---|---|---|
|  bilimci Francis Fukuyama,ürünlerin i | Fukuyama | BPE [78, 125, 428, 282, 278] | fukuyama/PROPN | BPE [78, 125, 428, 282, 278] | P244_comma |
| Francis Fukuyama,ürünlerin imajının ül | ürünlerin | BPE [2029, 544] | ürün/NOUN + NUMBER_PL + CASE_GEN | MORPH [67107, 222967, 223534] | P244_comma |
| Munky" Shaffer – Gitar,geri vokal( | Gitar | BPE [79, 113, 499] | gitar/NOUN | MORPH [217804] | P244_comma |
|  Shaffer – Gitar,geri vokal(1993– | geri | BPE [1466] | geri/ADV | MORPH [217302] | P244_comma |
| ie Young – ritim gitar,geri vokal  | gitar | BPE [340, 499] | gitar/NOUN | MORPH [217806] | P244_comma |
| ng – ritim gitar,geri vokal (1988 | geri | BPE [1466] | geri/ADV | MORPH [217302] | P244_comma |
| ave Linsk – lead gitar,geri vokall | gitar | BPE [340, 499] | gitar/NOUN | MORPH [217806] | P244_comma |
| nsk – lead gitar,geri vokaller (1 | geri | BPE [1466] | geri/ADJ | MORPH [217299] | P244_comma, P246_vocal |
| " Tailer – ritim gitar,geri vokall | gitar | BPE [340, 499] | gitar/NOUN | MORPH [217806] | P244_comma |
| er – ritim gitar,geri vokaller (2 | geri | BPE [1466] | geri/ADJ | MORPH [217299] | P244_comma, P246_vocal |

Tek kaynak konumu 3.99.43/10 içinde P185 “ürünlerin” için BPE [2029, 544] verdi. P250’nin P249 kolu ve P251 aynı biçimde ürün/NOUN + NUMBER_PL + CASE_GEN yolunu yayımladı. “Fukuyama” BPE, virgül [52] kaldı. Bu bir kısmi kabul.

## D69 · Yazılış, kök ve tam yol

[İnceleme](SONUC.md) · 15 konum

**Tabloda görülmeyen yazılışlar için hazır yol var mıydı?**

Kaynakla doğrulanan altı konumdan “diskolara”, “buzula” ve “Fang'a” için P21 tam yol sıklık tablosunda yazılış kaydı yok. İlk ikisinin kökü ve türü başka yollarda kayıtlı. fang/PROPN için tablo sayımı sıfır.

Üç yol da P243’te zaten önerilmişti. Tabloda görünmemek, sözlükte veya tüm eğitim kaynaklarında görünmemek anlamına gelmiyor.

Ön sözlük çalışmalarında tam yazılışı, büyük küçük harf farkını, kök ve tür ikilisini, ek dizisini ve yayımlanan çıktıyı ayrı ölç.

| Biçim | Öneri | Birebir yazılış | Harf büyüklüğü birleştirilmiş | Kök ve tür | Tam yol | P244 |
|---|---|---|---|---|---|---|
| TÜKETİM | tüketim/NOUN | 0 | 3 | 19 | 3 | BPE |
| Ben | ben/PRON | 244 | 494 | 1487 | 494 | MORPH |
| Ve | ve/CONJ | 91 | 5670 | 5670 | 5670 | MORPH |
| çarpıktır | çarpık/ADJ + COP_GENERAL + AGR_3_SING | 0 | 0 | 9 | 0 | BPE |
| diskolara | disko/NOUN + NUMBER_PL + CASE_DAT | 0 | 0 | 2 | 0 | MORPH |
| maliyetin | maliyet/NOUN + CASE_GEN | 2 | 2 | 30 | 2 | MORPH |
| Fang'a | fang/PROPN + CASE_DAT | 0 | 0 | 0 | 0 | MORPH |
| kaya | kaya/NOUN | 10 | 13 | 20 | 13 | MORPH |
| klavye | klavye/NOUN | 10 | 14 | 24 | 14 | MORPH |
| glomerulusa | — | 0 | 0 | — | — | BPE |
| buzula | buzul/NOUN + CASE_DAT | 0 | 0 | 5 | 0 | MORPH |
| trona | — | 0 | 0 | — | — | BPE |
| hayata | hayat/NOUN + CASE_DAT | 25 | 29 | 272 | 29 | MORPH |
| yükümlüye | yüküm/NOUN + WITH + ZERO_NOUN + CASE_DAT | 0 | 0 | 5 | 0 | MORPH |
| içe | iç/NOUN + CASE_DAT | 10 | 10 | 676 | 10 | MORPH |

Sayılar P21 tam yol sıklık tablosundaki geçişlerdir. Kök ve tür sütunu, önerilen kökle aynı başlangıç türündeki tüm yolları toplar. Tam yol sütunu aynı kanonik anahtarı sayar. Öneri bulunmadığında bu iki sütun boş bırakıldı. Harf büyüklüğünü birleştirirken Türkçe I ve İ eşlemesi kullanıldı. Kesme işareti veya ekler kaldırılmadı.

“Diskolara” için disko kökünün yalın ve yönelme örneği var. “Buzula” için buzul kökünün yalın ve ekli başka yolları var. “Fang'a” için fang/PROPN sayımı sıfır olsa da fiziksel aday P243’te hazırdı. Bu gözlemlerden yeni kök keşfi sonucu çıkarılamaz.
