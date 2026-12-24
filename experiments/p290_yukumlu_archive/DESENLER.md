# P290 · Yükümlü, yükümlülük ve aynı ek dizisini taşıyan sözcükler

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

Tam yol, başlangıç kökü ve türünden son türe kadar sıralı işlemleri içerir. ID dizisi görünen parçaları kodlar. Sıfır adlaşmasında ek bir harf dizisi çıkmaz. Tablolardaki adresler birkaç kartta yer alabilir.

## D70 · İki “yükümlüye”

[İnceleme](SONUC.md) · 2 konum

**Aynı cümlede iki “yükümlüye” neden farklı çıktı verdi?**

“Yükümlüye verildiğinde” ilk geçiş. P243 ve P244 dizilerinde [72520, 223656, 223488] var. “Vergi,yükümlüye tebliğ” ikinci geçiş. Virgül sınırı açılınca aynı üç ID burada da yayımlandı.

Kaynak iki konumda da yükümlü/NOUN ve yönelme veriyor. P244’ün tekil aday kaydı yalnız ikinci konum için var. İlk konumun fiziksel ID’leri tam cümleden ayrıldı.

Görünen yükümlü gövdesini, yönelme ekini ve başlangıç kökünü ayrı say. ZERO_NOUN adlaşması görünür bir parça veya ek ID’si eklemiyor.

| Başlangıç | Kaynak satırı | Bağlam | P243 ID | P244 ID |
|---|---|---|---|---|
| 59 | 3241956 | hakkuk fişi kesilip yükümlüye verildiğinde tahakkuk e | [72520, 223656, 223488] | [72520, 223656, 223488] |
| 132 | 3241965 | e tarh edilen vergi,yükümlüye tebliğ edilip itiraz sü | [474, 433, 560, 314] | [72520, 223656, 223488] |

Her iki kaynak satırında da lemma “yükümlü”, tür NOUN, durum Dat. P244’te iki sözcüğün fiziksel dizisi de yüküm + lü + ye. İkinci konumun tam aday anahtarında WITH, ZERO_NOUN ve CASE_DAT sıralı. İlk konumda yalnız görünen parçalar ve ID’ler doğrulandı.

| Parça | Sabit ID | Tür | Kayıt |
|---|---|---|---|
| yüküm | 72520 | ROOT | ZL:26291 |
| lü | 223656 | WITH | isE0004 |
| ye | 223488 | CASE_DAT | hlE0016 |

İkinci konumda A2 puanı 0,881343, eşik 0,876582. P243 tek boşluk kontrolü, P244 özgün yazım ve P250–P251 odak kaydı aynı morfolojik çıktıyı veriyor.

## D71 · Yükümden üç ayrı yol

[İnceleme](SONUC.md) · 5 konum

**“Yükümlü”den sonra yol nerede ayrılıyor?**

Beş eğitim kaydının dördünde WITH sonrasında A_NESS ile yükümlülük adı oluşuyor. “Yükümlüsünüz”de sıfat yüklem oluyor ve ikinci çoğul kişi işaretleniyor. “Yükümlüye”deki adlaşma üçüncü bir yol.

Beş tam yol sıklık tablosunda yer alıyor. Dört örneğin rakipleri de kayıtlı. “Yükümlüsünüz” için bu üstveride satır yok. Bu eksiklikten aday sayısı veya kabul sonucu çıkarmadık.

Ortak başlangıç yüküm/NOUN + WITH → ADJ. Sonraki ek için adlaşma, ad türetimi ve yüklem yollarını ayrı tut.

| TRAIN adresi | Biçim | P21 tablosundaki yol | İç eğitimdeki tam yol sayısı | Kayıtlı aday sayısı |
|---|---|---|---|---|
| 3.15.13/16 | yükümlülükler | yüküm/NOUN + WITH + A_NESS + NUMBER_PL | 1 | 5 |
| 3.40.5/2 | yükümlülüklerimizi | yüküm/NOUN + WITH + A_NESS + NUMBER_PL + POSS_1_PLUR + CASE_ACC | 0 | 3 |
| 3.201.14/12 | yükümlülüklerin | yüküm/NOUN + WITH + A_NESS + NUMBER_PL + CASE_GEN | 1 | 6 |
| 3.218.90/8 | yükümlüsünüz | yüküm/NOUN + WITH + COP_PRESENT + AGR_2_PLUR | 1 | satır yok |
| 3.257.27/11 | yükümlülüğün | yüküm/NOUN + WITH + A_NESS + CASE_GEN | 0 | 2 |

“Yükümlülükler” için NUMBER_PL ile COP_PRESENT + AGR_3_PLUR ayrı adaylar. “Yükümlülüklerin” ve “yükümlülüğün” için tamlayan ile ikinci tekil iyelik yolları yarışıyor. Aday bulunması tek başına seçim veya kabul bilgisi vermez.

## D72 · İç eğitimde görülmeyen iki biçim

[İnceleme](SONUC.md) · 6 konum

**Kök görüldüğünde daha önce görülmemiş tam biçim seçilebildi mi?**

İç eğitimde yüküm/NOUN üç kez kayıtlı. “Yükümlülüğün” deseninin dört başka kökte tanığı var. “Yükümlülüklerimizi” için tam desenin sayımı sıfır. İki aday grubunda da A3 kaynakla eşleşen yolu seçti.

P259 eski iç değerlendirmeye dayanıyor. A2 ölçülmedi. Yeni kök keşfi sınanmadı. Dört karşılaştırma kaydı eğitim tablosundaki yolları gösteriyor.

Bir biçimi değerlendirirken yazılışın, kök ile türün, tam ek dizisinin ve kökle birlikte tam yolun görülüp görülmediğini ayır.

| İç değerlendirme | Kök sayımı | Aynı tam desen | Tam yol | Aday | A3 seçiminin görünen parçaları | Sabit ID karşılıkları |
|---|---|---|---|---|---|---|
| yükümlülüklerimizi | 3 | 0 | 0 | 3 | yüküm + lü + lük + ler + imiz + i | [72520, 223656, 223960, 222967, 224076, 223449] |
| yükümlülüğün | 3 | 4 | 0 | 2 | yüküm + lü + lüğ + ün | [72520, 223656, 223972, 223542] |

Sayımlar P259’un iç eğitim bölümüne ait. Sütunlardaki ID’ler seçilen yolun sözlükteki karşılığıdır. P259 bu ID’leri yayımlayan bir A2 kararı üretmedi. P21’in bütün eğitim tablosunda iki biçim de birer kez var.

### Başka kökte aynı tamlayan deseni

| Kayıt | Bağlam | Yol |
|---|---|---|
| Mutluluğun · 1.2.793/0 | Mutluluğun için böyle gerekiyorsa  | mut/NOUN + WITH + A_NESS + CASE_GEN |
| pürüzlülüğün · 3.81.9/35 | rikimine neden olan pürüzlülüğün büyüklüğünün belirleyec | pürüz/NOUN + WITH + A_NESS + CASE_GEN |
| eşliliğin · 3.90.21/4 | Prof. Beyaz , çok eşliliğin eski savaş döneminin so | eş/NOUN + WITH + A_NESS + CASE_GEN |
| hareketliliğin · 3.166.42/16 | ları da alandaki bu hareketliliğin bir parçasıydı . | hareket/NOUN + WITH + A_NESS + CASE_GEN |

“Mutluluğun için” kaydı dahil bu dört tanık, eğitim tablosunda hangi yolun kayıtlı olduğunu gösteriyor. Bağlamın ayrıca doğrulandığı dört insan kararı olarak sayılmadı.

## D73 · Adlaşma ve yönelme

[İnceleme](SONUC.md) · 8 konum

**“Yükümlüye” ile aynı yolu hangi ad kökleri destekliyor?**

Güvenlikliye, mahalleliye, engelliye, gizliye ve pahalıya aynı NOUN → WITH → ZERO_NOUN → CASE_DAT dizisini taşıyor. “Onluya” sayıyla başlıyor ve fazladan adlaşma içeriyor.

Tam yol benzerliği kişi anlamını garanti etmiyor. “Gizliden gizliye” ve “pahalıya mal olmak” aynı yolu farklı görevlerde kullanıyor.

Fiilin beklediği yönelme tümlecine, söz öbeğine ve cümledeki gönderime bak. Sayıyla başlayan yolu beş ad köküne ekleme.

| Kayıt | Bağlam | P21 yolu | Aynı başlangıç türü ve ek dizisi |
|---|---|---|---|
| güvenlikliye · 2.1.886/6 | enlikliden en düşük güvenlikliye doğru sıralamak iyi bir | güvenlik/NOUN + WITH + ZERO_NOUN + CASE_DAT | evet |
| mahalleliye · 3.39.25/5 | toplantı düzenleyip mahalleliye önerilerde bulunmuş . | mahalle/NOUN + WITH + ZERO_NOUN + CASE_DAT | evet |
| onluya · 3.69.35/5 | refl as çıkmadı ise onluya doğru karo oynayın . | on/NUM + ZERO_NOUN + WITH + ZERO_NOUN + CASE_DAT | hayır |
| engelliye · 3.73.43/3 | iye'deki 7.5 milyon engelliye karşı sorumluluğumuz va | engel/NOUN + WITH + ZERO_NOUN + CASE_DAT | evet |
| gizliye · 3.339.6/33 | lel olarak gizliden gizliye büyük bir yarış yaşandı | giz/NOUN + WITH + ZERO_NOUN + CASE_DAT | evet |
| pahalıya · 3.365.7/37 | nakliye olarak daha pahalıya mal oluyor . | paha/NOUN + WITH + ZERO_NOUN + CASE_DAT | evet |

P21 tam sıklık tablosunda yüküm/NOUN beş ayrı yolda geçiyor. “Yükümlüye” yazılışı ve bunun tam anahtarı tabloda yok. Aynı başlangıç türü, türetim, çekim ve son tür başka beş ad kökünde var. “Onluya” NUM ile başlıyor.

## D74 · Dış etiketler ve “benim yüküm”

[İnceleme](SONUC.md) · 5 konum

**Yazılışta “yüküm” geçmesi aile üyeliğini kanıtlar mı?**

IMST’de “Benim yüküm bana yetiyor” örneği yük/NOUN ve birinci tekil iyelik taşıyor. BOUN üç ayrı cümlede yükümlülük/NOUN etiketinin yanında yükümlüden türemeyi işaretliyor.

BOUN’da “yükümlülükleri” için iyelik ve belirtme birlikte kayıtlı. Yüzeyle hizalama ayrıca incelenmeli. Bu dış etiketler model kararı olarak sayılmadı.

Kaynağın kök alanı ile türetim bilgisini ayrı oku. Yalnız ortak harflere dayanarak aileye katma.

| Kaynak | Bağlam | Lemma | Özellikler | Ek bilgi |
|---|---|---|---|---|
| BOUN · ess_1839 | re, çeşitli çalışma yükümlülükleri (angarya) getirilerek e | yükümlülük | Case=Acc&#124;Number=Plur&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3 | DerivedFrom=yükümlü |
| BOUN · bio_1862 |  ve de ağır bir suç yükümlülüğü. | yükümlülük | Case=Nom&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3 | DerivedFrom=yükümlü&#124;SpaceAfter=No |
| BOUN · news_5 | Önemli bir yükümlülük: Türkiye artık yönlendi | yükümlülük | Case=Nom&#124;Number=Sing&#124;Person=3 | DerivedFrom=yükümlü&#124;SpaceAfter=No |
| IMST · 00105133_146 | Benim yüküm bana yetiyor, Hülya, ha | yük | Case=Nom&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=1 | _ |

“Çalışma yükümlülükleri” için kaynak Number=Plur, Person[psor]=3 ve Case=Acc veriyor. Üçüncü tekil iyelik ve belirtme birlikte yorumlanırsa “yükümlülüklerini” biçimi beklenir. Kaynak satırı korunarak bu okuma incelemeye ayrıldı. “Ağır bir suç yükümlülüğü” ve DEV’deki “sermaye tutma yükümlülüğü” farklı cümlelerdeki aynı yazılışlardır.

## D75 · Köklü, yükümlü ve yükümlüsünüz

[İnceleme](SONUC.md) · 15 konum

**Sıfat üreten WITH yolu farklı köklerde nasıl kullanılmış?**

D35’teki beş “köklü” örneği bir P12 şablonuyla kök/NOUN + WITH yoluna geçirilmiş. “Yükümlüsünüz”de ise yüküm + WITH kaynak etiketinde zaten var. Aynı yüklem ve kişi dizisi başka altı kökte yedi kez kayıtlı.

İki “yükümlü” DEV örneği aynı belgeden. Diğer köklerdeki yedi tanık altı ayrı yazılışa karşılık geliyor.

Üretken çözüm ile tek sözlük maddesini ayrı tut. Mevcut etiketin hangi başlangıcı kullandığını kontrol etmeden yeni düzeltme sayma.

| Adres | Yazılış | Kaynak | P21 tam yolu |
|---|---|---|---|
| 3.97.36/30 | köklü | köklü+Adj | kök/NOUN + WITH |
| 3.97.38/16 | köklü | köklü+Adj | kök/NOUN + WITH |
| 3.97.52/10 | köklü | köklü+Adj | kök/NOUN + WITH |
| 3.105.11/2 | köklü | köklü+Adj | kök/NOUN + WITH |
| 3.118.20/1 | köklü | köklü+Adj | kök/NOUN + WITH |
| 1.2.521/9 | heyecanlısınız | heyecan+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | heyecan/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |
| 1.2.708/2 | haklısınız | hak+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | hak/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |
| 1.10.69/2 | haklısınız | hak+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | hak/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |
| 2.1.22/3 | bağlısınız | bağ+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | bağ/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |
| 3.17.45/26 | şanslısınız | şans+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | şans/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |
| 3.91.59/8 | borçlusunuz | borç+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | borç/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |
| 3.105.33/5 | uyumlusunuz | uyum+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | uyum/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |
| 3.218.90/8 | yükümlüsünüz | yüküm+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Verb+Zero+Pres+A2pl | yüküm/NOUN + WITH + COP_PRESENT + AGR_2_PLUR |

“Köklü” için kaynak köklü/ADJ ile başlıyor. P12 şablonu kök/NOUN + WITH yolunu hedefliyor. “Yükümlüsünüz” kaynağı en baştan yüküm adını ve With türetimini içeriyor. P12’ye yeni bir yükümlü şablonu atfedilmedi.

## D76 · Seçim ve yayımlama

[İnceleme](SONUC.md) · 3 konum

**Doğru adayın seçilmesi çıktı için yeterli mi?**

Üç DEV konumunda P21 doğru tam yolu seçti. Üçünü de reddetti. P185 ve P248–P255 karşılaştırmalarındaki kayıtlı kararlarda bir “yükümlü” kabul edildi. İki sözcük BPE kaldı.

İki “yükümlü” aynı belgedeki benzer ifadelerde geçiyor. Sürümler aynı geliştirme kayıtlarını kullanıyor. P250 bir karşılaştırma koşusu.

Sıralamadaki yol, A2 kabulü ve yayımlanan ID dizisi ayrı kayıtlardır. Birbirine yakın bağlamları bağımsız belge diye sayma.

| DEV konumu | Yol | Aday | Öneri ID’leri | P21 kabul | P185 ve sonraki rota |
|---|---|---|---|---|---|
| yükümlü · 3.248.72/34 | yüküm/NOUN + WITH | 2 | [72520, 223656] | yok | MORPH [72520, 223656] |
| yükümlü · 3.248.74/23 | yüküm/NOUN + WITH | 2 | [72520, 223656] | yok | BPE [474, 433, 560] |
| yükümlülüğü · 3.351.30/12 | yüküm/NOUN + WITH + A_NESS + POSS_3_SING | 2 | [72520, 223656, 223972, 224060] | yok | BPE [474, 433, 116, 424, 265, 1301] |

| Adres | Bağlam | P185 puanı | P249 puanı | P255 puanı | P255 gerekçesi |
|---|---|---|---|---|---|
| 3.248.72/34 | koruma görevleriyle yükümlü olanlara " görevlerini  | 0,890000 | 0,889227 | 0,890000 | P181_PAIRED_ACCEPT |
| 3.248.74/23 | koruma görevleriyle yükümlü olanlara , bu görevleri | 0,876791 | 0,875081 | 0,876791 | P180_BPE |
| 3.351.30/12 | ların sermaye tutma yükümlülüğü daha az olacaktır . | 0,771127 | 0,861315 | 0,771127 | P180_BPE |

P250, P185 ile P248 ve P249’u karşılaştıran ölçümdür. P251–P255 kayıtlarında her konumun seçili anahtarı, rotası ve çıkan ID’leri P185 ile eşleşti. Farklı kabul modellerinin puanları aynı eşiğe tabi varsayılmadı.

## D77 · Sorumluluğun ve yükümlülüğün

[İnceleme](SONUC.md) · 2 konum

**Aynı cümledeki iki tamlayan aynı kök sınırını mı kullanıyor?**

“Yükümlülüğün” için iki adaydan tamlayan yolu seçildi. “Sorumluluğun” için seçilen sorumluluk/NOUN + CASE_GEN. Kaynak sorumlu/NOUN + N_NESS_PLACE + CASE_GEN istiyor.

P260’ta kayıtlı altı “sorumluluğun” adayında kaynak yolu bulunmuyor. Tamlayan eki iki yorumda da var. Farkı seçici hatası saymadık.

Aynı görevdeki sözcüklerin görünür gövdesini ve kök başlangıcını karşılaştır. Sözlükte hazır gövde bulunduğunda türetilmiş karşılığın temsil edilip edilmediğini ayrıca incele.

> Ulusal yazgının sizlere verdiği büyük sorumluluğun ve bir millete karşı tarihsel yükümlülüğün farkında dahi olmadan ...

| Konum | Kaynak yolu | A3 önerisi | Tam aday erişimi | Son işlem |
|---|---|---|---|---|
| 3.257.27/5 | sorumlu/NOUN + N_NESS_PLACE + CASE_GEN | sorumluluk/NOUN + CASE_GEN | yok | CASE_GEN |
| 3.257.27/11 | yüküm/NOUN + WITH + A_NESS + CASE_GEN | yüküm/NOUN + WITH + A_NESS + CASE_GEN | var | CASE_GEN |

### “Yükümlülüğün” için iki aday

| Yol | İç A3 kararı |
|---|---|
| yüküm/NOUN + WITH + A_NESS + CASE_GEN | seçildi |
| yüküm/NOUN + WITH + A_NESS + POSS_2_SING | seçilmedi |

“Yükümlülüğün” biçiminde ekin kaydedilen yüzeyi “lüğ”, aynı ekin “yükümlülüklerimizi” örneğindeki yüzeyi “lük”. “Sorumluluğun” için seçilen adayın kök yüzeyi “sorumluluğ”. Birincide değişen parça yapım eki, ikincide seçilen sözlük gövdesidir.
