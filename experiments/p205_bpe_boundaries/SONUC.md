# P205 · BPE retlerinde kök sınırı ve token maliyeti

P185’in 23478 DEV sözcüğü içinde BPE’ye dönen 3688 kaynak konumu ölçüldü. Ana karşılaştırma P185’in gerçekten kodladığı yalın yüzeyi kullanır.

**P185 BPE** ortak iç sınırı 700/969 konumda koruyarak ilk sırayı aldı. Aynı 969 konumda en düşük token toplamına Gemma + NC ulaştı (2663 token).

## P185’in özgün BPE girdisi

| Grup | Tokenizer | Konum | Korunan sınır | Kökü bütün koruyan | Toplam token | Token/konum | Geri çözüm hatası | Hizalama hatası* |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Bütün BPE dönüşleri | P185 BPE | 3688 | 700/969 (%72.2) | 224/969 | 11845 | 3.212 | 0 | 0 |
| Bütün BPE dönüşleri | NC-32k | 3688 | 682/969 (%70.4) | 245/969 | 8795 | 2.385 | 0 | 0 |
| Bütün BPE dönüşleri | Gemma + NC | 3688 | 668/969 (%68.9) | 261/969 | 8320 | 2.256 | 0 | 0 |
| Morfolojik birimdeki retler | P185 BPE | 3238 | 700/969 (%72.2) | 224/969 | 10687 | 3.300 | 0 | 0 |
| Morfolojik birimdeki retler | NC-32k | 3238 | 682/969 (%70.4) | 245/969 | 8076 | 2.494 | 0 | 0 |
| Morfolojik birimdeki retler | Gemma + NC | 3238 | 668/969 (%68.9) | 261/969 | 7607 | 2.349 | 0 | 0 |
| İç kök sınırı belirli | P185 BPE | 969 | 700/969 (%72.2) | 224/969 | 3452 | 3.562 | 0 | 0 |
| İç kök sınırı belirli | NC-32k | 969 | 682/969 (%70.4) | 245/969 | 2741 | 2.829 | 0 | 0 |
| İç kök sınırı belirli | Gemma + NC | 969 | 668/969 (%68.9) | 261/969 | 2663 | 2.748 | 0 | 0 |
| Birden çok aday sınırda uzlaşıyor | P185 BPE | 855 | 611/855 (%71.5) | 201/855 | 3041 | 3.557 | 0 | 0 |
| Birden çok aday sınırda uzlaşıyor | NC-32k | 855 | 599/855 (%70.1) | 217/855 | 2415 | 2.825 | 0 | 0 |
| Birden çok aday sınırda uzlaşıyor | Gemma + NC | 855 | 588/855 (%68.8) | 232/855 | 2349 | 2.747 | 0 | 0 |
| Tek aday iç sınır veriyor | P185 BPE | 114 | 89/114 (%78.1) | 23/114 | 411 | 3.605 | 0 | 0 |
| Tek aday iç sınır veriyor | NC-32k | 114 | 83/114 (%72.8) | 28/114 | 326 | 2.860 | 0 | 0 |
| Tek aday iç sınır veriyor | Gemma + NC | 114 | 80/114 (%70.2) | 29/114 | 314 | 2.754 | 0 | 0 |
| İç sınırı belirli kesmeli yazımlar | P185 BPE | 16 | 14/16 (%87.5) | 2/16 | 84 | 5.250 | 0 | 0 |
| İç sınırı belirli kesmeli yazımlar | NC-32k | 16 | 14/16 (%87.5) | 5/16 | 53 | 3.312 | 0 | 0 |
| İç sınırı belirli kesmeli yazımlar | Gemma + NC | 16 | 14/16 (%87.5) | 5/16 | 50 | 3.125 | 0 | 0 |

## Aynı sözcüklere bir ASCII boşluk eklenince

| Grup | Tokenizer | Konum | Korunan sınır | Kökü bütün koruyan | Toplam token | Token/konum | Geri çözüm hatası | Hizalama hatası* |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Bütün BPE dönüşleri | P185 BPE | 3688 | 700/969 (%72.2) | 224/969 | 15533 | 4.212 | 0 | 0 |
| Bütün BPE dönüşleri | NC-32k | 3688 | 558/969 (%57.6) | 457/969 | 7128 | 1.933 | 0 | 0 |
| Bütün BPE dönüşleri | Gemma + NC | 3688 | 555/969 (%57.3) | 458/969 | 6740 | 1.828 | 0 | 0 |
| Morfolojik birimdeki retler | P185 BPE | 3238 | 700/969 (%72.2) | 224/969 | 13925 | 4.300 | 0 | 0 |
| Morfolojik birimdeki retler | NC-32k | 3238 | 558/969 (%57.6) | 457/969 | 6410 | 1.980 | 0 | 0 |
| Morfolojik birimdeki retler | Gemma + NC | 3238 | 555/969 (%57.3) | 458/969 | 6028 | 1.862 | 0 | 0 |
| İç kök sınırı belirli | P185 BPE | 969 | 700/969 (%72.2) | 224/969 | 4421 | 4.562 | 0 | 0 |
| İç kök sınırı belirli | NC-32k | 969 | 558/969 (%57.6) | 457/969 | 2080 | 2.147 | 0 | 0 |
| İç kök sınırı belirli | Gemma + NC | 969 | 555/969 (%57.3) | 458/969 | 2044 | 2.109 | 0 | 0 |
| Birden çok aday sınırda uzlaşıyor | P185 BPE | 855 | 611/855 (%71.5) | 201/855 | 3896 | 4.557 | 0 | 0 |
| Birden çok aday sınırda uzlaşıyor | NC-32k | 855 | 484/855 (%56.6) | 396/855 | 1827 | 2.137 | 0 | 0 |
| Birden çok aday sınırda uzlaşıyor | Gemma + NC | 855 | 482/855 (%56.4) | 397/855 | 1796 | 2.101 | 0 | 0 |
| Tek aday iç sınır veriyor | P185 BPE | 114 | 89/114 (%78.1) | 23/114 | 525 | 4.605 | 0 | 0 |
| Tek aday iç sınır veriyor | NC-32k | 114 | 74/114 (%64.9) | 61/114 | 253 | 2.219 | 0 | 0 |
| Tek aday iç sınır veriyor | Gemma + NC | 114 | 73/114 (%64.0) | 61/114 | 248 | 2.175 | 0 | 0 |
| İç sınırı belirli kesmeli yazımlar | P185 BPE | 16 | 14/16 (%87.5) | 2/16 | 100 | 6.250 | 0 | 0 |
| İç sınırı belirli kesmeli yazımlar | NC-32k | 16 | 13/16 (%81.2) | 6/16 | 46 | 2.875 | 0 | 0 |
| İç sınırı belirli kesmeli yazımlar | Gemma + NC | 16 | 13/16 (%81.2) | 6/16 | 46 | 2.875 | 0 | 0 |

\* Hizalama hatası geri çözüm hatalarını da kapsar. Ortak sınırı olan konumda hizalama başarısızsa o tokenizer için sınır korunmamış sayılır. Kökü bütün korumak, kök sonunda bir kesme olması ve kökün içinde başka kesme bulunmamasıdır. Alt gruplar iç içedir. Token sayısı her kaynak konumunun tekrarlarını içerir.

## Kök sınırı için payda

| Adayların durumu | Konum |
|---|---:|
| Morfoloji dışı | 450 |
| Adaylar farklı kök sonları veriyor | 829 |
| Sözcük içinde ortak sınır | 969 |
| Aday yok | 473 |
| Kök sözcüğün tamamı veya uç sınır | 966 |
| Korunan birim | 1 |

## Deniz, Kaya ve İlham

P191 TRAIN kayıtlarındaki kişi ve cins isim kullanımları aşağıdadır. P185 bu altı konumda morfolojik yol yayımladı. Bunlar ana ret sayımlarının dışında kalan yalın ad kontrolleridir.

| Yazım | Referans | Kaynak | P185’in yayımladığı ID | Cümle |
|---|---|---|---|---|
| Deniz | PROPN | 20710000_82 | [173286] | Düşen " Konya " uçağında kabin görevlisi olan Deniz Karasu'nun hostes ablası Gaye Karasu, kardeşinin öldüğüne inanamadı. |
| Deniz | NOUN | bio_619 | [173286] | Deniz kıyısı karanlık. Kalkıyoruz. |
| İlham | PROPN | news_1867 | [10043] | İlham Gencer ile bir ikili kurarak okul konserleri veriyorlar. |
| İlham | NOUN | news_606 | [10043] | İlham eksikliği yüzünden setten kaçan diğer sinemacılar gibi değil. |
| Kaya | PROPN | bio_186 | [17242] | Radyomda Ahmet Kaya, "Olmasaydı sonumuz böyle" diyor. |
| Kaya | NOUN | ins_1324 | [17242] | Kaya kırlangıçları, yardımlaşma ve dayanışmada çok ileri gitmişlerdir. |

| Yazım | Boşluk | P185 BPE | NC-32k | Gemma + NC |
|---|---|---|---|---|
| Deniz | yok | D · en · iz (3) | Deniz (1) | Deniz (1) |
| Deniz | bir | ␠ · D · en · iz (4) | ␠Deniz (1) | ␠Deniz (1) |
| Kaya | yok | Ka · ya (2) | K · aya (2) | K · aya (2) |
| Kaya | bir | ␠ · Ka · ya (3) | ␠Kaya (1) | ␠Kaya (1) |
| İlham | yok | İl · ha · m (3) | İl · ham (2) | İl · ham (2) |
| İlham | bir | ␠ · İl · ha · m (4) | ␠İl · ham (2) | ␠İl · ham (2) |

Ölçüm adayların yüzeyde anlaştığı kök sonunu sınar. Kök türü ve ek işlevi için bağlamsal doğruluk ölçümü ayrı bir görevdir. DEV daha önce geliştirmede kullanılmıştır. Konum, bayt sınırları, fiziksel ID’ler ve parçaların UTF-8 baytları `rejects.jsonl` içindedir.
