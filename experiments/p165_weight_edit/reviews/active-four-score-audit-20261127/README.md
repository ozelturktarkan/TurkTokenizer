# Dört etkin ADJ–NOUN hedefinin kayıtlı puan denetimi

İki **radikal** hatasında P21'in bağlam puanı, sıfatı destekleyen yerel puanı bastırıyor. **YAKIN** ve **Sevgili** için ayrı ADJ puanı kaydedilmediğinden aynı açıklama kanıtlanamıyor. Mikro model dört hedefte de NOUN seçiyor; ağırlık düzenlemesi seçimleri değiştirmemiş. Bu inceleme P165'in mevcut kayıtları üzerindedir; yeni deney, model çıkarımı, eğitim veya çalışma zamanı değişikliği yoktur.

## Puanlar ne söylüyor?

| Kayıt | Bağlam | P21 yerel NOUN−ADJ | P21 bağlam NOUN−ADJ | P21 toplam NOUN−ADJ | Mikro epoch 4 NOUN−ADJ |
|---|---|---:|---:|---:|---:|
| 3.121.16:4 | radikal sağın | −1,488363 | +2,090634 | +0,602270 | +1,292757 |
| 3.121.18:4 | radikal sağcılar | −1,488363 | +2,314800 | +0,826437 | +1,587632 |

Bu iki kayıtta tam iki benzersiz kanonik aday var; seçilen NOUN, erişilebilir referans ise aynı kökün boş zincirli ADJ yolu. Bu nedenle farkları gerçekten aynı aday çiftine bağlayabiliyoruz. Aday sayısı fiziksel gerçekleşimlerin değil, kanonik anahtarların tekilleştirilmesinden sonraki sayıdır (`path_ranker_p21.py`, `Ranker.choose`). Yerel puan ADJ'yi destekliyor; bağlam katkısı toplam sıralamayı NOUN'a çeviriyor. Hangi komşunun/özelliğin ne kadar katkı yaptığı bu günlükte yoktur.

Koruma örneği **radikal bir islam hareketi** (`3.99.20:6`) aynı yerel ADJ üstünlüğünü taşır: 1,488363. Bağlam da ADJ'yi 0,716442 destekler; P21'in toplam ADJ farkı 2,204806 olur. Mikro model burada tersine NOUN'u 2,006166 farkla seçer. Dolayısıyla mevcut mikro modeli P21'in yerine geçirmek bu kökteki doğru seçimi de kaybettiriyor.

| Kayıt | Benzersiz aday | P21 kazananının ikinciye farkı | Mikro epoch 4 kazananının ikinciye farkı |
|---|---:|---:|---:|
| 3.7.7:2 — YAKIN | 9 | 1,675092 | 1,619676 |
| 3.297.26:4 — Sevgili | 7 | 1,080734 | 3,242298 |

Bu iki satırdaki farklar **NOUN−ADJ diye okunamaz**; ikinci adayın kimliği ve tüm aday puanları tutulmamış. Yerel ve bağlam marjları da farklı rakiplerin maksimumlarına göre hesaplanabilir; toplanıp aynı adayın katkıları gibi yorumlanamaz. Yerel puanın NOUN'u birinci yapmadığı görülür, fakat yerel birincinin ADJ olduğu kanıtlanmaz. YAKIN'ın aynı cümle sonundaki küçük harfli kullanımı ADJ'dir; konum ve bağlam da değiştiği için tek başına büyük harf neden olarak gösterilemez. Sevgili kızım / ikinci sevgili karşıtlığı ise kökü koşulsuz ADJ yapmayı desteklemez.

## Puan yorumunda iki tuzak

1. **Mikro modelde `context` ayrı bir bağlam katkısı değil.** `a23/model_p162.py:63`, toplamı doğrudan nöral ağdan alır; eski P21 yerel puanını A2 uyumluluğu için korur ve `context = neural_total − P21_local` yazar. Bu alanı azaltmak, ağın bağlam nöronlarını düzeltmek anlamına gelmez. Dört örnekte ağın NOUN seçtiğini biliyoruz; bunun belirli bir eğitim etiketi, nöron veya bağlam bileşeninden kaynaklandığını bu kayıttan çıkaramayız.
2. **`same_root` sözcük kökü eşitliği değildir.** `context_evidence_p18.py:13` kökü `(lemma, POS)` olarak gruplar; ADJ ve NOUN bu ölçütte farklı kök gruplarıdır. Dört hedefteki sıfır `ev_same_root_total_margin`, rekabet yok demek değildir. Bu tarihsel kimlik tanımı donmuş P21 sözleşmesidir; hata diye değiştirilmedi. Kanıt seçimden sonra A2'ye verilir; bu gruplamayı düzeltmek tek başına A3'ün seçimini değiştirmez. Yeni bir bileşende ihtiyaç duyulursa ayrıca aynı lemma ve tam zincirli POS çifti kaydedilmelidir; mevcut alanın anlamı değiştirilmemelidir.

Dört hedefin ek zinciri **boştur**. Bu küçük küme ek ID'lerini ayırma başarısını ölçmüyor; aynı kökün ADJ/NOUN türünü bağlamda seçmeyi ölçüyor. Ayrıca P21 ve mikro aynı NOUN yolunu en yüksek puanladığı için iki toplam puanı pozitif ağırlıklarla harmanlamak da bu dört seçimi düzeltemez.

## Belirlenen en dar düzeltme adayı — henüz uygulanmadı

P21 puanlarını varsayılan tutan **ayrı A3 bileşeni** için sınırlı bir hipotez:

- Yalnız tam iki benzersiz aday bulunduğunda ve bunlar `[kök, ADJ, [], ADJ]` ile `[aynı kök, NOUN, [], NOUN]` olduğunda bak.
- P21 toplamı NOUN'u seçmiş, fakat P21'in yerel puanı kesin olarak ADJ'yi destekliyorsa bu çift için yerel puanları kullan.
- Diğer bütün durumlarda P21 puanlarını aynen koru. Referans etiketi, kayıt kimliği, kök beyaz listesi ve mikro modelin yapay `context` alanı karar girdisi olmasın. Eşitlikte müdahale etme.

Bu, iki radikal kaydının bilinen puanlarından ADJ seçimini üretir. **Yeni ölçülmüş 2/4 başarı değildir:** mevcut geliştirme kayıtlarından çıkarılmış bir düzeltme hipotezidir. İki aday sınırı, çok adaylı belirsiz durumları kapsam dışında bırakan temkinli pilot sınırıdır; dilsel bir kural değildir. YAKIN ve Sevgili'ye tahmini bir düzeltme uygulanmaz. Onlarda gerekli asgari ek kanıt, aynı lemma ve tam zincirli ADJ/NOUN adaylarının ayrı toplam/yerel/bağlam puanlarıdır; bu turda puanlar yeniden üretilmedi.

**Koruma sınaması, yalnız kayıt aritmetiği:** 59 koruma örneğinin tamamında P21 ADJ seçmiş; önerilen müdahalenin NOUN önkoşulu sağlanmıyor. Önceki incelemede gerçek isim okuması desteklenen ve P21'in referansla uyuştuğu 45 ek NOUN kaydında yerel puan da mevcut NOUN'u birinci veya eşit tutuyor; müdahalenin yerel ADJ üstünlüğü önkoşulu yine sağlanmıyor. Bu 45 kayıt seçilmiş, ajan tarafından incelenmiş geliştirme örnekleridir; rastgele veya bağımsız insan altın standardı değildir. Temiz eksiz radikal-NOUN karşı örneği eksikliği sürüyor.

Bağlamın yerel önceliği **doğru biçimde** düzelttiği başka cümlelerde bu hipotez zarar verebilir. Bu nedenle üretime önerilen doğrulanmış bir kural, yeni eşik veya yeni ağırlık değildir. P21 yerel puanlarını genel olarak üstün tutmak da önerilmez. Uygulamaya geçilirse yeni A3 kimliği ve ona özgü yeniden eğitilmiş/kalibre edilmiş A2 gerekir; eski kabul kapısı sessizce kullanılamaz. Bu turda bu işlemler yapılmadı.

## Korunan kayıtlar

- P21'in 166 kilitli dosyası ve P165 koşusunun 17 çıktı hash'i doğrulandı.
- Önceki iki incelemenin dosyaları ile 59 koruma kaydı byte düzeyinde değişmedi. 59 doğru seçim kaydı, 59 doğru kabul anlamına gelmez; önceki kayıtta 58'i kabul edilmişti.
- `cases.json`: dört hedefin üç koldaki mevcut puanları ve çıkarım sınırları.
- `guard-verification.json`: 59 doğru seçimin önerilen müdahalenin dışında kalma nedeni.
- `noun-controls.json`: 45 mevcut isim karşı kontrolü ve kayıtlı yerel marjları.
- `controls.json`: radikal, yakın ve sevgili için mevcut karşı/destek bağlamları; şüpheli referanslar önceki incelemedeki statülerini korur.
- `summary.json`, `receipt.json`, `review.py`: kapsam, dosya hash'leri ve yalnız kayıt okuyan yeniden üretilebilir denetim.

Model, aday, fiziksel ID, kaynak etiketi, kararlı giriş ve BASLAT dosyası değiştirilmedi. Kapalı TEST açılmadı; ağ çağrısı, GPU işlemi, eğitim veya yeni deney yok. Dilsel hükümler ajan incelemesidir; bu kayıtlar eğitim etiketi yapılmadı.
