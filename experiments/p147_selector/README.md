# P147 — Düşük maliyetli bağlam denetimi

**Deney katmanı; kararlı giriş hâlâ P21.** Bu çalışma genel A3 seçicisini yeniden eğitmez. Mevcut P21 puanını ve kalibre edilmiş eşiğini aynen kullanır; A2'ye yalnızca ek bir ret koşulu koyar. Yeni kabul üretmez, seçilen fiziksel yolu başka adayla değiştirmez. Bu nedenle yeni A3 için eski A2 kullanılması söz konusu değildir. Yeni kuralın doğruluk olasılığı kalibre edilmemiştir; bir olasılık iddiası yapılmaz.

P143'ün mevcut adaylardan çıkardığı dar cümle okumaları, P21'in kabul ettiği yol ile karşılaştırılır. Örneğin `Defteri Ece'ye verdim.` bağlamında kabul edilmiş `POSS_3_SING` yolu engellenir; aday kümesindeki `CASE_ACC` okuması ayrıca gösterilir. Bu, fiziksel kodlamada doğru adaya geçiş değildir: engellenen sözcük BPE'ye döner. `Defterini Ece'ye verdim.` için ikinci/üçüncü kişi iyelik alternatifleri korunur.

Kapsam: tek cümlecik, 2–5 sözcük, sonda `verdim`, `verdin`, `bozuldu` veya `kayboldu`; yalnız mevcut P143 çerçeveleri. İç noktalama, soru, olumsuzluk, bağlaçlı örnekler, korunan aralıklar, satır geçişi ve eksik aday araması desteklenmez. Bunlarda P21 davranışı korunur; `unsupported`, yanlış ya da belirsiz anlamına gelmez. Aynı anlamsal okumaya ait birden fazla kanonik yol bulunabilir; `canonical_unique` bunu ayrı belirtir.

## Çalıştırma

Proje kökündeki `BASLAT.cmd` çift tıklanabilir. Mevcut denetim zaten çalıştırıldı; tekrar çalıştırmak zorunlu değil. Her koşu yeni bir `runs/<zaman>/` dizini açar. `status.json`, `run.log`, `SONUC.txt`, karşılaştırmalar ve kaynak özetli `receipt.json` üretilir. `SON_KOSU.txt` son başarılı koşuyu gösterir. Hata olursa işlem sıfırdan farklı kodla kapanır ve günlük korunur. İnternet, API, model indirme, GPU veya eğitim gerekmez.

İsteğe bağlı, her satırda bir cümle içeren UTF-8 dosya:

```powershell
.\BASLAT.cmd --input "C:\metinler\cumleler.txt"
```

Ek sonuçlar `user-sentences.jsonl` dosyasına yazılır. 500 cümle / cümle başına 2.000 karakter üst sınırı vardır. Python kullanımı:

```python
from a23.gate_p147 import tokenizer

model = tokenizer()
result = model.analyze_sentence("Defteri Ece'ye verdim.")
print(result['context_selection'])  # Mevcut adaylardan kalan alternatifler
assert model.decode(result['input_ids']) == result['raw']
```

## Tamamlanan denetim

27 Kasım 2026 koşusu: `runs/20261127T002357428130Z`; **28,98 saniye**. 18 ajan yazımı tanı cümlesi ve 3 eksik/bozuk girdi denetimi geçti. Tanı cümlelerinde temel A3 önerileri gerçek `turktokenizer.load_selected()` çıktısıyla bire bir aynı. Korunan morfolojik yollar ve ID'ler aynı; yeni kabul yok, geri çözüm kayıpsız. P21'in 166 kilitli dosyası başlangıç ve bitişte doğrulandı.

120 eski sentetik bağlamdaki hedef sözcükler:

| Ölçüm | Sayı |
|---|---:|
| P21 kabulü | 68 |
| Bağlamla çeliştiği için kaldırılan kabul | 12 |
| Birden fazla okuma bulunduğu için kaldırılan kabul | 24 |
| Korunan kabul | 32 |
| Başlangıçta zaten BPE olan hedef | 52 |

Bu tablo P143 kurallarıyla **tutarlılık denetimidir**, bağımsız doğruluk sonucu değildir. Kuralın çıktısını aynı kuralın doğruluğuna kanıt saymıyoruz. Ret artışı kapsam kaybıdır; gizlenmez.

Mevcut doğal DEV önbelleğinde 23.119 çalışma birimi / 1.981 farklı metin tarandı. Kural kapsamına giren metin **0**. Referansla uyuşan kabul **19.295 → 19.295**, uyuşmayan **174 → 174**, referansı belirsiz kabul **3 → 3**. Bunlar çalışma birimi sayılarıdır; eski raporların kaynak sözcük paydalarıyla doğrudan karşılaştırılmaz. Genel doğal metin başarımında artış gösterilmedi. Kapalı TEST ve 84 metin açılmadı.

## Sonraki çalışmanın küçük inceleme kuyruğu

`error-review/summary.json` mevcut doğal DEV'deki 174 kabul/referans uyuşmazlığını ayırır. **133'ünde referans adayı mevcut; 41'inde mevcut değil.** İkinci grubu A3 seçici hatası saymıyoruz. Bunlar yarı otomatik etiketlerle uyuşmazlık; her biri doğrulanmış dilsel hata değildir.

Referansın erişilebilir olduğu başlıca gruplar: kök 24, DET/PRON 16, ADJ/ADV 11, tekil POSS_3_SING/CASE_ACC 10, fiilden ADJ/NOUN 9, çoğullu POSS_3_SING/CASE_ACC 8. `review-first-20.jsonl` farklı gruplardan ve belgelerden 20 örnek içerir; `all-disagreements.jsonl` tüm 174 kaydı saklar. Hiçbiri otomatik eğitim etiketi yapılmadı. Önce bu küçük kuyruğun referanslarını ve bağlamını incelemek, ardından yalnız doğrulanmış hata aileleri üzerinde çalışmak en ucuz sonraki adımdır. P145/P146 eğitimini tekrar başlatmak gerekmez.

Kullanıcının bütçe kararı AGENTS.md'ye kaydedildi: iki saati aşması beklenen işler günlük/durum/sonuç üreten başlatıcıyla kullanıcıya devredilir; ajan uzun koşuyu sürekli izlemez. A3 ileride değişirse o modele özgü A2 yeniden eğitilir/kalibre edilir. Bu deney bunu atlamanın bir yolu değildir.
