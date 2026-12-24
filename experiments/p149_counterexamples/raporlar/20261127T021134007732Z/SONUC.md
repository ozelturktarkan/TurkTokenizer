# P149 — Dört ailede karşı örnek denetimi

P21/A3/A2 değişmedi. Yeni eğitim veya kalibrasyon yapılmadı. 24 ajan yazımı örnek + 4 eski DEV hedefi incelendi; bunlar bağımsız altın veri değildir. Gölgede sınanan kestirmeler yalnız öneri kümeleridir; modele uygulanmaz.

| Aile | Kestirmeye karşı örnekler | Sonraki adım |
|---|---|---|
| object | p149-02, p149-03, p149-06 | REJECT_BROAD_HEURISTIC |
| caps | p149-08, p149-12 | REJECT_BROAD_HEURISTIC |
| ancak | p149-14, p149-15, p149-18 | REJECT_BROAD_HEURISTIC |
| together | p149-23 | REJECT_BROAD_HEURISTIC |

Adayı bulunmayan veya araması eksik okumalar seçici hatası sayılmadı. Çok okuma/şema farkı olan satırlar zorla tek etikete indirgenmedi. COMPATIBLE_WITH_AGENT_DRAFT yalnız bu taslakla uyumdur; genel kural doğruluğu değildir.

## Dört eski hedef

- **kiliseleri**: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`; öneri denetimi `COMPATIBLE_WITH_AGENT_DRAFT`; P21 kabulü: True.
- **ZORUNLU**: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`; öneri denetimi `COMPATIBLE_WITH_AGENT_DRAFT`; P21 kabulü: True.
- **ancak**: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`; öneri denetimi `COMPATIBLE_WITH_AGENT_DRAFT`; P21 kabulü: True.
- **birlikte**: `REVIEW_OR_AMBIGUITY_REMAINS`; öneri denetimi `COMPATIBLE_WITH_AGENT_DRAFT`; P21 kabulü: True.

## Cümle bazında kayıt

### p149-01 — kiliseleri

Ben kiliseleri görmek istiyorum.

Ben öznesiyle kiliseleri görmek eyleminin nesnesi olarak okunur.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### p149-02 — çocukları

Ali'nin çocukları görmek istiyorlar.

Ali’nin çocukları özne; görmek eyleminin nesnesi söylenmemiş olabilir. Hemen görmek öncesi olmak belirtmeyi zorunlu kılmaz.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COUNTEREXAMPLE`.

### p149-03 — Çocukları

Çocukları görmek için geldiler.

Çocukları görmeye geldiler veya onun çocukları bir şeyi görmek için geldiler okumaları ayrılmıyor.

Tanı: `REVIEW_OR_AMBIGUITY_REMAINS`. Kestirme: `WOULD_ERASE_ALTERNATIVE`.

### p149-04 — kiliseleri

Onun kiliseleri çok eski.

Açık tamlayan ve ad yüklemi iyelik okumasını destekliyor.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `NOT_TRIGGERED`.

### p149-05 — arkadaşları

Ben arkadaşları görmek istiyorum.

Açık birinci kişi öznesi yanında arkadaşları nesne olarak okunur.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### p149-06 — arkadaşları

Ali'nin arkadaşları görmek için geldiler.

Ali’nin arkadaşları özne olarak okunabilir; nesne eksiltilebilir.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COUNTEREXAMPLE`.

### p149-07 — ZORUNLU

BU ZORUNLU BİR KURAL.

Zorunlu, kuralı niteler; başlık büyük harfi özel ad kanıtı değildir.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### p149-08 — ÖZGÜR

ÖZGÜR bugün geldi.

Bu taslakta Özgür kişi adı olarak kullanılıyor.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COUNTEREXAMPLE`.

### p149-09 — ÖZGÜR

ÖZGÜR BİR TOPLUM İSTİYORUZ.

Özgür toplumu niteler; aynı yüzey biçimi bağlama göre değişir.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### p149-10 — zorunlu

Bu zorunlu bir kural.

Küçük harf karşılığı; anlam ve görev aynı.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `NOT_TRIGGERED`.

### p149-11 — Özgür

Özgür bugün geldi.

Kişi adının normal yazımı; büyük harfe indirgenmeyen kontrol.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `NOT_TRIGGERED`.

### p149-12 — ZORUNLU

ZORUNLU

Tek sözcüklü başlığın bağlamı yok; sıfat veya özel ad kullanımı ayrıca bilinmiyor.

Tanı: `REVIEW_OR_AMBIGUITY_REMAINS`. Kestirme: `WOULD_ERASE_ALTERNATIVE`.

### p149-13 — ancak

Hızı saatte ancak 20 kilometre.

Ancak burada yalnızca/en çok anlamında sınırlayıcı.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### p149-14 — ancak

Koştu ancak 20 kilometrede yoruldu.

İki yargıyı karşıtlıkla bağlıyor; ardından sayı gelmesi ADV için yeterli değil.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `COUNTEREXAMPLE`.

### p149-15 — ancak

Koştu ancak üç kilometrede yoruldu.

Yazıyla sayı da aynı yanlış kestirmeye karşı kontrol.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `COUNTEREXAMPLE`.

### p149-16 — ancak

Bu iş ancak yarın biter.

Sayı olmadan sınırlayıcı ancak kullanımı.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `NOT_TRIGGERED`.

### p149-17 — ancak

Gitmek istedi ancak gelemedi.

Açık karşıtlık bağlacı kontrolü.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `NOT_TRIGGERED`.

### p149-18 — Ancak

Ancak 20 kişi geldi.

Önceki söylem yokken yalnızca 20 kişi veya ancak/buna karşın 20 kişi okumaları mümkün.

Tanı: `REVIEW_OR_AMBIGUITY_REMAINS`. Kestirme: `WOULD_ERASE_ALTERNATIVE`.

### p149-19 — birlikte

Evlenmeden birlikte yaşadılar.

Birlikte eylemin nasıl yapıldığını belirtiyor; açık ile tümleyeni yok.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### p149-20 — Birlikte

Birlikte yaşamayı seviyoruz.

Tümleyensiz birlikte, yaşamayı niteliyor.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### p149-21 — birlikte

Ali ile birlikte geldik.

İle birlikte yapısının tek tek sözcük türleri etiketleme sözleşmesine bağlı; iki etiketi şimdilik açık tut.

Tanı: `REVIEW_OR_AMBIGUITY_REMAINS`. Kestirme: `NOT_TRIGGERED`.

### p149-22 — birlikte

Onunla birlikte geldim.

Ekli ile ile çok sözcüklü yapı; tek etiketi zorla dayatma.

Tanı: `REVIEW_OR_AMBIGUITY_REMAINS`. Kestirme: `NOT_TRIGGERED`.

### p149-23 — birlikte

Onunla dün birlikte geldik.

Yalnız hemen önceki sözcükte ile aramak uzaktaki tümleyeni kaçırabilir; şema farkı açık.

Tanı: `REVIEW_OR_AMBIGUITY_REMAINS`. Kestirme: `WOULD_ERASE_ALTERNATIVE`.

### p149-24 — Birlikte

Birlikte bugün geldik.

Sözcük sırası değişmiş tümleyensiz zarf kontrolü.

Tanı: `SELECTION_COMPATIBLE_WITH_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### original-3.34.28 — kiliseleri

Bu yaz , birkaç arkadaşla birlikte , Yusufeli'ndeki kiliseleri görmek , rafting ve Trans - kaçkar geçişi yapmak için Erzurum'a gideceğiz .

Yusufelindeki kiliseleri görmek: kiliseler görmek eyleminin belirtili nesnesi; çoğul + CASE_ACC uygun. Bu cümlede iyelik okumasını destekleyen tamlayan yok.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### original-3.13.9 — ZORUNLU

AMERİKA ZORUNLU MARKA : Sondan ikinci olan Rusya , şiddetli ve istikrarsız bir ülke olarak değerlendirilirken , ' Amerika markası'nın zorunlu bir marka olduğu görüşü ortaya çıktı .

AMERİKA ZORUNLU MARKA başlığında zorunlu, markayı niteleyen sıfattır; tüm harflerin büyük olması özel ad için yeterli değil.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### original-3.86.3 — ancak

Bir atın dayanıklılığı ise saatte ancak 21.5 km , bir antilopunki yalnızca 13.7 km ...

Saatte ancak 21.5 km: ancak sınırlayıcı yalnızca anlamında, karşıtlık bağlacı değil; ADV uygun.

Tanı: `SELECTOR_MISMATCH_TO_AGENT_DRAFT`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.

### original-3.139.280 — birlikte

Aileniz , evlenmeden birlikte yaşamanıza nasıl bakar ?

Evlenmeden birlikte yaşamanıza: birlikte, yaşamak eylemini niteliyor; açık bir ile tümleyeni yok. Bu bağlamda ADV daha uygun; eksiltili tümleyen yaklaşımı ayrıca incelenebilir.

Tanı: `REVIEW_OR_AMBIGUITY_REMAINS`. Kestirme: `COMPATIBLE_WITH_AGENT_DRAFT`.
