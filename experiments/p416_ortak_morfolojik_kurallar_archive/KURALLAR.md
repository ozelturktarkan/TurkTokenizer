# P416 · Ortak morfolojik kurallar

[İnceleme](SONUC.md) · [Sözleşme](SOZLESME.md) · Eşleme tablosu (yerel kayıt) · [Kontrol grupları](KONTROLLER.md)

Her kartın bir ana başlığı var. İlgili bağlantılar örtüşebilir. Sayılar kartların düzenini gösteriyor. Her örnek bir kuralı doğrulamayabilir. Karşı örnekler ve eski inceleme planları da izlenebilir.

| Başlık | Ana kart | İlgili kart | Kontrol dışı farklı adres |
|---|---:|---:|---:|
| [İnceleme](SONUC.md) | 14 | 34 | 6179 |
| [İnceleme](SONUC.md) | 21 | 27 | 7565 |
| [İnceleme](SONUC.md) | 84 | 225 | 12377 |
| [İnceleme](SONUC.md) | 98 | 366 | 17935 |
| [İnceleme](SONUC.md) | 51 | 75 | 4727 |
| [İnceleme](SONUC.md) | 85 | 93 | 5906 |
| [İnceleme](SONUC.md) | 98 | 102 | 4094 |
| [İnceleme](SONUC.md) | 39 | 76 | 6653 |
| [İnceleme](SONUC.md) | 42 | 67 | 11839 |
| [İnceleme](SONUC.md) | 13 | 56 | 6217 |
| [İnceleme](SONUC.md) | 5 | 4 | 134 |
| [İnceleme](SONUC.md) | 125 | 69 | 11948 |
| [İnceleme](SONUC.md) | 40 | 39 | 6409 |
| [İnceleme](SONUC.md) | 9 | 9 | 5194 |
| [İnceleme](SONUC.md) | 32 | 31 | 2617 |
| [İnceleme](SONUC.md) | 70 | 37 | 19546 |
| [İnceleme](SONUC.md) | 18 | 18 | 4370 |
| [İnceleme](SONUC.md) | 75 | 160 | 23018 |
| [İnceleme](SONUC.md) | 64 | 104 | 17222 |
| [İnceleme](SONUC.md) | 25 | 34 | 7485 |
| [İnceleme](SONUC.md) | 43 | 77 | 8712 |
| [İnceleme](SONUC.md) | 42 | 58 | 8861 |
| [İnceleme](SONUC.md) | 73 | 63 | 8632 |
| [İnceleme](SONUC.md) | 149 | 0 | 6670 |

## [İnceleme](SONUC.md)

**Niteleme hangi başa bağlanıyor?**

Önce nitelenen adı, özelliği veya eylemi bul. Çok sözü bir miktar, bir derece ya da karşılaştırmanın parçası olabilir.

“Çok taciz ediyorlar”da birleşik yüklemin derecesiyle “çekmekten çok” karşılaştırmasını ayır.

Araya giren öğeler başı belirsizleştiriyorsa sağ komşu tek başına yeterli olmayabilir. Adlaşmış sıfatları ayrıca incele.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K01.1 Adı niteleyen sıfat | `ad_basi_var` + `nitelik_ada_bagli` | `final=ADJ` |
| K01.2 Derece zarfı | `derecelenebilir_bas` + `derece_ozellik_veya_eylemde` | `final=ADV` |
| K01.3 Karşılaştırma bağı | `ayrilma_obegi` + `iki_alternatif_karsilasiyor` | Yalnız ilişki |

## [İnceleme](SONUC.md)

**Yazım bir adı mı, ortak adı mı gösteriyor?**

Kişi göndergesi, unvan, adın diğer parçaları ve aynı metindeki kullanımlar birlikte ad okumasını destekler.

“Olayı” bir araç adının içinde de cümle başında da bulunuyor. İkinci kullanım kişi adı kanıtı sağlamıyor.

Cümle başı, büyük harf, kesme veya sözlükte ad bulunması tek başına yetmez. Ad biçimini sessizce düzeltme.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K02.1 Özel ad | `belirli_gonderge` + `ad_veya_unvan_bagi` | `root=PROPN` |
| K02.2 Tür adı | `tur_gondergesi` + `ad_cekimi` | `root=NOUN` |

## [İnceleme](SONUC.md)

**Hangi ad veya fiilimsi ilgi bağı kuruyor?**

Açık tamlayanı iyelik taşıyan başla eşleştir. Belirtisiz tamlamada ilk adın yalın kalabileceğini ve iç içe başları koru. Dış hâl en son başa gelebilir.

“Gövdesinin alt bölümü”nde tamlayan gövdesinin. “Ekran Okuyucusu’nun kullandığı sesin …” dizisinde iki ayrı ilgi bağı var.

En yakın ilgi ekini otomatik bağlama. Ortak tamlayan, araya giren sıfat ve başka yan cümleyi denetle.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K03.1 İlgi ekli tamlayan | `tamlanan_bulundu` + `ilgi_bagi_hedeften_basliyor` | `has=CASE_GEN` |
| K03.2 İyelikli tamlanan | `tamlayan_cozuldu` + `hedef_tamlanan` | `any=POSS_1_SING,POSS_2_SING,POSS_3_SING,POSS_1_PLUR,POSS_2_PLUR,POSS_3_PLUR` |
| K03.3 Belirtisiz ad tamlaması | `tur_bildiren_yalin_ad` + `birlesik_adi_bitiren_bas` | `any=POSS_3_SING,POSS_3_PLUR` |

## [İnceleme](SONUC.md)

**Son ünlü kime ait olmayı mı, belirtili nesneyi mi gösteriyor?**

Yerel fiilin nesnesini ve adın tamlayanını ayrı bul. İyelik ve belirtme bir arada da bulunabilir. Dış hâli en son çöz.

“Evin o bölümü” iyelikli özne. “O bölümü veya sürücüyü” ortak nesne. “Tekel’in içki bölümünü” iyelikli nesne.

İşaret sözü, tek başına bir, yakın fiil veya A1 aday sırası karar verdirmez. Bağ belirsizse iki yolu sakla.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K04.1 Belirtili nesne | `yerel_gecisli_eylem` + `hedef_belirtili_nesne` | `has=CASE_ACC` |
| K04.2 Yalın iyelikli baş | `hedef_tamlanan` + `dis_hal_yok` | `any=POSS_3_SING,POSS_3_PLUR` · `none=CASE_ACC,CASE_DAT,CASE_LOC,CASE_ABL,CASE_GEN,CASE_INS` |
| K04.3 İyelikten sonra belirtme | `hedef_tamlanan` + `hedef_belirtili_nesne` | `any=POSS_1_SING,POSS_2_SING,POSS_3_SING,POSS_1_PLUR,POSS_2_PLUR,POSS_3_PLUR` · `has=CASE_ACC` |

## [İnceleme](SONUC.md)

**Çoğulluk nesnede mi, sahibinde mi?**

Adın sayısını sayma ve gönderge kanıtından, iyelik kişisini gerçek tamlayandan çıkar. -ları ve -ların için önce son hâli ayır.

“Hataları kadar” için tek tutum ve çoğul sahip P414’te düşük güvenli. “Tüm iletilerin olayları” için P350 çoğul ad ve P3sg yolunu korudu.

Çoğul özne tek başına nesnenin veya iyeliğin sayısını belirlemez. Bir grup tek kurum adıyla da anılabilir. Muhatap her zaman sahip değildir.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K05.1 Çoğul ad ve tekil iyelik | `ad_cogul_kanitli` + `sahip_ucuncu_tekil` | `seq=NUMBER_PL,POSS_3_SING` |
| K05.2 Çoğul ad ve çoğul iyelik | `ad_cogul_kanitli` + `sahip_ucuncu_cogul` | `seq=NUMBER_PL,POSS_3_PLUR` |
| K05.3 Tekil ad ve çoğul iyelik | `ad_tekil_kanitli` + `sahip_ucuncu_cogul` | `has=POSS_3_PLUR` · `none=NUMBER_PL` |
| K05.4 Çoğul ad ve ilgi | `ad_cogul_kanitli` + `ilgi_bagi_hedeften_basliyor` | `seq=NUMBER_PL,CASE_GEN` |
| K05.5 İkinci kişi iyeliği | `ikinci_tekil_sahip` + `hedef_tamlanan` | `has=POSS_2_SING` |

## [İnceleme](SONUC.md)

**Bir parçanın bütünü nerede kuruluyor?**

Bütünü açık tamlayanda, önceki cümlede veya başın yanında ara. Sonra parçanın yerel yüklemdeki rolünü sınayarak iyelik ile dış hâli ayır.

“Bankacıların bir bölümü” ile “bir kısmı ise” aynı bütüne dönebilir. “Bir bölümü” örneklerinin 10’u iyelikli baş, 6’sı belirtili nesne.

Parça anlamı tek başına iyelik kanıtı sağlamaz. Bir, bu ve o hem nesne hem iyelikli özneyle görülebilir.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K06.1 Bağlamdan tamamlanan iyelik | `butun_tekil_gondergeli` + `parca_butune_bagli` + `hedef_tamlanan` | `has=POSS_3_SING` |
| K06.2 Parçanın belirtme hâli | `parca_ayri_nesne` + `hedef_belirtili_nesne` | `has=CASE_ACC` |

## [İnceleme](SONUC.md)

**Eylem görünen sözcük etiket mi, yüklem mi?**

Çok sözcüklü adın bitişini, iç iyeliği ve dış hâli ayır. Düğmenin kendi adıyla kullanıcının yapacağı işi farklı başlara bağla.

“Aç’ı tıklatın”da Aç düğme adı. “Açın” doğrudan yönerge. “Yöneticisi’nde” bir işlem ortamı.

Kesme ve büyük harf tek başına görev belirlemez. Kesmeli yolda aday yoksa çözümleyici için eksiklik kaydet.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K07.1 Seçilen etiket | `etiket_ad_siniri` + `hedef_belirtili_nesne` | `has=CASE_ACC` |
| K07.2 İşlem ortamı | `arac_adi_sonu` + `ortam_bildiriyor` | `has=CASE_LOC` |
| K07.3 Araca bağlı tamlayan | `arac_adi_sonu` + `ilgi_bagi_hedeften_basliyor` | `has=CASE_GEN` |
| K07.4 Doğrudan yönerge | `muhataba_yonelik_is` + `hedef_komut_yuklemi` | `has=TAM_IMP` |

## [İnceleme](SONUC.md)

**-ma / -me hangi eyleme ait?**

Nesnenin sınırını, yan cümledeki olumsuzluğu, anlatılan işlemi ve muhatabı ayrı bul. Belgenin hitap biçimi ile komşu görev adları birlikte destek sağlayabilir.

“Alay etme” bir yasak olabilir. “Sohbet etme yeteneği” ve iki “tanımlama” örneği bir işi adlandırıyor.

Nokta, nesne hâli veya -ma sonu tek başına yetmez. Adlaşmış olumsuz eylem de mümkündür. Başlık düzeni eksikse güveni düşür.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K08.1 Eylem adı | `islem_adi_bagi` + `paralel_gorev_veya_aciklama` | `has=VN_MA` · `none=TAM_IMP` |
| K08.2 Ad tamlamasında fiilimsi | `ad_basi_var` + `eylem_adi_belirten` | `has=VN_MA` · `none=TAM_IMP` |
| K08.3 Olumsuz emir | `hedef_komut_yuklemi` + `yasak_hedef_eylemde` | `seq=POLARITY_NEG,TAM_IMP` |
| K08.4 Olumsuz eylem adı | `islem_adi_bagi` + `olumsuzluk_hedef_fiilde` | `seq=POLARITY_NEG,VN_MA` |

## [İnceleme](SONUC.md)

**Sondaki kişi biçimi fiil çekimi mi, bildirme mi, iyelik mi?**

Kimin konuştuğunu, yüklemin tabanını, nesneyi ve kip bağını birlikte denetle. İstek, koşul ve bildirmeyi ayrı tut.

“Kalayım” birinci tekil istek. “Ben … bir bayanım”da yüklem ad. “Benim” sözüyle kurulan iyelikte başka ilişki var.

-ayım, -im veya -sa görünümü ve kişi uyumu tek başına fiil kökü seçtirmez.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K09.1 Birinci tekil istek | `konusan_eyleyici` + `istek_kipi_bagi` | `seq=TAM_OPT,AGR_1_SING` |
| K09.2 Ad yüklemi | `ad_yuklemi` + `ozne_birinci_tekil` | `root=NOUN,ADJ,PROPN` · `has=AGR_1_SING` · `any=COP_PRESENT,COP_PAST,COP_EVID` |
| K09.3 Koşullu eylem | `eylem_yuklemi` + `kosul_bagi` | `has=TAM_COND` |
| K09.4 Geçmiş eylem | `eylem_yuklemi` + `gecmis_olay` | `has=TAM_PAST` |
| K09.5 Birinci tekil iyelik | `hedef_tamlanan` + `konusan_sahip` | `has=POSS_1_SING` |

## [İnceleme](SONUC.md)

**Birden çok sözcük birlikte tek yüklem mi kuruyor?**

Ad, mastar veya yönelme öbeğinin yardımcı fiille ilişkisini kur. Zorunluluk, amaç ve yer yönelmesini anlam ve nesne yapısıyla ayır.

“Yemek zorunda kalmak” ile “yalnız kalmak” aynı yapıyı kurmuyor. “Dikkate almak” ayrı iki sözcük.

Tek başına yardımcı fiil, komşu ad ya da yönelme kalıp kanıtı değildir. Sözcük sınırlarını koru.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K10.1 Zorunluluk ilişkisi | `mastar_oznesi_uyumlu` + `zorunluluk_yuklemi` | Yalnız ilişki |
| K10.2 Birleşik yüklemin fiili | `ad_ve_fiil_ortak_anlam` + `hedef_yardimci_fiil` | `root=VERB` |

## [İnceleme](SONUC.md)

**İkili yapı olayların sırasını mı bildiriyor?**

Aynı fiil tabanındaki olumlu ve olumsuz geniş zaman biçimleri ortak bir olay sınırı kuruyorsa birlikte değerlendir.

“Göreve gelir gelmez” zaman bağı kuruyor. “Hazineye gelir getirmek”te gelir ad.

Tek fiili, iki bağımsız yargıyı ve gerçek ad kullanımını dışarıda tut. Ortak kök ve olumlu–olumsuz eşleşme doğrulanmalı.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K11.1 İlk fiil | `ayni_tabanli_karsit_cift` + `ortak_zaman_siniri` + `ilk_oge` | `root=VERB` · `has=TAM_AOR` · `none=POLARITY_NEG` |
| K11.2 İkinci fiil | `ayni_tabanli_karsit_cift` + `ortak_zaman_siniri` + `ikinci_oge` | `root=VERB` · `has=POLARITY_NEG,TAM_AOR` |

## [İnceleme](SONUC.md)

**Hedef bir olay mı, ad veya sıfat bildiren durum mu?**

Önce zamanı paylaşılan olayları bağla. Eylemin nesnesi, yönü, çıkış yeri, öznesi veya kalıbı fiil okumasını destekleyebilir. Durum yükleminin -ken yolu ayrı kalır.

“Okurken”de neyin okunduğu yardımcı olur. “Sorunları giderken”de amaçlanan gövde için yazım incelemesi ayrı tutuldu.

Bir yer adı, en yakın fiil veya -rken sonu yeterli değil. Anlamın gerektirdiği gövde adayda yoksa başka fiile geçme.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K12.1 Geniş zamanlı zarf-fiil | `zaman_bagi` + `eylem_cercevesi_dogrulandi` + `genis_zaman_govdesi` | `root=VERB` · `seq=TAM_AOR,CONV_KEN` |
| K12.2 Ad veya sıfatla durum | `zaman_bagi` + `durum_yuklemi` | `root=NOUN,ADJ,PROPN` · `has=COP_WHILE` |

## [İnceleme](SONUC.md)

**Bir olayın zaman sınırı mı, yapılmaması mı, kaynağı mı?**

Önce sözcüğünün ve varsa ortak sıralamanın kapsamını bul. Eylem adından ayrılma, atlanan iş, koşul ve olumsuz kalıpları ayrı değerlendir.

“Silmeden önce” eylem adı ve ayrılma, “silmeden gizlemek” zarf-fiil. “Düşünmeden edememek”te düşünce gerçekleşebilir.

Zaman sınırından işin mutlaka yapıldığını çıkarma. Önceyi komşu diye doğrudan bağlama. -maksızın için eski -madan anahtarını kopyalama.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K13.1 Eylem adı ve ayrılma | `eylem_zaman_dayanagi` + `once_kapsami_dogrulandi` | `seq=VN_MA,CASE_ABL` |
| K13.2 Ayrılma tümleci | `ayrilma_isteyen_yuklem` + `eylem_adi_kaynak` | `seq=VN_MA,CASE_ABL` |
| K13.3 Yapılmadan gerçekleşen iş | `eylem_bagi` + `is_atlaniyor` + `madan_bicimi` | `has=CONV_MADAN` |
| K13.4 Olumsuz ön koşul | `kosul_bagi` + `gerekli_is_yok` + `madan_bicimi` | `has=CONV_MADAN` |
| K13.5 Kaçınılmazlık kalıbı | `kacinilmazlik_kalibi` + `madan_bicimi` | `has=CONV_MADAN` |
| K13.6 -maksızın zarf-fiili | `eylem_bagi` + `maksizin_bicimi` | `has=CONV_MAKSIZIN` |

## [İnceleme](SONUC.md)

**İki eylem zincir mi kuruyor, yoksa ad mı var?**

Ortak özne, hareket zinciri ve ikinci eylemin anlamını incele. Ölçülen bir niceliği ya da kaybı adlandıran öbekle karşılaştır.

“Sessizce kayıp gidiyordu” ile “ekonomik kayıp” ve tutarla belirtilmiş kayıp ayrı yapılar.

Tek başına yazıma veya sağda fiil olmasına güvenme. Kalıplaşmış ad ve sıfat seçenekleri korunmalı.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K14.1 Eylem zinciri | `iki_eylem_ayni_ozne` + `sirali_veya_birlesik_hareket` | `root=VERB` · `has=CONV_IP` |
| K14.2 Ad öbeği başı | `olculen_veya_nitelenen_ad` + `ad_obegi_basi` | `root=NOUN` · `final=NOUN` |

## [İnceleme](SONUC.md)

**Sözcük bir durumu mu, eylemin yapılışını mı belirtiyor?**

Yoksunluk ekini ve onu izleyen tarz ekini ayrı çöz. -CA için adın özelliğini, eylemin tarzını ve eşitlik hâlini farklı adaylar olarak tut.

“Hareketsiz” Gregor’un durumu, “sessizce” eylemin tarzı. “Düşmanca bir ifade” bir adı niteliyor.

Aynı ID dizisi farklı son türler taşıyabilir. Sözcük türü ile bağlandığı eylem tek bir etiket değildir.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K15.1 Yoksunluk sıfatı | `yoksunluk_anlami` + `durum_veya_ad_niteligi` | `has=WITHOUT` · `final=ADJ` |
| K15.2 Tarz zarfı | `ca_bicimi` + `eylemin_tarzi` | `has=DERIV_MANNER_CA` · `final=ADV` |
| K15.3 Niteleyen -CA | `ca_bicimi` + `nitelik_ada_bagli` | `any=CONV_CASINA,DERIV_SIMILAR_CA` · `final=ADJ` |
| K15.4 Eşitlik hâli | `ca_bicimi` + `esitlik_hal_bagi` | `has=CASE_EQU` |

## [İnceleme](SONUC.md)

**-acak / -ecek bir yargı mı, niteleme mi, içerik mi?**

Açık ad başı, özne ve ilgi–iyelik bağından hareket et. Bir beklentinin içeriği ile bir varlığı niteleyen yan cümle farklıdır.

“Oluşacak ciro”da sıfat-fiil, “fiyatlar artacak”ta çekimli fiil. “Artacağı beklentisi” bir içeriği adlandırıyor.

İlk sağ adı otomatik baş seçme. Eksilti, başlık, eşgüdüm ve soru parçacığının kapsamını denetle.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K16.1 Gelecek zaman yüklemi | `bagimsiz_yargi` + `gelecek_zaman_bagi` | `has=TAM_FUT` · `final=VERB` |
| K16.2 Gelecekteki olayı niteleyen sıfat-fiil | `nitelik_ada_bagli` + `gelecek_sifat_fiili` | `has=PART_FUT` · `final=ADJ` |
| K16.3 Adlaşmış gelecek içerik | `icerik_isteyen_ad` + `iyelikli_yan_cumle` + `gelecek_sifat_fiili` | `has=PART_FUT` · `final=NOUN` |
| K16.4 Diğer sıfat-fiil | `nitelik_ada_bagli` + `sifat_fiili_bagi` | `any=PART_DIK,PART_AN,PART_MIS,PART_AOR` · `final=ADJ` |

## [İnceleme](SONUC.md)

**Ek, nesne ve eyleyen ilişkisinde neyi değiştiriyor?**

Olayı başlatan, hareket eden ve etkilenen öğeleri belirle. Kök sınırı ile edilgenlik, dönüşlülük ve ettirgenlik yorumlarını ayrı kaydet.

“Koltuğu kıpırdattı” ettirgen. “Kıpırdanmaksızın” için dönüşlü tercih ayrı kayıtta, mevcut P21 yolunda VOICE_PASS var.

Yalnızca -n, -l veya -t görünümüne dayanma. Anlamsal çatı adaylarda bulunmuyorsa aynı parçalı başka çatıyı ödüllendirme.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K17.1 Ettirgen | `ettiren_katilimci` + `eylemi_yaptirma_veya_hareket_ettirme` | `has=VOICE_CAUS` |
| K17.2 Edilgen | `edilgen_cerceve` + `etkilenen_one_cikiyor` | `has=VOICE_PASS` |
| K17.3 Dönüşlü | `ozne_kendi_eyleminden_etkileniyor` + `donuslu_ek_siniri` | `has=VOICE_REFL` |

## [İnceleme](SONUC.md)

**Hangi sözcükler aynı başı paylaşıyor?**

Önce yan cümle, alıntı ve koordinasyon sınırlarını çiz. Yerel yüklemi, paylaşılan başı ve eksiltili öğeyi birbirinden ayır. Diğer kurallara bağ kısıtı ver.

“Hiç hareketsiz ve öyle korkutucu biçimde” iki derece öbeği içeriyor. “Yüklemeden veya … açmadan önce” ortak bir zaman sözü alabilir.

Birden çok makul baş varsa ilişkiyi açık bırak. Komşu sözcüğün kaynak ya da seçilmiş altın etiketini kullanma.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K18.1 Yerel bağ | `yan_cumle_siniri` + `yerel_bas_tek` | Yalnız ilişki |
| K18.2 Paylaşılan baş | `esgudum_siniri` + `ortak_bas_kaniti` | Yalnız ilişki |
| K18.3 Dar kapsam | `ilk_ogede_derece` + `ikinci_ogede_ayri_derece` | Yalnız ilişki |

## [İnceleme](SONUC.md)

**Anlam aynı görünse de kök ve olay dizisi aynı mı?**

Sözlük tabanı ile üretken türetimi aynı dış çekim altında karşılaştır. Aile tanığı, yapım ekinin bağımsız kanıtı ve anlam devamlılığı birlikte değerlendirilmeli.

“Günlük” ve “Yöneticisi” ailelerinde hazır kök ve türetilmiş yol ayrımı var. “Tanımla + ma” ile “tanım + la + ma” da aynı işlevi karşılayabilir.

Aynı son tür, aynı yazım veya tek kalan aday kök tercihini kanıtlamaz. Temsil farkını ayrıca kaydet.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |
|---|---|---|
| K19.1 Fiilden kişi veya araç adı | `eyleyici_veya_arac_adi` + `fiilden_turetim_kaniti` | `root=VERB` · `has=V_AGENT` |
| K19.2 Addan fiil ve adlaşma | `addan_fiil_kaniti` + `islem_adi_bagi` | `root=NOUN` · `seq=MAKE,VN_MA` |
| K19.3 Doğrudan fiilden adlaşma | `dogrudan_fiil_tabani_kaniti` + `islem_adi_bagi` | `root=VERB` · `has=VN_MA` · `none=MAKE` |

## [İnceleme](SONUC.md)

**Okumak için metni değiştirmek gerekiyor mu?**

Özgün aralığı ve yazımı sakla. Düzeltmeyi konuma özgü ayrı bir varsayım olarak tut.

Üç adres yalnız yazım denetiminde. Başka bir “giderken” otomatik olarak dışarıda kalmaz.

Düzeltme gerektiren konumda özgün adaylara yeni yazımın anlamını yükleme.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

## [İnceleme](SONUC.md)

**Doğru anlamı ve tam yolu taşıyabilecek aday var mı?**

Boş aday listesini, yanlış kökü, eksik olay yolunu ve temsil alternatifini ayır. Eksik yol A3 başarısızlığı sayılmaz.

52 Yöneticisi konumu boş. İki Okuyucusu konumunda birer aday var. Kıpırdanmaksızın için çatı ayrımı ayrıca tutuluyor.

Teknik aday var ama anlamı karşılamıyorsa çekimser kal. Aday ekleme.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

## [İnceleme](SONUC.md)

**Kaynak, aday anahtarı ve fiziksel yol nerede ayrılıyor?**

Başlangıç kökü ve türünü, sıralı olayları, bitiş türünü ve kimlikleri ayrı kaydet. Farkın ilk görüldüğü yeri raporla.

Hareketsiz sıfat ve zarf yollarında parça kimlikleri aynı. Tanımlama için iki yolun olayları farklı.

Etiket eşlemesi kesin değilse eğitim hedefi üretme. Sözcük türlerini yalnız ID dizisinden çıkarsama.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

## [İnceleme](SONUC.md)

**Aday, seçim ve kabul aynı aşamaya mı ait?**

A3’ün önerdiği kanonik anahtar ile A2’nin yayımlama kararını ayır. Örtüşen kayıtları birleştir, belge ve veri bölümünü koru.

Aynı sözcük grubunda adayın değişmesi, yayımlanan ID’nin değişmesiyle aynı olay olmayabilir.

Kayıtlı karar yoksa hata sayma. DEV, CALIB ve eski iç sonuçlardan bağımsız başarı çıkarma.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)

## [İnceleme](SONUC.md)

**Kart bir karar mı, yönlendirme mi?**

Bir adresin önceki incelemelerini sakla. Geçmişteki sıradaki inceleme kartını güncel açık iş sayma.

D1307’deki iki adres P415’te tamamlandı. 15 adresin ilerleme kartı yeni bir dil örneği üretmez.

Kart başına oy verme. Aynı adresi çok sayıda kartta görünse de bir kez say.

[İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md) · [İnceleme](SONUC.md)
