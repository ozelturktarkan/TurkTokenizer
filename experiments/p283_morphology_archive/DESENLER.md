# P283 · Morfolojik desen kartları

[İnceleme](SONUC.md) · [Özet](SONUC.md) · [Aşama dizini](KAYNAKLAR.md) · [Kart verisi](desenler.json)

Bu 15 kart geçmiş kayıtların ajan yorumudur. Her kartta amaç, hangi bilginin bir kararı desteklediğini ve hangi durumda o kararın açık kalacağını göstermektir. Hiçbiri kendiliğinden eğitim etiketi veya üretim kuralı oluşturmaz. Adresin son sayısı kaynak cümlede sıfırdan başlayan sözcük sırasıdır.

## D01 · Sözcük türü ve görev

A3 · P147 (yerel kayıt) · [P148](../../experiments/p148_selector/SONUC.md) · P149 (yerel kayıt)

**“Bu” bir adı mı belirliyor, kendi başına mı gönderimde bulunuyor?**

“Olay bu” okumasında “bu”dan sonra belirlenen bir ad gelmiyor. P148, açık son noktalama ve mevcut DET/PRON çiftinde dar bir puan müdahalesi denedi.

Başta, tırnakta veya ad önünde aynı kararı verme. P148’in beş seçici hatası adayı yirmi inceleme içinden ayrıldı. Beşi de doğrulanmış etiket sayılmıyor.

**Yeni sözcükte kontrol** — Ardından ad gelip gelmediğini aynı yazılışın farklı görevlerinde karşılaştır.

Örnek konumlar · bu `3.7.6/5`

## D02 · İyelik ve belirtme

A3 · [P169](../../experiments/p169_poss_acc_evidence/SONUC.md) · [P183](../../experiments/p183_review/SONUC.md)

**Aynı “kitabı” biçimi nesne mi, aitlik bildiren özne mi?**

“Bir kitabı bugün yayınlayamıyoruz” örneğinde kitap doğrudan nesne. “Bir kitabı yayımlandı” örneğinde edilgen yüklem ve metindeki sahiplik ilişkisi iyeliği destekliyor.

P183’te 278 ayrı konumun 87’sinde referans şüpheli, 31’inde tam yol açık. Bu dağılım bütün DEV’in hata oranı değildir.

**Yeni sözcükte kontrol** — Yeni kökte yüklemin çatısını, nesne bağını ve tamlayanı ayrı kontrol et. Yalnız sözcük sonuna dayanma.

Örnek konumlar · kitabı `3.137.72/16` · kitabı `3.144.72/18` · mesajı `3.7.37/8` · rolü `3.86.10/15`

## D03 · Çoğul ve tamlama

A2 · [P183](../../experiments/p183_review/SONUC.md) · [P184](../../experiments/p184_compound_gate/SONUC.md) · [P185](../../experiments/p185_plural_owner/SONUC.md) · [P250](../../experiments/p250_regression/SONUC.md)

**Seçilmiş iyelik yolu gerçekten yayımlandı mı?**

“Cüzdanı”, “komutanları” ve “bayrakları” P185’te doğru kabul edildi. P250 eşlemesinde aynı anahtar P249’da BPE’ye dönmüş.

Üçünde de yol aynı kaldı. P185’in “cüzdanları” için önceki uyuşmaz kabulü BPE’ye çevirmesi de ayrı tutulmalı. BPE’ye dönüş doğru morfolojik çözüm üretmiyor.

**Yeni sözcükte kontrol** — Eski kazanımları koruma kümesinde tut. A3 seçimi, A2 kararı ve fiziksel ID listesini ayrı karşılaştır.

Örnek konumlar · cüzdanı `3.194.58/5` · komutanları `3.248.10/5` · bayrakları `3.248.18/13`

## D04 · Kişi adı ve tanıklar

A2 · [P206](../../experiments/p206_person_reading/SONUC.md) · [P214](../../experiments/p214_given_transfer/SONUC.md) · [P221](../../experiments/p221_surname_reference/SONUC.md)

**Ad tanığı başka bir belgeye taşınabiliyor mu?**

P221’de kişi bağıyla 76 doğru fiziksel yolun dokuzunda ek kabul görüldü.

Hedef belge ve eşleşen cümleler tanıklardan çıkarıldığında ek kabul 0/76. Aynı metin kendi kanıtını sağlamamalı.

**Yeni sözcükte kontrol** — Yeni bir soyadını değerlendirirken aynı belgeyi ve eşleşen cümleyi dışarıda tut.

Bu kart sonuç raporlarına dayanıyor. Tek tek konumları henüz arama dizinine aktarılmadı.

## D05 · Sözlükselleşmiş ad ve eylem

TRAIN · [P225](../../experiments/p225_blind_paths/SONUC.md) · [P226](../../experiments/p226_campaign_labels/SONUC.md) · [P228](../../experiments/p228_draw_money/SONUC.md)

**“Çekiliş” etkinlik adı mı, fiilden kurulmuş bir yol mu?**

P226’da aynı kampanya belgesindeki üç konumda çek fiilinden gelen yol çekiliş adına çevrildi. Üç eğitim örneğinde yeni hedefe uyum var.

P225’in hedefi P226’da BPE kaldı. P228’de de bir hedefte A3 doğru yolu seçti, A2 kabul etmedi. Eğitimdeki üç uyum aktarım kanıtı sağlamıyor.

**Yeni sözcükte kontrol** — Etkinlik bağlamını farklı belge ve çekimlerde ara. Kök tercihinin ve kabulün etkisini ayır.

Örnek konumlar · çekilişe `3.42.5/15` · çekilişte `3.42.6/7` · çekiliş `3.42.22/8`

## D06 · Geniş zaman ikilemesi

TRAIN · [P239](../../experiments/p239_aorist_labels/SONUC.md) · [P240](../../experiments/p240_aorist_witnesses/SONUC.md) · [P241](../../experiments/p241_right_aorist/SONUC.md) · [P243](../../experiments/p243_dative_witnesses/SONUC.md)

**“Yer yemez”, “çıkar çıkmaz” ve “döner dönmez” nasıl ayrılıyor?**

Aynı fiilin olumlu ve olumsuz geniş zaman biçimleri yan yana gelince ilk sözcüğün fiil yolu destekleniyor. P239’daki beş değişiklik P240’ta yeniden kullanılmış.

P240’ta “döner dönmez” morfolojik kabule geçti, “yer yemez” BPE kaldı. P241’de sağ fiil kanıtı da “yer yemez”i kabul ettirmedi.

**Yeni sözcükte kontrol** — Tek bir eşleşmeye bağlanma. Sağ fiili, özne ve nesne görevlerini, ilk sözcükteki isim adayını ayrı denetle.

Örnek konumlar · yer `1.3.306/6` · çıkar `1.11.200/2` · döner `1.15.538/5` · çıkar `1.15.627/24` · Gelir `3.102.74/0`

## D07 · İkileme dışında fiil tanığı

TRAIN · [P239](../../experiments/p239_aorist_labels/SONUC.md) · [P240](../../experiments/p240_aorist_witnesses/SONUC.md)

**“Yer” tek başına fiil olabilir mi?**

P240’ın üç yeni konumunda yeme eylemi bağlamı var. Örneğin “yemeğini yer”de nesne, fiil yolunu destekliyor.

Üç kayıt aynı sözcüğün yeni eğitim bağlamları. Bunlar beş ikilemeye üç yeni ikileme eklemiyor. Her biri için ayrı kabul ölçümü bulunmuyor.

**Yeni sözcükte kontrol** — Sözcük ezberini sınamak için isim işlevindeki “yer” karşılıklarını ve farklı fiilleri koru.

Örnek konumlar · yer `1.5.49/7` · yer `1.8.328/10` · yer `1.14.298/17`

## D08 · Komşu sözcük ve genel gerileme

A2/A3 · [P246](../../experiments/p246_vocal_witnesses/SONUC.md) · [P249](../../experiments/p249_vocal_noun/SONUC.md) · [P250](../../experiments/p250_regression/SONUC.md) · [P251](../../experiments/p251_scoped_pairs/SONUC.md)

**Dar bir kalıptaki başarı neye mal oluyor?**

P249’da “geri vokal yap…” bağlamında 16 isim kabulünün 14’ü kaynakla uyumlu. P250’de P185 ile P249 karşılaştırılırken 194 yeni doğru kabul ve 436 doğru kabul kaybı görüldü.

İki kaynak uyuşmazlığı var. Toplam doğru kabul farkı −242, uyuşmazlık farkı +27. Tüm farkı yalnız “vokal”e bağlamak mümkün değil.

**Yeni sözcükte kontrol** — Hedef örnekleri ve hedef dışı kayıpları birlikte izle. Yeni 53 uyuşmazlığın 20’sinde referans yolunun A1’de bulunmadığını ayır.

Bu kart sonuç raporlarına dayanıyor. Tek tek konumları henüz arama dizinine aktarılmadı.

## D09 · “Çok” ve kapsam

A3 · [P255](../../experiments/p255_cok_right_pos/SONUC.md) · [P256](../../experiments/p256_cok_review/SONUC.md) · [P257](../../experiments/p257_cok_plural/SONUC.md) · [P258](../../experiments/p258_cok_inner_review/SONUC.md)

**“Çok” sayıyı mı, dereceyi mi, karşılaştırmayı mı bildiriyor?**

P256 ajan okumasında “çok yüzyıllar önce” miktarı, “çok radikalleştirici bir güç” dereceyi, “yönlerinden çok” karşılaştırmayı destekliyor.

Sağ komşu üzerinde anlaşılması üç konumdaki işlevi tek başına çözmedi. Kaynak uyuşmazlıkları ölçümde korunuyor.

**Yeni sözcükte kontrol** — Komşunun türü yanında bütün öbeğin kapsamına ve karşılaştırmanın iki tarafına bak.

Bu kart sonuç raporlarına dayanıyor. Tek tek konumları henüz arama dizinine aktarılmadı.

## D10 · Görülmeyen biçim ve kök sınırı

A1 · [P259](../../experiments/p259_unseen_forms/SONUC.md) · [P260](../../experiments/p260_missing_paths/SONUC.md) · [P261](../../experiments/p261_root_boundary/SONUC.md) · [P262](../../experiments/p262_converb_review/SONUC.md)

**Doğru kök ve önceki ekler adaylar arasında mı?**

“Yarışmalarda” için yarışma adı ile yarış + ma farklı kök sınırları veriyor. “Yarışmadan” da etkinlik adına bağlanabiliyor. “Yatırmadan” örneğinde çatının sınırı ayrıca önemli.

P260’taki 767 eksik yoldan 392’sinde aday yok, 375’inde başka yollar var. Bunlar doğrudan yeni sözlük maddesi veya A3 hatası sayılmıyor.

**Yeni sözcükte kontrol** — Ön sözlük için bilinmeyen kökü, eksik ek yolunu ve alternatif temsili ayrı sınıflandır.

Örnek konumlar · yarışmalarda `3.189.10/1` · yarışmadan `3.131.114/13` · yatırmadan `3.158.12/14`

## D11 · Zarf-fiilden sonra yönelme

A1 · [P260](../../experiments/p260_missing_paths/SONUC.md) · [P262](../../experiments/p262_converb_review/SONUC.md)

**Kök mevcutken ek zincirinin devamı üretilebiliyor mu?**

İki “getirinceye” ve bir “sararıncaya” konumunda kökten sonraki zarf-fiil ve yönelme zincirinin tamamı üretilmiyor.

Üçü P260’ın içinde. Kökün sözlüğe yeniden yazılması çözüm olarak gösterilemez. P262 bir kural incelemesi, canlı iz kaydı yok.

**Yeni sözcükte kontrol** — Daha sonraki ayrı bir mimari çalışmada kök erişimini ve ek geçişini ayrı test et. Donmuş motoru değiştirme.

Örnek konumlar · getirinceye `1.18.31/7` · getirinceye `3.308.18/3` · sararıncaya `3.363.14/16`

## D12 · Atlanan işlem ve zaman sınırı

ETİKET · [P267](../../experiments/p267_madan_label_draft/SONUC.md) · [P274](../../experiments/p274_madan_intent_awareness/SONUC.md) · [P278](../../experiments/p278_madan_guide/SONUC.md) · [P279](../../experiments/p279_madan_once/SONUC.md)

**Eylem atlanıyor mu, sonraya mı bırakılıyor?**

“Kaydetmeden kapatmak” atlamayı, “kaydetmeden önce” işlemlerin sırasını destekliyor. “İsteyerek veya istemeden” ile “sertifikayı istemeden önce” farklı okumalara örnek.

Zamanı anlamak tek başına VN_MA + CASE_ABL ile CONV_MADAN arasında tam anahtarı belirlemiyor. P279’un 10 zaman kararı açık.

**Yeni sözcükte kontrol** — İşlevi, eylemin gerçekleşmesini ve tam yolu ayrı kaydet. Aynı tabanın iki adayını kontrol et.

Örnek konumlar · kaydetmeden `2.1.1921/2` · kaydetmeden `2.1.4977/4` · yüklemeden `2.1.2067/5` · yüklemeden `2.1.4581/3` · istemeden `2.1.3614/19` · istemeden `2.1.6418/10`

## D13 · Yerel yüklem ve kapsam

ETİKET · [P267](../../experiments/p267_madan_label_draft/SONUC.md) · [P271](../../experiments/p271_cignemeden_shared/SONUC.md) · [P277](../../experiments/p277_madan_boundary_review/SONUC.md)

**“Çiğnemeden” cümlenin hangi eylemine bağlanıyor?**

“Çiğnemeden yutanlar” ve “çiğnemeden yutanı” öbeklerinde yerel yüklem yutma eylemi. Cümle sonundaki “görmedim” gözlemi olumsuzluyor.

Son iki konum aynı cümledeki iki sözcük. Bağımsız iki doğrulama sayılmıyor. Üç kayıt da ajan önerisi.

**Yeni sözcükte kontrol** — Yeni biçimde bütün cümlenin son fiiliyle yetinmeden yan öbeği ve nesneyi bul.

Örnek konumlar · çiğnemeden `1.9.251/7` · çiğnemeden `1.9.252/6` · çiğnemeden `1.9.252/15`

## D14 · Kök değişikliği ve çekimserlik

ETİKET · [P267](../../experiments/p267_madan_label_draft/SONUC.md) · [P277](../../experiments/p277_madan_boundary_review/SONUC.md)

**Zarf-fiil yorumu kökü de belirliyor mu?**

B05’te öneri görüşme + den adından görüş + meden fiil yoluna geçiyor. Önceki 47 önerideki gibi aynı kökü korumuyor.

B06’da “komut”un görevi, R023’te “bulun” ve “bul + un” ayrımı açık. B07’de yazılım adının eksikliği ayrıca kaydedildi.

**Yeni sözcükte kontrol** — Kök ve çatı belirsizse hedef önerme. Aday eksikliğini seçiciye yükleme.

Örnek konumlar · görüşmeden `3.319.54/1` · uygulamadan `2.1.2783/7` · uygulamadan `2.1.6577/19` · bulunmadan `3.273.2/2`

## D15 · “Önce” ve sol tümleç

ETİKET · [P279](../../experiments/p279_madan_once/SONUC.md) · [P280](../../experiments/p280_once_controls/SONUC.md) · [P281](../../experiments/p281_once_documents/SONUC.md) · [P282](../../experiments/p282_once_inventory/SONUC.md)

**Zaman dayanağı ile işlem sırası farklı hedefler alıyor mu?**

“Seyahatten önce” ile “önce şehir turları … daha sonra” ayrılıyor. P282’de 449 konumun her birinde adaylar arasında hem edat hem zarf var. Kaynak ve P21 her konumu zarf hedefiyle gösteriyor.

“Belediye tarafından önce mühürlendiğini” örneğinde soldaki ayrılma biçimi yapanı bildiriyor. 449 etiketi topluca hatalı saymak için dayanak yok.

**Yeni sözcükte kontrol** — Yeni tanıkta sol öbeğin hangi sözcüğe bağlı olduğunu sor. Bu konumlar artık önceden görülmüş.

Örnek konumlar · önce `3.319.37/1` · önce `3.319.50/6` · önce `3.321.36/64`

## Deneylerde değiştirilmiş 11 TRAIN konumu

Tekilleştirmede cümle, sözcük dizini, kaynak satırı, yüzey, eski ve yeni anahtar karşılaştırıldı. Son sütun yalnızca belirtilen aşamalardaki tanı panelini gösteriyor. A3’ün önerdiği yol ile A2’nin yayımladığı çıktı ayrı değerlendirildi.

| Konum | Biçim | İlk anahtarın özeti | Deney hedefinin özeti | İlgili aşama ve panel çıkışı |
|---|---|---|---|---|
| `3.42.5/15` | çekilişe | `çek/VERB + VOICE_PASS + VN_IS + CASE_DAT` | `çekiliş/NOUN + CASE_DAT` | P226 · MORPH (A3 hedefle uyumlu) |
| `3.42.6/7` | çekilişte | `çek/VERB + VOICE_PASS + VN_IS + CASE_LOC` | `çekiliş/NOUN + CASE_LOC` | P226 · MORPH (A3 hedefle uyumlu) |
| `3.42.22/8` | çekiliş | `çek/VERB + VOICE_PASS + VN_IS` | `çekiliş/NOUN` | P226 · MORPH (A3 hedefle uyumlu) |
| `1.3.306/6` | yer | `yer/NOUN` | `ye/VERB + TAM_AOR + AGR_3_SING` | P239 · BPE (A3 hedefle uyumlu) / P240 · BPE (A3 hedefle uyumlu) |
| `1.11.200/2` | çıkar | `çıkar/NOUN` | `çık/VERB + TAM_AOR + AGR_3_SING` | P239 · MORPH (A3 hedefle uyumlu) / P240 · MORPH (A3 hedefle uyumlu) |
| `1.15.538/5` | döner | `döner/NOUN` | `dön/VERB + TAM_AOR + AGR_3_SING` | P239 · BPE (A3 hedefle uyumlu) / P240 · MORPH (A3 hedefle uyumlu) |
| `1.15.627/24` | çıkar | `çıkar/NOUN` | `çık/VERB + TAM_AOR + AGR_3_SING` | P239 · MORPH (A3 hedefle uyumlu) / P240 · MORPH (A3 hedefle uyumlu) |
| `3.102.74/0` | Gelir | `gelir/NOUN` | `gel/VERB + TAM_AOR + AGR_3_SING` | P239 · MORPH (A3 hedefle uyumlu) / P240 · MORPH (A3 hedefle uyumlu) |
| `1.5.49/7` | yer | `yer/NOUN` | `ye/VERB + TAM_AOR + AGR_3_SING` | P240 · panelde yok |
| `1.8.328/10` | yer | `yer/NOUN` | `ye/VERB + TAM_AOR + AGR_3_SING` | P240 · panelde yok |
| `1.14.298/17` | yer | `yer/NOUN` | `ye/VERB + TAM_AOR + AGR_3_SING` | P240 · panelde yok |
