# P154 — Üç TRAIN uyuşmazlığı ve iki şüpheli DEV kazanımı

Bu inceleme yalnız mevcut kayıtları kullanır. Model yüklenmedi, yeni çıkarım/eğitim/deney yapılmadı. Aşağıdaki dilsel sınıflamalar **ajan incelemesidir**; bağımsız insan doğrulaması veya otomatik eğitim etiketi değildir. Eski referanslar, P153 ölçümleri ve P21 değiştirilmedi.

| Kayıt | Sınıflama | İnceleme sonucu |
|---|---|---|
| TRAIN `3.93.96` — Selanikli | En güçlü seçici hatası adayı | Beklenen özel isim kökü ve aynı tam ek zinciri zaten adaylar arasında; puanlama diğer kök türünü seçiyor. |
| TRAIN `3.65.1` — BAYATLI | Referans sorunu + önerilen okuma için aday eksikliği | Bağlam bir kişinin soyadını gösteriyor. Kaynakta yalın `Bayatlı` özel isim adayı var; P21'in dört kayıtlı adayında yok. |
| TRAIN `3.57.23` — karşıyım | Etiketleme/şema ayrımı; kesin hata sayılmamalı | Ek işlevleri aynı; fark yalnız `karşı` kökünün ADJ/ADP/NOUN türü. Kaynak her iki ana okumayı da aday olarak sunuyor. |
| DEV `3.7.57` — Var mı torbada? | Güçlü referans sorunu adayı | Bağlam varlık bildiriyor; özel isim referansı bu kullanımla uyuşmuyor. P153'ün PROPN seçmesi gerçek dilsel kazanç kanıtı değil. |
| DEV `3.7.58` — Var. | Güçlü referans sorunu adayı | Önceki sorunun yanıtı; aynı özel isim referans sorunu. |

## Selanikli: doğru yol mevcut, sıra yanlış

Cümle: **Atamayla getirilen Selanikli milletvekillerine, bürokratlara yönelen tepkiyi ise engelliyor.**

Kaynak etiketi `Selanik+Noun+Prop+A3sg+Pnon+Nom^DB+Adj+With`. P21'in seçtiği ve referans yolları:

- Seçilen: `selanik / NOUN → WITH:ADJ → ADJ`, skor **−1.4658256**.
- Referans: `selanik / PROPN → WITH:ADJ → ADJ`, skor **−1.6148794**.

Kök metni, türetim ve son tür aynı. Fark **0.1490538 puanla kök türü**. Mevcut bağlam ve kaynak kaydı, özel isim kökünden türeyen sıfatı destekliyor. Bu beş kayıt içinde A3 için en temiz çalışma örneği bu; **-li ekini yanlış tanımak** olarak etiketlenmemeli. Büyük harfi görünce PROPN zorlayan genel kural çıkarılmaz.

## BAYATLI: referansa yaklaşmak tam soyadı okumasını sağlamıyor

Cümle: **Togay BAYATLI: Şimdi kim suçlu?**

Kaynak seçili etiketi `Bayat+Noun+Prop…^DB+Adj+With`. Kaynak alternatifleri arasında **`Bayatlı+Noun+Prop+A3sg+Pnon+Nom`** da kayıtlı. Bu bağlamda yalın soyadı okuması güçlü tercih adayıdır.

P21 önbelleğinde yalnız `bayat / NOUN veya PROPN → WITH:ADJ veya ADV` olmak üzere dört yol bulunuyor. İnceleme önerisi olan **`["bayatlı","PROPN",[],"PROPN"]`** bu kümede yok. NOUN kökünden PROPN köküne puan kaydırmak, hâlâ ADJ ile biten türetilmiş yolu seçer; yalın soyadı okumasını üretmez.

**Eski referans P21'de erişilebilir; önerilen soyadı okuması erişilemiyor.** Bunlar farklı erişim soruları. P153'ün eski A1 açığı sayısı değiştirilmedi. Bu kayıt temiz bir A3 hata hedefi sayılmamalı; referans ve aday kapsamı sorunu olarak ayrı tutulmalı. P21'e aday eklenmedi.

## karşıyım: ek zincirinde hata yok

Cümle: **GSGM olarak ben ömür boyu yasaklara hep karşıyım.**

Kaynak hem `karşı+Adj^DB+Verb+Zero+Pres+A1sg` hem `karşı+Postp+PCDat^DB+Verb+Zero+Pres+A1sg` adayını içeriyor. P21'de ADJ, ADP ve NOUN kökleriyle **aynı** `COP_PRESENT:VERB → AGR_1_SING:- → VERB` zinciri var.

P21 ADP'yi −3.4957740, referans ADJ'yi −4.9759197 puanlıyor. Yönelme durumundaki `yasaklara` ile bağlantı ve yüklem işlevi, kök türünün nasıl etiketleneceğine ilişkin kararı tek başına çözmüyor. Birinci tekil kişi ve yüklemleştirme zaten her iki yolda aynı. Mevcut kayıtlarla **kesin ek işlevi/seçici hatası** denemez; şema kararı açıkça belirlenmeden ADP'yi zorla ADJ'ye çevirmek önerilmiyor.

## İki Var: yanıltıcı kazanım sayımı

Yakın bağlam: **Kaynağa bakacaksın. / Var mı torbada? / Var. / Tamam, yoksa olmaz.**

P8'in eski DEV kaynak satırlarında bile `gold_source = Var+Noun+Prop+A3sg+Pnon+Nom` kayıtlı. Dolayısıyla özel isim etiketi P153'ün yeni kanonikleştirme işlemiyle ortaya çıkmış değil; eski referans kaydında mevcut.

Kayıtlı adaylar içinde ADJ, NOUN, PROPN ve `var-` emir okuması var. Varlık bildiren **özel isim olmayan** okuma bağlamla uyumlu. Mevcut P21 seçenekleri içinde eski ADJ seçimi bunun makul temsilidir; bu, bütün şemalar için evrensel ADJ etiketi iddiası değildir.

P153 iki birimi ADJ'den PROPN'e çevirmiş ve ikisini de kabul etmiş. Referansa göre iki kazanım görünse de bu incelemede **gerçek kazanım olarak güvenilmemeli; olası anlamsal gerileme** olarak tutulmalı. DEV etiketleri sessizce değiştirilmedi; P153'ün 32 kazanım/48 kayıp sonucu yeniden hesaplanmadı. İki kayıt diğer 30 kazanımın doğruluğunu da kanıtlamaz.

## Düşük maliyetli karar

Üç TRAIN uyuşmazlığından **bir temiz seçici hatası adayı, bir referans/adaya erişim sorunu, bir etiketleme tercihi** ayrıldı. İki DEV kazanımı referans alarmı olarak kaydedildi. Öncelik Selanikli'nin aynı kök ve aynı tam zincirdeki PROPN/NOUN yarışmasını mevcut karşı örneklerle incelemektir. Genel büyük harf kuralı, ek-ID değişikliği veya yeni uzun eğitim başlatılmamalı.

P153'ün bu üç TRAIN birimindeki eğitim sonrası tek tek seçimleri ayrı kaydedilmemiş; yalnız grup toplamları var. Bu inceleme bu seçimleri tahmin etmedi ve checkpoint'i yeniden çalıştırmadı. Bütün kayıtlarda `eligible_as_training_label=false` tutuldu. Yeni BASLAT.cmd gerekmedi; mevcut başlatıcı tamamlanan P153'e yönelmeye devam ediyor.

Makine okunur kararlar `cases.json`, kaynak kesitleri `evidence.json`, hash ve doğrulama kaydı `receipt.json` içindedir.
