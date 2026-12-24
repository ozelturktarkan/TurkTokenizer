# P168 — Açık isim sıralamalarında ADJ müdahalesine dar engel

Hazırlandı; pilot henüz çalıştırılmadı. Bu klasördeki **BASLAT.cmd** veya proje kökündeki **BASLAT-P168.cmd** dosyasını kullanıcı çalıştırır. Eski kök BASLAT.cmd önceki makbuzlarda sabittir ve P162'ye gider; korunmuştur.

## Sabit hipotez

P166'nın iki adaylı eksiz ADJ–NOUN yerel-puan müdahalesi temel alınır. Önce o müdahalenin koşulları sağlanmalıdır. Ardından hedef, kısa bir `X, Y ... ve Z gibi BAŞ` örnekleme sıralamasının tek sözcüklü ögelerinden biriyse ve aşağıdaki aday kanıtları varsa müdahale engellenir:

- Virgül, son bağlaç **ve**, **gibi** ve onu izleyen tek sözcüklü baş; hedef dahil 3–6 ögelik yerel parça.
- Her ögede P21'in eksiz, kökü ve son türü NOUN olan mevcut bir adayı bulunmalı. Aday araması tamamlanmış olmalı.
- Hedef dışındaki en az iki farklı yüzey biçiminde bütün adaylar eksiz NOUN olmalı. Tek aynı sözcüğün tekrarı iki ayrı destek sayılmaz. Diğer ögelerde ADJ–NOUN belirsizliği bulunabilir.
- Gibi'den sonraki başın bütün adayları NOUN ile bitmeli; en az bir NOUN köklü analizinde NUMBER_PL bulunmalı. Türetim alternatifleri yasaklanmaz; baştan tek doğru yol seçilmez.

Hedefte yeni bir NOUN adayı üretmek veya sözlük/ID değiştirmek yerine **P21'in mevcut tam puan vektörü aynen korunur**. Koşullar eksikse P166 davranışı sürer. Sözcük/kök beyaz listesi, tilki adına özel istisna, kayıt kimliği, etiket, seçilmiş komşu analizi veya cümlenin doğru çözümü kullanılmaz. Ham yazı ve cümle sınırları değiştirilmez; yalnız `ve/gibi` tanımada Türkçe küçük harf eşlemesi kullanılır.

Tilki örneğinin mevcut aday kayıtlarında yengeç ve kuş yalnız NOUN desteği sağlar; kurt ADJ/NOUN belirsizdir. Hayvanlara'nın bütün mevcut analizleri NOUN ile biter ve çoğul NOUN analizi vardır. Pilot bu yapıyı geneller; bütün virgüllü dizileri isim saymaz. Kural metinsel örnekleme yapısı ve aday kanıtına dayanan bir hipotezdir, genel sözdizim çözümleyicisi değildir. Sıfat sıralamaları, eksik adaylar, tek destek, tekil/uygunsuz baş ve yapısız bağlamlar yapay sözleşme kontrollerinde engeli tetiklememelidir.

## A2 ve koruma

A3 kapsamı değiştiği için yeni `P168:` A3 kimliği üretilir ve **ona özel tek A2 eğitim/kalibrasyon hattı** mevcut sabit CALIB fit/threshold belgelerinde çalışır. Nöral eğitim yoktur. Eski P166 A2 veya P21 A2 yeni A3'e doğrudan bağlanamaz.

P167 kapsam koruması sürer: bütün puanlar ve karar kanıtı P21 ile aynıysa donmuş P21 kapısı; değişmişse yeni P168 kapısı kullanılır. İsim engeli başarılı olduğunda NOUN'un P21 puanları ve P21 kabul kararı geri gelir. Tam puan/karar eşitliği işlem içi kanıtla doğrulanır; dosyadaki bir boolean bayrağa göre karar verilmez. A2 yalnız kabul/red verir, seçilen fiziksel yolu değiştirmez. Eksik/bozulmuş kanıt ve ortak güvenlik retleri korunur.

## Kullanıcının çalıştıracağı ölçüm

- CPU, tek sabit kural, tek yeni A2; indirme/API/GPU veya yapay süre sınırı yok. İlk kısa puanlama ilerlemesi günlükte görünür; maliyet kapısı nedeniyle koşu kesilmez.
- Aynı 27.336 CALIB ve 23.119 DEV birimi, aynı belge ayrımı ve bloke edilmiş bağlamların korunmuş nüfusu. Etiket veya örnek değiştirilmez. P166/P167 çıktıları ve P21 dosyaları hash ile doğrulanır.
- P166 müdahalesinin zorunlu koşulları bulunmayan diğer kararlar kanıtlanmış kimlikle önbellekten alınır. Olası müdahaleler ve kontroller gerçek dondurulmuş adaylarla yeniden puanlanır. Yalnız yapısal eşleşmelerin ihtiyaç duyduğu komşu adayları yüklenir; sıralama için komşu model çalıştırılmaz.
- **Tilki** CALIB hedefinde NOUN seçimi ve kabulü; **59 ADJ + 45 NOUN** kontrolünde tek tek yol/kabul korunması; **iki radikal** için doğru seçim/kabul ayrı raporlanır. P167'nin geri kazandığı altı A2 kabulü de korunma kontrolündedir.
- Çekirdek ×2, lirik ve hasıl belirsiz/referans şüpheli kayıtlar olarak ayrı tutulur; bunları düzeltmiş gibi sayılmaz. Mevcut etiketler veya diğer köklerin türü otomatik değiştirilmez.
- Tam CALIB/DEV karşılaştırması, ek yanlış kabul, kayıp doğru kabul ve bütün engel tetiklenmeleri kaydedilir. `P167-to-P168-changes.json` yol değişimini A2 kabul değişiminden ayırır. Yeni A2 radikal kabulünü kaybederse rapor bunu açıkça gösterir; hedefi tutturmak için DEV'de eşik ayarlanmaz.
- Canlı adaptör/kanıt eşitliği, eski A2 eşleşmelerini reddetme ve kayıpsız URL/e-posta/yeni satır kontrolleri bulunur. Koruma testleri başarılı olsun diye sonuçlar filtrelenmez. COMPLETE teknik tamamlanmadır; hedef veya kontrol kaybı varsa sonuçta işaretlenir.

**Değerlendirme sınırı:** tilki, CALIB threshold bölümünde önceden incelenmiş bir tasarım örneğidir. Aynı CALIB/DEV tekrar kullanılan geliştirme verisidir; bu koşu bağımsız test veya temiz kalibrasyon güvencesi değildir. Gözlenen hedef düzeltmesi genelleme kanıtı sayılmaz. Kapalı TEST ve 84 metin açılmaz; ajan incelemesi altın etikete dönüştürülmez. Kararlı sürüme otomatik geçiş yoktur.

## Dosyalar

`status.json`, `GUNLUK.log`, `LATEST_RUN.txt` ve koşunun `run.log` dosyası ilerlemeyi; `SONUC.md`/`result.json` özeti tutar. Windows durum yazımı mevcut benzersiz geçici dosya/tekrar mekanizmasını kullanır. Tamamlanmış koşu otomatik yeniden başlamaz; aynı anda ikinci süreç engellenir. Kesinti sonrası kalan RUNNING.lock dosyası, çalışan süreç kontrol edilmeden silinmemelidir.

Koşuda `admission-model.json`, `admission-routing.json`, `calibration-support.json`, CALIB/DEV karşılaştırma ve kabul dosyaları, `dev-controls.json`, `calib-controls.json`, tam puan dökümleri, **guard-activations.json**, `P167-to-P168-changes.json`, `live-proof-checks.json`, `split-audit.json`, `cost.json` ve `receipt.json` yazılır.

`BASLAT-P168.cmd --check` yalnız AST/hash ve yapay bağlam/aday/kanıt kontrolleridir; korpus puanlamaz, model veya eğitim çalıştırmaz. Hazırlıkta bu denetim yapılır; asıl pilot kullanıcıya bırakılır.
