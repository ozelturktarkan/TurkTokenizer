# P49 — Kaynak teslimi ve morfoloji hazırlığı

Kaynak toplama 84/84 olarak tamamlanmış durumda. Kullanıcının son çıktıların sorunsuz göründüğüne ilişkin geri bildirimi kaydedildi. P48’in 84 ham metni, sırası ve kaynak seçimi korunur. Bu aşama kaynak arama veya yeni model deneyi değildir.

## Mevcut teslim durumu

`V:/TurkTokenizer/reviewer-A/inceleme.json` ve `reviewer-B/inceleme.json` okundu. İkisi de özgün P42 boş şablonuyla bayt düzeyinde aynıdır; 84 kaynak kararı `pending`, kişisel alanlar boş ve morfoloji başlatılmamış. Daha önce sunulan hata raporları ayrı kanıtlardır; bu dosyalara tamamlanmış kaynak teslimi veya bağımsız morfoloji etiketi olarak aktarılmadı. Dış dosyalar değiştirilmedi.

Kullanıcıya kaynak kullanım kapsamı, eski kullanım bilgisi ve incelemecilerin model/diğer notlara maruziyeti soruldu. Gelen “tamam dostum son haliyle verdiğin çıktılarda bir sorun göremedik” yanıtı, son materyalde sorun bildirilmediği şeklinde kaydedildi. Bu ifade ayrı ayrı sorulan kişisel/kullanım/maruziyet değerlerini belirtmiyor. Bilinmeyen alanlar otomatik `false` veya `true` yapılmadı.

## Hazırlanan araç

`training_controls.architecture_p49.intake`, P48 paket hash’i, toplu metin hash’i ve bütün belge kimliği/hash sırasına bağlı kısa kaynak kararını alır. İncelemeci ortak alanları bir kez doldurabilir; belgeye özel istisnalar ortak kararı değiştirir. Boş şablon hiçbir kaynağı kabul etmez. Kaynak kararları değişmeyen P48 şablonuna açılıp mevcut P43 denetleyicisiyle kontrol edilir.

Kullanım kapsamı açık bırakılmış 21 belge için kanıt ayrı tutulur: 15 Pardus, 3 Ask LibreOffice ve 3 Scratch. Kaynak bağlantıları ve mevcut kullanım notları `document-use-review.json` içindedir. Bu liste yeni kusur bulunduğu anlamına gelmez; P48’de açık olan alanları görünür kılar. Genel bir lisans cümlesi bütün belgelerin bireysel kullanım kanıtı yerine doldurulamaz.

İki teslim birlikte kontrol edildiğinde kabul, ret, bekleyen ve uyuşmazlık ayrı sayılır. İki farklı atanmış incelemecinin geçerli kaynak teslimi olmadan ham küme kilidine hazır sonucu verilmez. Araç, beyanların hukuki veya tarihsel doğruluğunu kanıtlamaz; model çıkarımı başlatmaz. Her iki tarafın açık kabulü bile morfolojik gold değildir.

## Morfolojiye hazırlık

Her kişi için ayrı 84 metinlik `morfoloji-hazirlik.json` hazırlandı. Metin, belge kimliği, sıra, ana alan ve gerekli kaynak bağlamı var; birim, kök, ek, çözüm, aday, puan ve ID önerisi yok. Bir incelemecinin cevapları diğerine kopyalanmadı. Kişisel etiketleme yöntemi alanları boş; paket `prepared_not_activated` durumunda. Kaynak kararları ve nihai ham küme kilidi tamamlanınca etkinleştirilecek.

Bu paketler etiketleme işini yapılmış saymaz: üretilen insan gold birimi 0, başlayan morfoloji incelemesi 0. Kullanıcıya verilen iki P49 hazırlık ZIP’i kısa kaynak formu, boş morfoloji çalışma dosyası, belge kullanım listesi ve yönerge içerir. Güncel metin okuyucuları P48’dedir; aynı okuyucular yeniden çoğaltılmadı.

8 kontrol geçti: boş formun kabul üretmemesi; eski/yanlış hash’in reddi; eksik kişisel beyanla kabulün reddi; belgeye özel kullanım kanıtı; istisnanın ortak kabulle ezilmemesi; kalite engelinin korunması; aynı kişinin iki teslim olarak sayılmaması; gerçek 84 metnin ve boş etiket alanlarının korunması. Testlerdeki kişiler ve beyanlar sentetiktir, gerçek kaynak kabulü oluşturmaz.

Sıradaki iş yeni boş paket üretmek değil, açık kaynak kullanım kanıtlarını ve gerçek kişisel beyanları tamamlamaktır. Ardından nihai ham küme kilidi ve iki ayrı morfoloji çalışması gelir. P21/A1/A3/A2 eşikleri, ID’ler, sözlük ve BPE sabittir; eğitim, model çıkarımı veya kapalı TEST erişimi yapılmadı.
