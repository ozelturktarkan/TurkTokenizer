# P284A · P1–P13 desenleri

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kart verisi](desenler.json) · [Kaynak dizini](KAYNAKLAR.md)

Bu kartlar arşivdeki ölçümleri ve yorumları bir araya getirir. Örnekler birden fazla kartta yer alabilir. Karşılaştırmalar kendi aşamalarının ölçütleriyle sınırlıdır.

## D29 · Ek biçimi ve telaffuz

[İnceleme](SONUC.md) · A1 · 25 kayıt

**Bir ekin yüzey biçimini yazım mı, okunuş mu belirliyor?**

P1’de “Taylor’ın”, “İMKB’nin” ve “millîyim” gibi çiftlerde beklenen yolun varlığı ve karşı yolun yokluğu birlikte kontrol edilmiş. Başlangıçta 9/25, iki müdahale birlikte 25/25.

Bu 25 çift hedefli bir denetim. DEV’de lemma ve tür uyumu 3.173’ten 3.172’ye indi. Yeni bir geçerli yol başka bir tercihi etkileyebilir.

**Yeni sözcükte kontrol** — Yeni adın telaffuzunu, son ünlüyü, ekin giriş koşulunu ve rakip yolu birlikte kaydet.

Örnek adresler · vicahîye `P1/1` · zekâya `P1/2` · rükûya `P1/3` · millîyim `P1/4`

## D30 · Aynı kök ve tür, farklı ek

[İnceleme](SONUC.md) · Gösterim · 15 kayıt

**“Senin evin büyük” ile “Evin kapısı açık” için ev ve NOUN bilgisi yeterli mi?**

P3 ve P4’te iki örneğin beklenen kökü ve türü aynı. P13, evin için ikinci tekil iyelik ile ilgi durumunu iki ayrı ek yoluyla gösteriyor. İki cümle bu yüzden ortak adres taşıyor.

15 kısa örneğin 13’ünde P4 HR_0.25 beklenen sözlüksel çıktıyla uyuşuyor. “Sen geldin mi?” ile “Güzel mi güzel bir ev” örneklerinde model mi için NOUN seçmiş.

**Yeni sözcükte kontrol** — Önceki ölçütün hangi ayrımı görebildiğini kontrol et. Aynı kök ve türle farklı ek işlevlerini sınayan karşı örnekleri koru.

Örnek adresler · evin `P13-BOUNDARY-08` · Evin `P13-BOUNDARY-09` · mi `P3/1` · musun `P3/2`

## D31 · Retten sonra ne kaldı?

[İnceleme](SONUC.md) · A2, aday ve görünüm · 61 kayıt

**P6.1’in BPE’ye yönlendirdiği 61 CALIB uyuşmazlığında başka bir yol var mı?**

P7 ölçütlerinde 13 konumda uyumlu başka analiz bulunuyor. 12’sinde yalnız sözlüksel görünüm uyumlu. 36’sında iki ölçüte göre de uyumlu aday yok.

İki belirsiz CALIB hedefi bu 61’e eklenmedi. BPE’ye çekmek eksik yolu üretmiyor. Bu aşamada ölçülen özellikler P21 tam yolu ile aynı ölçütü taşımıyor.

**Yeni sözcükte kontrol** — Önce havuzdaki uyumlu alternatifi bul. Yalnız görünüm uyumu varsa kök ve ekleri ayrıca incele.

Örnek adresler · Saffet `IMST/imst:00075233_1/0-6` · yetinme `IMST/imst:00075233_1/176-183` · Uğur `IMST/imst:00080111_1/137-141` · Cumhurbaşkanı `IMST/imst:00086122_1/62-75`

| P7’de gözlenen durum | Kayıt | Örnek |
|---|---:|---|
| Uyumlu alternatif var | 13 | bu, var, kan |
| Yalnız görünüm uyuyor | 12 | yetinme, mi, miyim |
| Uyumlu aday bulunmadı | 36 | Saffet, Uğur, Cumhurbaşkanı |

## D32 · Adayları ayıramayan bağlam ipuçları

[İnceleme](SONUC.md) · Seçici · 994 kayıt

**İki aday aynı türdeyse hangisinin iyelik veya belirtme taşıdığını ne ayırır?**

1.323 zor TRAIN örneğinin 994’ünde üç özellik ailesi iki tarafa aynı değerleri veriyor. Bunların 322’sinde iki adayın çıkışı da NOUN. “Yuvaları” örneğinde çoğul belirtme ile üçüncü kişi iyeliği ayrışıyor.

P7’nin birleşik DEV kolunda altı uyum kazanılmış, altı uyum kaybedilmiş. Beş değişimde iki karar da uyumsuz. 994 satır etiket düzeltmesi sayılmıyor.

**Yeni sözcükte kontrol** — Yüklemin nesnesini ve tamlayanı birlikte ara. Eski IMST hedefiyle P21’in tam yolunu ayrı izle.

Örnek adresler · yuvaları `IMST/TRAIN/imst:00006231_20/21` · geri `IMST/TRAIN/imst:00084111_58/7` · Çok `IMST/TRAIN/imst:00006231_37/0` · çok `IMST/TRAIN/imst:00032161_143/7`

### Eski “çok”, “önce” ve “geri” kayıtları

P7 TRAIN’de olumlu ve rakip sütunları iki adayın çıkış türünü gösterir. Özelliklerin eşitliği adayların cümledeki görevini çözmüyor. Adresin son sayısı eski analiz sırasıdır. Aynı yazılış birden çok kez geçiyorsa hedef yeri tahmin edilmedi.

| Konum | Biçim | Olumlu → rakip |
|---|---|---|
| `IMST/TRAIN/imst:00006231_37/0` | Çok | ADJ → ADV |
| `IMST/TRAIN/imst:00032161_143/7` | çok | ADJ → ADV |
| `IMST/TRAIN/imst:00032161_188/1` | çok | ADJ → ADV |
| `IMST/TRAIN/imst:00038121_29/12` | önce | ADP → ADV |
| `IMST/TRAIN/imst:00084111_54/8` | çok | ADJ → ADV |
| `IMST/TRAIN/imst:00084111_58/7` | geri | ADJ → ADV |
| `IMST/TRAIN/imst:00131266_265/5` | önce | ADV → ADP |
| `IMST/TRAIN/imst:00131266_354/0` | Çok | ADJ → ADV |
| `IMST/TRAIN/imst:00131266_372/4` | çok | DET → ADV |
| `IMST/TRAIN/imst:00142211_309/0` | Çok | ADJ → ADV |
| `IMST/TRAIN/imst:00166271_35/0` | Önce | ADV → ADP |
| `IMST/TRAIN/imst:00166271_59/4` | önce | ADV → ADP |
| `IMST/TRAIN/imst:20200000_65/4` | çok | ADJ → ADV |
| `IMST/TRAIN/imst:20200000_81/7` | çok | ADP → ADV |
| `IMST/TRAIN/imst:20210000_13/5` | çok | ADJ → ADV |
| `IMST/TRAIN/imst:20210000_19/8` | çok | ADJ → ADV |
| `IMST/TRAIN/imst:20210000_23/4` | önce | ADP → ADV |
| `IMST/TRAIN/imst:20210000_67/13` | çok | ADP → ADV |
| `IMST/TRAIN/imst:20270000_39/3` | çok | ADJ → ADV |
| `IMST/TRAIN/imst:20270000_5/2` | çok | DET → ADV |
| `IMST/TRAIN/imst:20580000_44/0` | Önce | ADP → ADV |
| `IMST/TRAIN/imst:22080000_14/0` | Çok | ADJ → ADV |

P7 CALIB’de ayrıca dört “çok” ve iki “önce” var. Altısında da seçilen biçimbilimsel özellikler kaynakla uyumlu, çıkış BPE. Bunlar P284’ten ayrı IMST adresleri.

## D33 · Eksik yolun ilk göründüğü aşama

[İnceleme](SONUC.md) · A1 ve kaynak · 587 kayıt

**Kaynakla uyumlu yol hangi aşamada bulunabiliyor?**

512 TRAIN cümlesinde 550 bilinen hedef P8’de erişilemiyor. P9’da 127, P10’da 57, P11’de 57 ve P12’de 45 konum bu kuyruktan çıkıyor. 264 bilinen hedef açık.

P8’deki beş ID yüzey sorunu ve 32 bilinmeyen kaynak ayrı tutuldu. P12’nin 45 kazanımının 31’i şablon ve 14’ü bağlama özgü etiket değişikliğiyle açıklanıyor.

**Yeni sözcükte kontrol** — Eski ve yeni hedef aynı mı, aday üretilebiliyor mu, yüzey ID’lerle kodlanabiliyor mu diye ayrı kontrol et.

Örnek adresler · Vinci'nin `3.191.49/7` · Didim `3.23.27/2` · Doğan `3.298.29/1` · özetliyorsa `2.1.170/7`

## D34 · Özel ad ve yanlış kaynak kökü

[İnceleme](SONUC.md) · Etiket ve ret · 16 kayıt

**P11’in kaynakla uyuştuğu “Vinci’nin” neden yeniden incelendi?**

Leonardo da Vinci bağlamında eski hedef vinç + iyelik + ilgi idi. P11 bu yolu kabul etti. P11S BPE’ye döndü. P12 kaynağı Vinci + ilgi olarak düzeltti ve bu yolu kabul etti.

“Didim” için doğru ad etiketi girilse de P12’de yol erişilemedi. Düzeltilen 16 konumun 15’i kabul edildi. Benzer ham biçim ve etiket taşıyan 124 başka konum belirsiz bırakıldı.

**Yeni sözcükte kontrol** — Özel adı bağlamla doğrula. Sözlükteki ad okuması ve yüzeydeki ekler incelenmeden bütün eş yazımlara tek işlem uygulama.

Örnek adresler · Vinci'nin `3.191.49/7` · Didim `3.23.27/2` · Dorian `1.1.303/8` · Clem `1.6.580/4`

| TRAIN konumu | Biçim | P12 hedefi | P12 çıkışı | P21 karşıt satırı |
|---|---|---|---|---|
| `3.191.49/7` | Vinci'nin | `vinci/PROPN + CASE_GEN` | MORPH | var |
| `3.23.27/2` | Didim | `didim/PROPN` | BPE | yok |
| `1.1.303/8` | Dorian | `dorian/PROPN` | MORPH | yok |
| `1.6.580/4` | Clem | `clem/PROPN` | MORPH | yok |
| `1.14.30/0` | Natalya | `natalya/PROPN` | MORPH | yok |
| `1.14.356/2` | Natalya | `natalya/PROPN` | MORPH | yok |
| `1.14.356/10` | Natalya | `natalya/PROPN` | MORPH | yok |
| `2.1.6374/8` | Active | `active/PROPN` | MORPH | yok |
| `3.15.8/4` | Cruise | `cruise/PROPN` | MORPH | yok |
| `3.199.48/10` | Hellimle | `hellim/NOUN + CASE_INS` | MORPH | var |
| `3.210.37/5` | Youla | `youla/PROPN` | MORPH | var |
| `3.214.7/25` | Papermoon | `papermoon/PROPN` | MORPH | yok |
| `3.282.3/5` | Tıp | `tıp/NOUN` | MORPH | var |
| `3.308.1/0` | Alya | `alya/PROPN` | MORPH | yok |
| `3.308.1/8` | Alya | `alya/PROPN` | MORPH | yok |
| `3.308.64/13` | Alya | `alya/PROPN` | MORPH | yok |

P21 üstverisi yalnız karşıt adaylı seçici satırlarını gösterir. Satırın bulunmaması modelin bu sözcüğü hiç görmediğini veya adayın eksik olduğunu kanıtlamaz.

## D35 · Sözlük kökü veya üretken türetim

[İnceleme](SONUC.md) · Temsil · 962 kayıt

**“Oyuncu” tek bir sözlük maddesi mi, oyun kökü ve yapım eki mi?**

P12’nin 24 kök ve tür şablonu 962 TRAIN hedefinde kullanılmış. Oyuncu için oyun + N_AGENT, yönetici için yönet + V_AGENT örnekleri var. Sonraki çekim eklerinin sırası korunmuş.

802 konum P21’in karşıt adaylı eğitim üstverisinde aynı kök ve ek başlangıcıyla doğrulandı. Kalan 160 için bu dosyadan işlem nedeni çıkarılamaz. Şablon sayısı etiket hatası sayısı vermez.

**Yeni sözcükte kontrol** — Yeni biçimde kökün türü ile yapım olayını sınadıktan sonra kalan çekimi incele. Sözlükselleşmiş karşı okumayı sakla.

Örnek adresler · oyuncu `3.52.12/23` · yönetici `2.1.890/8` · güreşçi `3.224.9/7` · güreşçisi `3.224.2/13`

| Kaynak kök ve tür | Şablonun başlangıcı | TRAIN | P21 karşıt satırı | Tanık |
|---|---|---:|---:|---|
| güreşçi/NOUN | `güreş/NOUN + N_AGENT` | 6 | 2 | `3.224.2/13` |
| tatilci/NOUN | `tatil/NOUN + N_AGENT` | 2 | 2 | `3.6.3/9` |
| oyuncu/NOUN | `oyun/NOUN + N_AGENT` | 92 | 46 | `1.1.205/0` |
| fotoğrafçı/NOUN | `fotoğraf/NOUN + N_AGENT` | 6 | 4 | `3.294.8/2` |
| turizmci/NOUN | `turizm/NOUN + N_AGENT` | 5 | 3 | `3.11.52/1` |
| işletmeci/NOUN | `işletme/NOUN + N_AGENT` | 22 | 22 | `3.10.17/0` |
| cumhuriyetçi/NOUN | `cumhuriyet/NOUN + N_AGENT` | 2 | 1 | `3.238.26/19` |
| eğitimci/NOUN | `eğitim/NOUN + N_AGENT` | 7 | 4 | `3.159.1/11` |
| sanatçı/NOUN | `sanat/NOUN + N_AGENT` | 34 | 16 | `1.1.103/7` |
| tasarımcı/NOUN | `tasarım/NOUN + N_AGENT` | 45 | 14 | `2.1.221/13` |
| futbolcu/NOUN | `futbol/NOUN + N_AGENT` | 74 | 40 | `3.47.24/0` |
| ipekçi/NOUN | `ipek/NOUN + N_AGENT` | 6 | 6 | `3.12.17/5` |
| demirci/NOUN | `demir/NOUN + N_AGENT` | 7 | 5 | `1.6.15/3` |
| yönetici/NOUN | `yönet/VERB + V_AGENT` | 292 | 292 | `1.8.70/1` |
| uygulama/NOUN | `uygula/VERB + VN_MA` | 273 | 258 | `2.1.259/3` |
| geleneksel/ADJ | `gelenek/NOUN + RELATED` | 20 | 18 | `2.1.279/0` |
| toplumsal/ADJ | `toplum/NOUN + RELATED` | 12 | 12 | `1.8.58/8` |
| bedensel/ADJ | `beden/NOUN + RELATED` | 8 | 8 | `3.73.1/1` |
| kayıtsız/ADJ | `kayıt/NOUN + WITHOUT` | 4 | 4 | `1.15.95/1` |
| asılsız/ADJ | `asıl/NOUN + WITHOUT` | 1 | 1 | `3.253.16/12` |
| köklü/ADJ | `kök/NOUN + WITH` | 5 | 5 | `3.97.36/30` |
| sahiplik/NOUN | `sahip/NOUN + N_NESS_PLACE` | 11 | 11 | `2.1.125/4` |
| müdürlük/NOUN | `müdür/NOUN + N_NESS_PLACE` | 19 | 19 | `1.13.161/1` |
| gazetecilik/NOUN | `gazete/NOUN + N_AGENT + N_NESS_PLACE` | 9 | 9 | `3.129.24/22` |

## D36 · İyelik ve belirtme arasında yer değiştiren hata

[İnceleme](SONUC.md) · Seçici ve yol · 34 kayıt

**Toplam aynı kaldığında hangi cümleler değişti?**

13 kısa örnekte P12, P14 ve P16’nın her birinde sekiz seçim ve yedi kabul hedefle uyuştu. P16 “Onun kitabı masada” için iyeliği buldu, “Kitabı okudum” örneğinde ise belirtme yerine iyelik seçti.

P13’ün ayrı 21 doğal incelemesi P14’teki 21 adresle aynı. 19’u düzeltildi, biri korundu ve biri karantinaya alındı. Yazılmış 13 örnek bu 21 konumdan ayrı.

**Yeni sözcükte kontrol** — Aynı yazılışta hem iyelik hem nesne bağlamını koru. “Senin kitabını” ile “onun kitabını” için ek sınırını ve sıralı ID’leri ayrı karşılaştır.

Örnek adresler · kitabı `P13-BOUNDARY-01` · Kitabı `P13-BOUNDARY-02` · kitabın `P13-BOUNDARY-03` · Kitabın `P13-BOUNDARY-04`

### Yazılmış 13 karşıt bağlam

Aşağıdaki ID’ler P13’te önerilen fiziksel tanığın sıralı kimlikleridir. P12 ve P14’ün seçim ve çıkışları bu örneklerde aynı. Uyum, beklenen tam anahtar ile karşılaştırmayı gösteriyor.

| Cümle | Beklenen parçalar | Tarihsel ID | P12 ve P14 | P16 |
|---|---|---|---|---|
| Onun kitabı masada. | `kitab + ı` | `20605 224054` | fark · MORPH | uyum · MORPH |
| Kitabı okudum. | `Kitab + ı` | `20601 223448` | uyum · MORPH | fark · MORPH |
| Senin kitabın kayboldu. | `kitab + ın` | `20605 224041` | fark · MORPH | fark · MORPH |
| Kitabın kapağı yırtıldı. | `Kitab + ın` | `20601 223533` | uyum · MORPH | uyum · MORPH |
| Senin kitabını gördüm. | `kitab + ın + ı` | `20605 224041 223448` | fark · MORPH | fark · MORPH |
| Onun kitabını gördüm. | `kitab + ı + nı` | `20605 224054 223469` | uyum · MORPH | uyum · MORPH |
| Benim evim büyük. | `ev + im` | `212337 224028` | uyum · MORPH | uyum · MORPH |
| Senin evin büyük. | `ev + in` | `212337 224042` | fark · MORPH | fark · MORPH |
| Evin kapısı açık. | `Ev + in` | `212336 223534` | uyum · MORPH | uyum · MORPH |
| Onun evi büyük. | `ev + i` | `212337 224055` | uyum · MORPH | uyum · MORPH |
| Evi gördüm. | `Ev + i` | `212336 223449` | fark · MORPH | fark · MORPH |
| Sizin eviniz güzel. | `ev + iniz` | `212337 224100` | uyum · BPE | uyum · BPE |
| Bizim evimiz güzel. | `ev + imiz` | `212337 224076` | uyum · MORPH | uyum · MORPH |

“Senin kitabını” için ikinci tekil iyelik ve belirtme, “onun kitabını” için üçüncü tekil iyelik ve belirtme bekleniyor. İki yüzey aynı. Ek sınırı, işlev ve çıkış kimlikleri farklı.
