# TürkTokenizer P4 — atomik hata haritası ve dilbilgisel kestirmeler

9 Eylül 2026 · İncelenen yapı: **S06E-P4 / HR_0.25** · 293 DEV + 382 CALIB cümlesi · 6.336 noktalama dışı yazıbirim.

**Doğrudan cevap:** Bulgular, sorunun yalnızca tümleçlerde toplandığını göstermiyor. Özne sözcüklerinin yorumu, nesnelerin durum/iyelik ayrımı ve başa bağlama ayrı sorunlar. En dar ve somut açıklardan bazıları ise zamir kişi bilgisinin çıktıda eksikliği, iyelik sayısı seçimi ve çatı zincirinin kaynak şemaya aktarımı.

Bu çalışma mevcut çıktılar üzerinde yeni bir tanıdır. Yeni eğitim, ağırlık değişikliği, aday silme veya varsayılan sürüm değişikliği yapılmadı. TEST açılmadı. Aşağıdaki kestirmeler öneridir; henüz ölçülmüş iyileşme sayılmaz.

**1. Önce hangi doğruluğu konuştuğumuzu ayıralım**

| Ölçüm | Ne denetlendi? | Sonuç |
|---|---|---:|
| Çıktı lemma + tür | Seçilen sözcüksel görünüm eski değerlendirme sözleşmesine uyuyor mu? | 5.270 / 6.336 = %83,18 |
| Lemma + tür + ölçülen ek özellikleri | Aynı seçimin kaynakta belirtilmiş özellikleri de uyuyor mu? | 5.002 / 6.336 = %78,95 |
| İlave özellik hatası | Lemma ve tür doğru olduğu hâlde en az bir özellik yanlış mı? | 268 |
| Bağımlılık bağlantısı | Sözcük doğru başa, doğru ilişki etiketiyle bağlanmış mı? | Aşağıda ayrı ölçüldü |

“Tür” sütunu ham UD etiketinin birebir karşılaştırması değildir. Mevcut `canonical_pos` yordamı VERB/Part için `acl` konumunda ADJ, diğer konumlarda NOUN; Vnoun için NOUN; Conv için ADV bekliyor. AUX için VERB veya AUX kabul ediliyor. Bu eski sözleşme aynen korundu. Ham tür aynı görünmesine rağmen bu dönüşüm nedeniyle uyuşmayan **37** kayıt var. Dolayısıyla her tür uyuşmazlığı otomatik olarak tartışmasız dilbilgisi yanlışı değildir. Kanıt: upstream/common.py (yerel kayıt).

**2. Özne mi, nesne mi, diğer tümleçler mi? — sözcük düzeyinde**

Burada kaynak etiketinde o görevde bulunan sözcüğün analizi sayılıyor. Sözcüğün sistem tarafından gerçekten o role bağlandığı henüz bu tablonun ölçütü değildir. “Tümleç” okul dilbilgisindeki kullanımıyla UD etiketlerine birebir eşit değildir; nesne, `obl` ve zarf/yan cümle görevlerini ayrı gösteriyorum.

| Kaynaktaki görev | Sözcük | Lemma+tür yanlış | Lemma+tür doğru, özellik yanlış | En az bir ölçüt yanlış | Hata oranı |
|---|---:|---:|---:|---:|---:|
| Ad öbeği özne (`nsubj`) | 542 | 86 | 54 | 140 | %25,83 |
| Cümlecik özne (`csubj`) | 9 | 0 | 1 | 1 | %11,11 |
| Nesne (`obj`) | 462 | 53 | 67 | 120 | %25,97 |
| Kaynakta dolaylı nesne (`iobj`) | 44 | 8 | 6 | 14 | %31,82 |
| Diğer ad öbeği tümleçleri (`obl`) | 526 | 57 | 32 | 89 | %16,92 |
| Tamlayan bağlantısındaki sözcük (`nmod:poss`) | 605 | 84 | 23 | 107 | %17,69 |
| Diğer ad tamlayıcıları (`nmod`) | 347 | 43 | 22 | 65 | %18,73 |
| Ana kök/yüklem düğümü (`root`) | 672 | 67 | 14 | 81 | %12,05 |
| Adı niteleyen yan cümle/fiilimsi (`acl`) | 285 | 49 | 8 | 57 | %20,00 |
| Zarf işlevli yan cümle (`advcl`) | 137 | 17 | 4 | 21 | %15,33 |
| Zarf (`advmod`) | 361 | 66 | 0 | 66 | %18,28 |
| Sıfat niteleyici (`amod`) | 419 | 61 | 4 | 65 | %15,51 |
| Edat/durum işaretleyicisi (`case`) | 171 | 23 | 0 | 23 | %13,45 |
| Yardımcı/soru öğesi (`aux`) | 26 | 13 | 0 | 13 | %50,00 |
| Eşgüdümde bağlı öğe (`conj`) | 419 | 75 | 21 | 96 | %22,91 |
| Bağlaç (`cc`) | 143 | 7 | 0 | 7 | %4,90 |
| Birleşik yapı (`compound`) | 429 | 83 | 11 | 94 | %21,91 |
| Düz çok sözcüklü ad yapısı (`flat`) | 135 | 46 | 0 | 46 | %34,07 |
| Sayı niteleyicisi (`nummod`) | 94 | 43 | 0 | 43 | %45,74 |

**Özne–nesne karşılaştırması:** özne sözcüklerinde lemma+tür hatası 86/542; nesnelerde 53/462. Fakat ek özellikleri eklendiğinde toplam hata oranları birbirine yakın: özne 140/542, nesne 120/462. Nesnelerde yalnız özellik hatası 67; öznelerde 54. “Özneleri seçemiyor” veya “hep tümleçlerde kalıyor” ifadeleri bu ayrımları kaybettiriyor.
Az örnekli csubj, aux ve iobj satırları küçük paydalarıyla okunmalı. Bu tablo bütün sözcüklerin yalnız seçili görevlerini gösterir; tüm satırların toplamının 6.336 olması beklenmez.

**3. Gerçek başa bağlama denetimi — ayrı ve kısmi bir ölçüm**

Kaynak baş kimlikleri ham karakter aralıkları üzerinden çıktı tokenlarına taşındı. Yalnız **tek kaynak sözcüğe karşılık gelen ve iki ucu da tam hizalanan** bağlantılar karşılaştırıldı. Çok sözcüklü veya ek-fiil birleştirmeli izdüşümler bu bağlantı ölçümüne zorlanmadı. Alt türlerde `nsubj:pass → nsubj`, `obl:* → obl` yapıldı; `nmod:poss` ayrı korundu. Aynı cümlede aynı bağlantı bir kez sayıldı.
Ölçülen grafik `global_solutions[].relations` içindeki seçilmiş **kısmi ilişki grafiğidir**. Motor tüm UD ilişkilerini üretmeyi taahhüt etmiyor. Aşağıdaki oranlar tam sözdizim çözümleyicisinin LAS/UAS skoru değildir; kısmi grafiğin kaynak bağlantılarla ne kadar örtüştüğünü gösterir.

| İlişki | Kaynakta ölçülebilen | Üretilen | Tam doğru baş+etiket | Üretilenin doğruluğu | Kaynağı yakalama |
|---|---:|---:|---:|---:|---:|
| `nsubj` | 515 | 659 | 126 | %19,12 | %24,47 |
| `obj` | 456 | 215 | 104 | %48,37 | %22,81 |
| `obl` | 513 | 563 | 124 | %22,02 | %24,17 |
| `nmod:poss` | 584 | 139 | 85 | %61,15 | %14,55 |
| `case` | 167 | 74 | 61 | %82,43 | %36,53 |
| `amod` | 390 | 329 | 89 | %27,05 | %22,82 |
| `det` | 215 | 167 | 106 | %63,47 | %49,30 |
| `nummod` | 77 | 46 | 23 | %50,00 | %29,87 |
| `advcl` | 129 | 81 | 27 | %33,33 | %20,93 |
| `compound` | 426 | 350 | 0 | %0,00 | %0,00 |

**Bu düşük oranlarda hem bağlantı eksikliği hem temsil farkı var:**

| Atomik bağlantı bulgusu | Sayı | Yorum |
|---|---:|---|
| Kaynak nsubj, sistemde aynı bağımlıdan hiç bağlantı yok | 252 / 515 | Açık özne desteği çoğu kez seçilmiş grafiğe girmemiş. |
| Kaynak obj, doğru başa nsubj etiketi verilmiş | 57 | Somut nesne–özne etiketi karışması; sadece baş seçimi değildir. |
| Kaynak obl, etiket doğru fakat baş yanlış | 118 | Tümlecin hangi yükleme bağlanacağı önemli sorun. |
| Kaynak nmod:poss, doğru başa compound etiketi verilmiş | 136 | Önce kaynak/model ilişki politikası incelenmeli; her vaka yanlış anlam ilişkisi değildir. |
| Kaynak acl, doğru başa amod etiketi verilmiş | 81 | Fiilimsi–sıfat temsili ile ilişki etiketi bağlantılı. |
| Kaynak compound, aynı iki uç ters yönde bağlanmış | 141 / 426 | Baş yönü farkı var; bunların 28’inde iki tarafta etiket de compound. |
| Kaynak iobj, doğru başa obl etiketi verilmiş | 15 / 43 | Etiket eşleme ihtiyacı; puan artırmadan önce sözleşme kontrolü. |

Bu tanıda nsubj/obj/obl dışındaki ilişki etiketleri de görünür tutuldu; örneğin incelenen seçilmiş grafiklerde conj ve ccomp bağlantısı yok. Kaynakta bir etiketin bulunması, mevcut planlayıcının o etiketi desteklediği anlamına gelmiyor. Bu açıklar ayrı grafik/şema geliştirmesi gerektirir.

| Kaçan ilişki | Toplam kaçan | İki uçta lemma+tür zaten doğru | Kaynak baş seçilmiş yüklem planı değil | Aynı blokta olup kaynak baş planlanmamış |
|---|---:|---:|---:|---:|
| `nsubj` | 389 | 279 | 258 | 245 |
| `obj` | 352 | 274 | 208 | 205 |
| `obl` | 389 | 298 | 267 | 262 |

Bu sütunlar örtüşür; toplanmaz. İki ucun lemma+türünün doğru olması bütün ek özelliklerinin doğru olduğu anlamına gelmez. “Baş planlanmamış” gözlemi, o planın hiç üretilemediğini mi yoksa puan/budama yüzünden seçilmediğini mi tek başına ayırmaz.

**4. Yalın nesneye özel açık**

| Kaynak obj durum eki | Bağlantı | Tam doğru obj bağlantısı | Yakalama |
|---|---:|---:|---:|
| `Nom` | 152 | 4 | %2,63 |
| `Acc` | 222 | 100 | %45,05 |
| `Dat` | 39 | 0 | %0,00 |
| `Gen` | 5 | 0 | %0,00 |
| `Abl` | 7 | 0 | %0,00 |
| `Ins` | 8 | 0 | %0,00 |
| `Loc` | 3 | 0 | %0,00 |
| `Equ` | 1 | 0 | %0,00 |
| `UNANNOTATED` | 19 | 0 | %0,00 |

Özellikle yalın nesnelerde **152 bağlantının yalnız 4’ü** yakalanıyor; belirtme ekli nesnelerde **222 bağlantının 100’ü**. Genel fiil şablonunun obj rolü yalnız Acc kabul ediyor. Yalın nesneye izin veren çerçevelerde ayrıca üç tokenlık yakınlık sınırı var. Bu iki kod kısıtı gerçek; ancak 148 kaçan yalın nesnenin tamamının tek bu kısıtlardan kaynaklandığı henüz müdahale deneyiyle kanıtlanmadı.
Bu IMST sürümünün obj etiketlerinde Dat/Gen/Ins gibi durumlar da var. Güncel UD Türkçe rehberiyle aynı politikayı otomatik varsaymamalıyız. Yalın ve belirtme ekli nesne ayrımı [UD Türkçe obj](https://universaldependencies.org/tr/dep/obj.html) ve [Case](https://universaldependencies.org/tr/feat/Case.html) ile desteklenir; kaynak politika farkları ayrı eşlenmelidir.

**5. 1.066 lemma+tür uyuşmazlığının atomik ve çakışmasız ayrımı**

| Grup | Sözcük | Müdahale alanı |
|---|---:|---|
| Lemma doğru, değerlendirme türü yanlış | 538 | Tür/görev seçimi, fiilimsi şeması ve çıktı başlığı |
| Tür doğru, lemma yanlış | 92 | Kök/gövde/türetim sınırı veya alternatif lemma |
| Lemma ve tür birlikte yanlış | 93 | Aday seçimi ile temsil birlikte |
| Referans var, hizalama var, analiz yok | 190 | Sözlük, ek yolu, yazım veya lisans/metadata incelemesi |
| Referans tek sözcüğe indirgenememiş | 135 | Çok sözcüklü kaynak izdüşümü; dilbilgisi hatası ilan edilmez |
| Referans var, tam yüzey aralığı hizalanmamış | 18 | Bölümleme/hizalama |
| **Toplam** | **1.066** | |

Bu 1.066’ya, lemma+türü doğru olup özellikleri yanlış olan **268** sözcük ayrıca eklenir: ölçülen geniş sözleşmede toplam 1.334 uyuşmazlık. Bütün hizalı sözcüklerde 196 analizsiz token var; bunların 6’sı zaten referans çözümsüz grubunda olduğu için yukarıda tekrar sayılmadı. Toplam 19 hizalanmamış tokenın 1’i de aynı şekilde referans grubunda.

| En sık kanonik tür karşıtları | Sayı |
|---|---:|
| NOUN → ADJ | 103 |
| ADJ → NOUN | 98 |
| PROPN → NOUN | 41 |
| ADJ → VERB | 31 |
| ADV → NOUN | 29 |
| ADJ → PROPN | 29 |
| NOUN → VERB | 22 |
| VERB → NOUN | 20 |
| NUM → DET | 20 |
| ADJ → ADV | 18 |
| NOUN → PROPN | 17 |
| ADP → ADV | 15 |
| ADV → ADJ | 15 |
| AUX/VERB → NOUN | 13 |
| VERB → ADJ | 12 |
| PRON → NOUN | 10 |

Ok yönü kaynakta beklenen türden seçilen çıktı türüne doğrudur. Tür karşıtları lemma da yanlış olan vakaları içerir. NOUN↔ADJ yönlerinde toplam **201** uyuşmazlık var; bu sayı yalnız türü yanlış olan 538 sözcükle aynı grup değildir. Karşıtlar gözlenen çıktı farklarıdır; tek bir kuralın düzeltebileceği kesin vaka sayısı değildir.

**6. Ek özellikleri: daha küçük, uygulanabilir hedefler**

Aşağıdaki ana hedef sütunu **lemma ve tür zaten doğruyken** görülen özellik hatalarını sayar. Bir sözcükte birden çok özellik yanlış olabildiğinden sütunlar toplanmaz. “Tam doğru alternatif var” seçilmiş başlığın onu yayımladığı anlamına gelmez; bütün aday/görünümlerde arandı. Kaynakta belirtilmeyen özellik eksiklikleri hata sayılmadı. Mevcut ölçüm zaman (Tense), görünüş (Aspect), kip (Mood) gibi diğer alanları denetlemiyor; %78,95 bütün eklerin veya bütün anlamın doğruluğu değildir.

| Özellik | Kaynakta belirtilmiş ve seçimi olan sözcük | Tüm özellik uyuşmazlığı | Lemma+tür doğruyken | Yalnız bu özellik yanlış | Bu grupta tam doğru alternatif var |
|---|---:|---:|---:|---:|---:|
| Durum eki (`Case`) | 3327 | 108 | 78 | 55 | 75 |
| Kişi (`Person`) | 3808 | 97 | 58 | 49 | 1 |
| Sözcüğün sayısı (`Number`) | 3808 | 45 | 32 | 3 | 21 |
| İyelik kişisi (`Person[psor]`) | 1226 | 75 | 60 | 19 | 35 |
| İyelik sahibinin sayısı (`Number[psor]`) | 1226 | 132 | 115 | 53 | 96 |
| Fiil/fiilimsi biçimi (`VerbForm`) | 775 | 50 | 2 | 0 | 2 |
| Çatı (`Voice`) | 311 | 45 | 13 | 12 | 0 |
| Olumluluk/olumsuzluk (`Polarity`) | 1457 | 52 | 5 | 4 | 0 |
| Açık ek-fiil (`ExplicitCopula`) | 50 | 7 | 2 | 0 | 2 |

| Dar kanıt | Bulgu | Ne anlama geliyor? |
|---|---|---|
| Zamir kişi alanı | 58/58 zamir; 58’inde seçilen görünümde Person yok. 49’u ben/sen/biz/siz ailesindeki basit kişisel zamir. | Ölçüm eksik Person alanını 3 sayıyor. Önce sözlüksel kişi bilgisinin aktarımı incelenmeli. Sadece 23’ü özne konumunda; bu grup özne bağlama hatasıyla eşitlenemez. |
| Çatı zinciri | 13/13 kayıtta kaynak CauPass; iç analiz Voice=Pass ve VoiceChain=Cau,Pass taşıyor. | Ettirgen+edilgen bilgi zincirde mevcut. Dış şema izdüşümü ile istemde kullanılan çatı ayrı doğrulanmalı. |
| Olumluluk | 5/5 kayıtta kaynak Pos; iç analizde Polarity alanı yok. | Türemiş fiil/fiilimside özellik aktarımı için dar hedef. |
| Durum eki | 78 özellik hatasının 75’inde tam doğru alternatif mevcut. | Aday puanı, iyelik/durum ayrımı ve başa bağlı destek araştırılabilir. |
| İyelik sayısı | 115 hatanın 96’sında tam doğru alternatif mevcut. | Aynı yüzeyin sahip sayısı ile sözcük sayısını karıştırması öncelikli puanlama hedefi. |

Kişi alanı ile iyelik kişisi farklıdır. `Number` ile `Number[psor]` da ayrı değişkenlerdir. Kişi işareti soru biçiminde taşınabilir; üçüncü çoğul uyumu her bağlamda katı eşitlik değildir. Kaynaklar: [UD Person](https://universaldependencies.org/tr/feat/Person.html), [UD Number](https://universaldependencies.org/tr/feat/Number.html).

**7. Önceki 435 / 94 / 537 ayrımının daha kesin anlamı**

| Katman | Sayı | Bu tanının eklediği bilgi |
|---|---:|---|
| Başka aday seçilerek doğru çıktıya ulaşılabilir | 435 | Burada aday sıralaması ve ilişki desteği anlamlı hedef. Her vaka yalnız ek uyumuyla çözülmeyebilir. |
| Doğru görünüm var, başlık her adayda engelliyor | 94 | Eski başlığa göre 20 görünüm erişilebilir oldu, 59’u erişilemez oldu; 35 eski engel kaldı. Başlık koruma hedefi gerekli. |
| Eşleşen görünüm yok veya kaynak çözümsüz | 537 | 190 analizsiz + 153 lemma var/tür karşılığı yok + 41 lemma karşılığı yok + 135 referans + 18 hizalama. |

Sıralama ve başlık sabit adaylar üzerinde farklı işler yapar. Başlıkta doğru görünüm hiçbir adaydan yayımlanamıyorsa yalnız aday sıralamasını değiştirmek yetmez. Analizsiz 190 kaydın nedenleri bu turda yeniden ses/yazım problarıyla ayrılmadı; FISTIKÇI ŞAHAP kaynaklı kesin hata sayısı çıkarılmış değildir.

**8. Koddaki dar kısıtlar ile ölçüm kanıtı**

| Kod davranışı | Ölçülen eşlik eden bulgu | Kanıt gücü / sınırlama |
|---|---|---|
| Genel fiil çerçevesinde obj yalnız Acc | Yalın obj 4/152; Acc obj 100/222 | Kısıt kodda kesin. Net düzeltme etkisi için aynı koşullu deney gerekir. |
| Yalın nesnede mesafe >3 ise öneri yok | 152 yalın obj bağlantısının 14’ünde token mesafesi >3 | Plan sınırı öbek içindeki en yakın tokenla hesaplanır; 14’ü doğrudan bu filtreye atfetmiyoruz. |
| Temel yüklem adayları sonlu fiil, belirli konumdaki zarf-fiil ve ad yüklemi sezgisinden geliyor | Kaçan özne/nesne/obl bağlantılarında kaynak baş sıkça seçilmiş plan değil | Fiilimsi/yan cümle yüklem kapsamı ayrıca ölçülmeli; hiç önerilmedi ve budandı ayrımı bu turda yok. |
| Kişi uyumunda ek kontrol yalnız zamir öznelere uygulanıyor; belirsiz kapsamda erteleniyor | Sözcük kişi alanı 58 zamirde eksik; bağlantı hataları ayrıca var | Öznelerin hepsine uygulanmış bir kişi doğrulaması varsayılamaz. |
| Virgül, eşgüdüm veya PART olasılığı kapsamı belirsiz saydırabiliyor | Soru ve eşgüdüm yapıları için genel kural katkısı sınırlı | Bu koşulun tüm hata sayısı ayrıca sayılmadı; kesin neden olarak sunulmuyor. |
| İstem kaynağı sınırlı; bilinmeyenlerde genel şablon | Seçilen 1.069 planın 978’i genel: %91,49 | Ad yüklemlerindeki genel planlar da bu sayıya dahil; hepsi eksik fiil sözlüğü değildir. |
| İlişki araması beam/öbek/birleşim sınırlarıyla kısmi | 907 bloğun dış plan araması tam değil; hizalı 6.317 sözcükte morfolojik arama eksikliği 0 | Morfolojik aday araması ile ilişki planı araması ayrı. `search_complete` bütün dilbilgisini kapsadığını kanıtlamaz. |

Kod kanıtları: upstream/base/src/r5/relations.py (yerel kayıt), planner_s06e_r3.py (yerel kayıt), agreement_s06e_r3.py (yerel kayıt), upstream/base/src/r5/valency.py (yerel kayıt), upstream/base/src/r5/global_context.py (yerel kayıt).

**9. Kısayolları hangi katmana uyarlayalım?**

Aşağıdaki adlar bu rapor için önerilmiş hatırlatma etiketleridir; yerleşik dilbilgisi kuralları veya eğitilmiş modeller değildir. Her kısayol gözlenebilir koşul, kapsam, aday kimliği ve karşı örnekle tanımlanmalı. Ses/morfotaktik lisans koşullarıyla bağlamsal tercih koşullarının sertliği aynı olmamalı.

| Kısayol / öneri | Atomik hedef | Motorun soracağı soru | Uygulama ve sınır |
|---|---|---|---|
| **KİM / KİMİN** | 58 kişi, 60 iyelik kişisi uyuşmazlığı | Bu adayın gönderim kişisi kim; sahibi kim? | Person ve Person[psor] ayrı alanlar. Önce seçilen gerçek PRON okumasından sözlüksel kişi aktarımı; yüzeyde “ben” geçiyor diye isim okumasına kişi verilmez. |
| **SAYI / SAHİP SAYISI** | 32 Number, 115 Number[psor] uyuşmazlığı | Birden çok olan nesne mi, sahip mi, ikisi mi? | İyelik öbeği ve sayı belirleyicisi birlikte puanlanır. Belirsiz -ları/-leri tek yoruma zorlanmaz. |
| **EK–BAŞ–KAPSAM (EBK)** | 78 Case hatası; nesne/obl baş seçimi | Hangi durum eki, hangi fiil/edat başı, hangi cümlecik? | Case tek başına rol değildir. Fiil anlamı/çatı ve öbek sınırıyla puan verir; evrensel aday silme uygulanmaz. |
| **Kapsamlı YÖNT (K-YÖNT)** | Baş planı seçilmeyen özne/nesne/tümleçler | Önce cümlecikler; sonra her birinde yüklem adayları ve bağlı roller neler? | Yüklemi erken tek seçime kilitlemez. Birkaç aday tutar; özne/nesne/tümleç açıkça yazılmamış olabilir. |
| **YALIN DA NESNE OLABİLİR** | Nom obj 4/152 | Bu yalın ad özne mi, belirtisiz nesne mi? | Fiil istemi ve yakınlık destekler. Nom→özne sabit eşlemesi yapılmaz; uzaklık sert kural yerine sınanmış puan özelliği olabilir. |
| **KÖK–GÖVDE–GÖREV (KGG)** | 185 lemma içeren hata; NOUN↔ADJ ve başlık engelleri | Başlangıç kökü ne, son türetim sınırı nerede, cümlede görevi ne? | Kök kimliği korunur; lemma ve çıktı türü ayrı seçilir. Doğru görünüm erişilebilirliği başlık eğitiminde koruma ölçütü olur. |
| **ÇATIYI ZİNCİRDEN OKU** | 13 CauPass/Pass uyuşmazlığı | Son çatı etiketi mi, bütün türetim zinciri mi gerekli? | VoiceChain kaynak şemaya izlenebilir aktarılır. İstem çerçevesi için zincirin etkisi ayrıca ele alınır; her Cau+Pass aynı rol düzeni sayılmaz. |
| **Mİ: BİÇİM + GÖREV** | AUX/VERB→NOUN 13 tür karşıtı; bilinen soru/nota örneği | Soru/pekiştirme parçacığı mı, nota adı mı; kişi nerede taşınıyor? | Yakın yüklem, yineleme ve öbek kapsamı puanlanır. Soru işareti zorunlu değildir; her “mi” soru sayılmaz. |
| **BAŞ AYNI MI, ETİKET AYNI MI?** | nmod:poss→compound 136; acl→amod 81 | İlişki başı doğru ama kaynak etiket politikası farklı mı? | Puan eğitimi öncesinde açık ilişki şeması belirlenir. Sonuç görmek için test etiketleri keyfî çevrilmez. |
| **FISTIKÇI ŞAHAP** | Ses koşulu; bu turda hata adedi ayrılmadı | Kökün son sesi ötümsüz mü; bu ekin uyuma giren biçimi hangisi? | Aday üretiminde lisanslı d/t, c/ç vb. seçimi. Özne/nesne seçimini doğrudan çözmez; telaffuz istisnaları korunur. |
| **Y–Ş–S–N, EKİYLE BİRLİKTE** | Yardımcı ses/ek sınırı; bu turda hata adedi ayrılmadı | Bu harf köke mi ait, ek biçiminin lisanslı parçası mı? | Ekin kimliği ve önceki ek durumu belirler. Yüzeydeki her y/ş/s/n silinmez; dört harften serbest seçim yapılmaz. |

FISTIKÇI ŞAHAP ötümsüz ünsüz kümesini hatırlatır; ekin uyum davranışı kayıtlı olmalıdır. Y–Ş–S–N için de ek sınırı ve işlevi belirleyicidir. Kaynaklar: [TDK ünsüz uyumu](https://tdk.gov.tr/icerik/yazim-kurallari/unsuz-uyumu/), [TDK ünsüzlerin nitelikleri](https://tdk.gov.tr/icerik/yazim-kurallari/unsuzlerin-nitelikleri/), [MEB ses olayları](https://img.eba.gov.tr/958/18f/933/8a8/ab2/1b4/818/bc7/190/8a0/819/062/8e0/676/001/95818f9338a8ab21b4818bc71908a08190628e0676001.pdf?name=SES+OLAYLARI.pdf).
Bağlam kısayollarının adaylara ayrı katkılar vermesi, Türkçe için oylayan kısıtlarla belirsizlik giderme çalışmalarına benzer bir tasarım tercihidir. Bu bağlantı mühendislik önerisidir; makalenin başarımı projeye aktarılmış sayılmaz. [Oflazer ve Tür, 1997](https://aclanthology.org/P97-1029.pdf).

**10. Her kısayola karşı örnek eşlik etmeli**

Aşağıdaki cümleler açıklama için bu raporda hazırlanmıştır; veri havuzundan alınmış kanıt satırları veya yeni çalıştırılmış test sonuçları değildir.

| Paket | Destekleyen kullanım | Aşırı genellemeyi engelleyen karşı kullanım |
|---|---|---|
| KİM / KİMİN | “Sen geldin.” — kişi 2 | “Senin geldiğini biliyorum.” — yan cümle kişisini ana yükleme bağlama |
| SAYI / SAHİP SAYISI | “Onların evi.” — sahip çoğul, ev tekil | “Onun evleri.” — sahip tekil, evler çoğul |
| EBK | “Sana güveniyorum.” — yönelme istemi | “Saat üçte geldim.” — bulunma biçimi zaman bildiriyor |
| Yalın nesne | “Çocuk kitap okuyor.” — kitap yalın nesne | “Kitap düştü.” — kitap özne |
| K-YÖNT / çatı | “Çocuk kapıyı açtı.” | “Kapı açıldı.” — özne ile yapan kişi aynı olmak zorunda değil |
| Mİ | “Sen geldin mi?” / “Güzel mi güzel.” | “Mi notasını çaldı.” |
| Ek–edat ayrımı | “Okula doğru yürüdü.” | “Doğru cevabı buldu.” |
| Y–Ş–S–N | “iki-ş-er”, “araba-s-ı”, “araba-y-a”, “ev-i-n-de” | “beş-er” içindeki ş kökün parçası; “senin ev-in-de” içindeki n iyelik ekinin parçası |
| Ses uyumu | “kitap-ta”, “ev-de” | Özel ad/kısaltmada yazılı son harf telaffuzun son sesi olmayabilir |

Özne, ad veya sıfat yüklemlerinde de bulunur; edilgen yapıda “kim yaptı?” sorusunun cevabıyla aynı olmak zorunda değildir. Edat/tümleç biçimi ile anlamsal rol de ayrı tutulmalı. Kaynaklar: [UD nsubj](https://universaldependencies.org/tr/dep/nsubj.html), [UD obl](https://universaldependencies.org/tr/dep/obl.html), [UD nmod:poss](https://universaldependencies.org/tr/dep/nmod-poss.html).

**11. Önerilen geliştirme sırası**

| Sıra | Dar çalışma | Başarı koşulu |
|---|---|---|
| 1 | Zamir Person aktarımı, VoiceChain→kaynak çatı karşılığı ve olumlu türetimde Polarity | Gerçekten içerilen bilgiyi aktarsın; kök/ek adayları ve lemma+tür kararları bozulmasın. |
| 2 | Kaynak/model tür ve ilişki şemasını açıklaştırma | Part/Vnoun/Conv ve compound/nmod:poss/iobj ayrımlarının sözleşmesi önceden belirlenmiş olsun. |
| 3 | İyelik sayısı ve Case karşıtlarını ayrı puanlama | Geniş TRAIN tekrarlarıyla çalışsın; aynı DEV koşullarında düzeltme ve yeni hata ayrı sayılsın. |
| 4 | Yalın nesne, fiilimsi baş ve K-YÖNT plan önerileri | Doğru plan hiç üretilmedi / budandı / düşük puanla kaybetti ayrımı yeni dökümde ayrı kaydedilsin. |
| 5 | Başlıkta doğru görünüm erişilebilirliğini koruma | Yalnız top-1 artışı yetmesin; 59 yeni engel benzeri gerilemeler ayrı koruma koşulu olsun. |
| 6 | A2 güven eşikleri ve sürüm adayı | Son puanlayıcıdan sonra kalibre edilsin; kabul doğruluğu, kapsam ve bağımsız test sonucu ayrı tutulsun. |

Bu öncelik, kanıtı dar ve açıklanabilir alanlardan başlama önerisidir. DEV/CALIB’de gördüğümüz cümleleri doğrudan eğitim örneğine çevirmeden, kurallar için TRAIN veya yeni yazılmış karşıt örnekler kullanılmalı. 58+13+5 ya da 115+78 gibi sayılar toplanıp garantili kazanım ilan edilmez; gruplar örtüşür ve bazıları kaynak temsilidir.

**12. Kanıt ve tekrar üretim**

- results_atomic_p4/summary.json (yerel kayıt) — tüm toplu sayımlar.
- results_atomic_p4/refinement.json (yerel kayıt) — kişi/çatı alanı, tür dönüşümü, baş yönü ve nesne durum ayrımları.
- training_controls/atomic_p4/audit.py (yerel kayıt) ve training_controls/atomic_p4/refine.py (yerel kayıt) — salt tanı betikleri.
- training_controls/atomic_p4/test_audit.py (yerel kayıt) — özellik varsayımları ve baş/etiket ayrımı için dört geçen kontrol.
- results_atomic_p4/evidence-receipt.json (yerel kayıt) — özel satır dökümlerinin konumu ve bütünlük doğrulaması.

Kaynak cümle içeren sözcük/bağlantı kanıtları V sürücüsündeki özel tanı klasöründe tutuldu. Bu Markdown yalnız toplu sayımlar ve yeni yazılmış açıklama örnekleri içerir. Mevcut P2/P3/P4 kaynakları, modelleri, referansları ve önceki değerlendirme kayıtları değişmedi. Yeni GitHub yayını bu tanı görevinin parçası olarak yapılmadı.
