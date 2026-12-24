# P60 — Aynı P21 geçişlerini daha düşük çağrı maliyetiyle yürütme

P59 üzerine eklenen çalışma optimizasyonu, 14 metnin ilk işlenme süresini
üç seri koşunun medyanında **34,1813 saniyeden 29,5204 saniyeye** indirdi.
Süre **%13,64 azaldı**; hız oranı **1,158×**. Tekrar süresi ve süreç belleği
yaklaşık aynı. P60, önceden kaydedilen kabul ölçütünü geçti ve ayrı, isteğe
bağlı giriş olarak tutuldu.

2.084 metinde tam sonuç, adaylar/sıraları, bütün A3 puanları, A2 kararları,
ID'ler ve UTF-8 geri dönüşü sabit P21 referansıyla birebir eşleşti.
Bu bir morfolojik doğruluk veya görev F1 artışı değildir.

## Uygulanan dar değişiklik

P59'un birleşik manifest ve sınırlı aday önbelleği korunuyor. Yeni bileşen
`optimized_p60.py`, doğrulanmış P21 geçiş zincirindeki sekiz `super()._transition(...)`
çağrı noktasını, aynı sıradaki üst yöntemi doğrudan çağıracak biçime getiriyor.
Sekiz yöntemden yedisinin gövdesi kaynak AST'sinden bellekte hazırlanıyor;
tabandaki yöntem doğrudan özgün işlev olarak kullanılıyor.

Bütün koşullar, çağrı argümanları, yerel değişken kapsamları, dönüşler ve
sonradan uygulanan düzeltmeler aynı. Yöntem çerçeveleri birleştirilmedi;
arama sırası, denenen ekler, aday bütçesi veya herhangi bir dil kuralı
değiştirilmedi. Bu, Python içinde çağrı çözümlemesini sadeleştiriyor;
Cython/Rust veya makine koduna taşıma yapılmadı.

Yüklemede önce özgün seçili P21'in 166 dosyası doğrulanır. P60 ayrıca sabit
P59 kaynak özetini, P21 kilit kimliğini, beklenen yöntem zincirini ve
üretilecek yöntemlerin kilitli kaynaklarını kontrol eder. Farklı bir
zinciri tahminle çalıştırmaz. Yeni yöntem yalnız özel motor örneğine
bağlanır; özgün sınıflar ve dosyalar yerinde değiştirilmez.

Yeni çalışma sözleşmesi kaynak ve üretilen AST özetleriyle kaydedilir.
`info()` bunu gösterir; semantik çözümleme sonucunun P21 bilgisi korunur.
P59'daki gibi A3/A2 her gerçek bağlamda çalışır; son karar önbelleği yoktur.

## Neden bu bileşen?

Önce P59 birleşik kolu, daha önce kullanılan 1/3/7 numaralı üç metinde
profille ölçüldü. Üst geçiş yöntemi **1.265.882** kez çağrıldı; toplam
32,7675 saniyelik profilli çalışmanın 20,3602 saniyesi bu yöntemin ve alt
çağrılarının içindeydi. Kalıtım katmanlarının tekrar eden Python maliyeti
dar bir müdahale noktası gösterdi.

Bu süreler profiler ek yükünü içerir. Aşağıdaki hız sonucu ayrı,
profilsiz koşulardan gelir; katmanların iç içe süreleri toplanmadı.

## Profilsiz ölçüm

P59 ile P60 aynı kurulu P54 doğrulama ortamındaki gerçek motor üzerinden
ölçüldü. Her kol/koşu yeni süreç ve yeni motorla başladı. Ölçümler seri;
profil, aday/puan izleme ve başka deney çalışanı kapalıydı. İşleme zamanına
model yükleme ve sonuç doğrulama dahil edilmedi; yükleme ayrıca ölçüldü.

Önceden seçilmiş aynı 14 P55 metni: 1, 2, 3, 4, 6, 7, 10, 11, 15, 19,
20, 24, 32, 41. İlk geçiş 14 çağrı, iki tekrar birlikte 28 çağrı.

| Medyan | P59 birleşik | P60 | Yorum |
|---|---:|---:|---|
| İlk 14 metin | 34,1813 sn | 29,5204 sn | Süre %13,64 azalıyor |
| Tekrar 28 çağrı | 1,9257 sn | 1,9109 sn | Yaklaşık aynı |
| Model yükleme | 7,9357 sn | 8,0780 sn | Yaklaşık 8 sn; azalması hedeflenmedi |
| Son süreç çalışma kümesi | 566,39 MiB | 566,85 MiB | RAM kazancı gösterilmedi |

| Koşu | P59 ilk / tekrar (sn) | P60 ilk / tekrar (sn) |
|---|---:|---:|
| 1 | 33,8081 / 1,9093 | 29,5204 / 1,9025 |
| 2 | 34,4872 / 1,9257 | 29,5198 / 1,9109 |
| 3 | 34,1813 / 1,9815 | 29,8996 / 1,9123 |

Sıra P59–P60, P60–P59, P59–P60 idi. En iyi koşu seçilmedi.
Kabul ölçütü uygulama sonuçlarına bakılmadan kaydedildi: bütün eşitlik
denetimleri geçsin, ilk süre medyanı en az %5 azalsın, tekrar medyanı
%10'dan fazla kötüleşmesin. P60 bu ölçütü sağladı.

Üç tekrar ve 14 metin evrensel hız, güvenilir p95/p99 veya istatistiksel
anlamlılık iddiası sağlamaz. RAM, gerçek çalışan süreç içindir; IPC üst
süreci/başlatıcısı dahil değildir. P56'nın bütün süreç ağacı RAM ölçümüyle
aynı kapsamda sayılmaz. Önceki P59 raporundaki P21 süreleri bu turun yeni
kontrol kolu değildir; burada ek kazanç güncel P59–P60 karşılaştırmasıdır.

## Eşitlik ve sağlamlık denetimi

- Beş test geçti. 17 kısa metinde **299.591 geçiş denemesi**, özgün yöntem
  ve yeni yöntemle yan yana çalıştırıldı. Dönüş yapıları, paylaşım yapısı
  dahil yerel pickle gösterimleri ve giriş nesnelerinin değişmezliği aynıydı.
  Geçiş denemesi sözcüğün morfolojiye kabulü demek değildir.
- Bileşik kök/çoğul aşamaları, fiil çekimi, fiilimsi, kişi/iyelik, bağlam,
  kesme/büyük harf, Unicode, kod/URL ve boş metin denetlendi. Küçük
  önbellekte kapasite, taşma ve sonuç nesnesi mutasyonu da sınandı.
- Özgün ayrı örneğin yöntemine dokunulmadığı, farklı yöntem zincirinin
  reddedildiği, çalışma kimliğinin ayrıldığı ve bütünlük kontrolü doğrulandı.
- Yedi grubun her birinden 12 metin: **84 P55 metni**. Buna **2.000 P56
  yorumu** eklendi. Toplam **2.084 metin, 67.594 aday isteği** eşleşti.
- Referans, P59'da taze değişmeyen P21 ile üretilmiş, makbuzla sabitlenmiş
  tam sonuç/iz özetleridir. Yeni çıktılar bu özetlerle karşılaştırıldı.
  Float.hex ve tuple/list ayrımı korunuyor; sayısal tolerans kullanılmadı.
- Çalışma alanındaki belgelenen giriş ayrıca yüklenip iki çağrıda saklı
  ID'ler ve UTF-8 ile doğrulandı. Bütünlük kontrolü geçti.

Geniş regresyon dört süreçte yürüdü; denetimli süreleri hız sonucu olarak
kullanılmadı. Bu metinler daha önce görülmüş geliştirme/regresyon verisidir;
yeni bağımsız gold, yeni eğitim veya kapalı TEST kullanımı yoktur.

## Kullanım ve devam

Mevcut proje ortamında:

```python
from optimized_p60 import load

with load() as tokenizer:
    text = "Çocuklar evlerimizden çıktılar. https://example.com/a 😊"
    ids = tokenizer.encode(text)
    assert tokenizer.decode(ids) == text
    print(tokenizer.info()["runtime_contract_id"])
```

CPython 3.11 ve sabit P59/P21 kaynakları gerekir. Özel provider sınıfları
ve özel motor alanlarını değiştirmek desteklenmez. P59 önbellek sınırları
aynı: en çok 4.096 kayıt; ham analiz 16 MiB, tam aday 32 MiB hesaplanan
saklama bütçesi. Bunlar toplam RAM sınırı değildir.

P21 kilidi, 345.127 ID, bütün dil kuralları, A3/A2 modelleri ve BPE sabit.
`turktokenizer.load_selected` ve kurulu P54 beta seçimi aynı; bu yeni dosya
eski wheel/zip içine eklenmedi. P56–P59 kaynak/sonuç/makbuzları korundu.

P60 sözleşmesi:
`ba5d87908730add371e1ca4185abcca5a6eea47b1fc28bfe49708ab15794974d`.
Kaynak: `optimized_p60.py`, `training_controls/architecture_p60`.
Kanıt: `results_architecture_p60`, özellikle `summary.json`,
`transition-differential.json`, `regression`, `release-receipt.json`.

P58 yol haritasındaki sonraki dar adım, sözlük/codec/indeks nesnelerinin
bellek maliyetini ve ortak kayıtların tekrar saklanıp saklanmadığını
ölçmektir. Bu tur RAM azalması göstermedi. Yeni A1 kuralı, kabul kotası
veya geniş bir parametre taraması başlatmak bu sonucun gereği değildir.
