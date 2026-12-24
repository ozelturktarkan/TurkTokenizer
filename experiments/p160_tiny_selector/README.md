# P160 — Küçük cümle ve tam ek zinciri seçicisi

Kullanıcı çalıştırır: proje kökündeki `BASLAT.cmd`. Hazırlıkta eğitim veya çıkarım çalıştırılmaz. İndirme, yeni ortam kurulumu ve ücretli API yok; mevcut P145 CUDA/PyTorch ortamı kullanılır. P159 dosyaları/sonuçları korunur; eski kök başlatıcı `previous-root-BASLAT-P159.cmd` olarak saklanır.

## Açıkça değişen deney tarifi

Bu yeni A3, P153'ün aynısı değildir. P160'a özel iç temsil ve öğrenme hedefi sürümlenmiştir; kaynak etiketleri değiştirilmez. Sözcük ve kök UTF-8 baytları ortak küçük BiLSTM'den, cümle bir BiLSTM'den geçer. Kanonik adayın kök türü, sıralı `(ek işlevi, hedef tür)` olayları ve son türü ayrı kodlanır. Olaylar BiGRU ile okunur; tekrarlar ve sıra korunur. Kök baytlarının tamamı korunur. Yalnız TRAIN fit adaylarından kurulan olay/tür sözlüğü model ağırlıklarıyla taşınır; bu sözlük P21'in fiziksel ID sözlüğü değildir.

Sabit boyutlarla yaklaşık 235–244 bin parametre beklenir; gerçek sayı `cost.json` içinde ölçülür ve 200–500 bin aralığı zorunludur. FP32 ağırlık hesabı çalışma zamanı RAM'i, Python/PyTorch veya P21 sözlüğünün toplam boyutu değildir. Bu pilot CPU dağıtım/INT8/C dışa aktarımı yapmaz; öncelik seçim başarısıdır.

Amaç: `CE(neural,gold) + 0.25 * CE(P21 + 3*tanh(neural/3), gold)`. Böylece P21 doğru bildiğinde de sinir ağı doğrudan aday ayrımını öğrenmeye çalışır. A3 çıktısı P21 toplam/bağlam skoruna sınırlı katkıdır; yerel skor değişmez. Başlangıç katkısı sıfırdır. Yeni aday/çözümleme üretmez. Girdiye gold, kaynak kimliği, belge kimliği veya inceleme kararı verilmez. Özne/nesne için altın etiket veya yardımcı eğitim eklenmez; cümle bağlamı bu etiketleri öğrenmiş olmak anlamına gelmez.

## TRAIN ve belge ayrımı

- Mevcut P21 TRAIN metaverisi ve P15 ham TRAIN dışa aktarımı kullanılır. Kaynak `EXACT_WORD`, kalite `ORIGINAL`, `gold == original_gold == p12_gold`, kaynak çözümlemenin kanonik anahtarı == önbellek hedefi ve doğru adayın bulunması şarttır.
- Bu **kaynak tutarlılığı filtresidir**, bağımsız insan doğrulaması değildir. Eski yanlış etiketlerin tamamını ortadan kaldırdığı iddia edilmez. P23 düzeltmeleri ve ajan taslakları eğitim etiketi olmaz.
- P154 TRAIN incelemeleri, P155 karşı örnekleri ve P156 aday/ilişkili örneklerinin tüm belgeleri ayrı tanı grubudur. Selanikli, BAYATLI, karşıyım ve incelenmiş karşı örnekler eğitime girmez. Şüpheli ve olumlu incelemeler aynı belge dışlama kuralına tabidir.
- Yeni ağ yalnız `inner_group=0` kalan belgelerde eğitilir. `inner_group=1` kalan belgelerden 256 örnek tanı için ayrılır. Eski `-1` dışlanmış satırlar doğrulanıp atlanır. A2 fit, eşik, DEV ve inceleme belgeleri ayrı tutulur. Altı rol arasında aynı gözlenen cümle imzaları çıkarılır; bu anlamsal yakın kopya denetimi değildir.
- Bir TRAIN rolündeki aynı gözlenen bağlam/hedef birimi için çelişen referanslar dışlanır. Kalanlarda sabit tohumlu hash sırası, kök türü/ek zinciri/kök/diğer ayrımıyla dönüşümlü örnekleme ve belge/kök sınırları kullanılır. Eski skorların zaten öğrendiği hatalar peşinde eşik araması yapılmaz.
- En fazla 2.048 farklı TRAIN örneği; belge başına en fazla 64, belge+kök başına 8. Yeterli destek yoksa filtre gevşetilmez. En az 512 örnek ve 16 TRAIN belgesi gerekir; mevcut gerçek sayılar kaydedilir.

Kapalı TEST ve 84 metin okunmaz. P21 zaten tarihsel TRAIN'i görmüştür; iç ayrım sadece yeni sinir ağı için geçerlidir. DEV ve TRAIN tanıları yeniden kullanılan geliştirme/regresyon verisidir, bağımsız doğruluk iddiası değildir. Yeni A2, tarihsel P21 frekanslarını kullanan sabit mevcut tarifle ayrı CALIB belgelerinde eğitilir; bu tarihsel bağımlılık ayrıca korunur.

## Maliyet ve çalışma

Önce TRAIN içinden büyük örneklerde 8 adımlık maliyet ölçümü. Ölçüm güncellemeleri atılır, ilk ağırlıklar/optimizer/tohum sıfırlanır. Son altı adımın en yavaşıyla eğitim süresi hesaplanır; 180 saniyeyi aşarsa eğitim başlamaz. Bu tahmin veri hazırlama, A2 ve DEV süresini içermez.

Tek tohum (160), iki tur, batch 8, en fazla 512 eğitim adımı. Her tur her seçili örneği bir kez görür. Eğitim bölümünün ayrıca 180 saniye sınırı, tüm işçinin **20 dakika sert üst sınırı** vardır. PyTorch ayırıcı bütçesi 4 GiB; CUDA bağlamı/diğer süreçlerin belleği bu sayaç değildir. VRAM doluysa CPU'ya sessiz geçiş yok. Sınır/hata durumunda kayıtlar korunur, otomatik yeniden deneme yok. Tamamlanmış aynı paket yeniden çift tıklamayla eğitilmez. Zorla tekrar yalnız açık `--force` seçeneğidir.

## Ölçümler

Tam DEV üzerinde P21/P160 tam yol seçimi, kazanım/kayıp, doğru/yanlış/belirsiz kabul, eklenen ve kaldırılan yanlış kabul, eski doğru kabul kayıpları ve skoru değişmeyen birimlerin A2 gerilemeleri raporlanır. A1'de doğru adayın eksikliği ayrı sayılır. Model kapsamı dışında kalan birimler paydada kalır; A3 P21 skorunu döndürür, yeni A2 yine uygulanır.

Yeni modele özgü A2 yeniden eğitilir ve tam A1/A3 kimliğine bağlanır. Eski A2'nin yeni A3 ile kullanımı reddedilir. Eşik DEV'den seçilmez ve gevşetilmez. P21 varsayılanı, 345.127 fiziksel ID, sözlük, adaylar, kök/ek temsili, sınırlar ve BPE değişmez.

Ek olarak 256 iç TRAIN tanısı ve ayrılmış inceleme örneklerinde aynı checkpoint'in `full`, komşu sözcük vektörleri sıfır `context_masked`, ek zinciri vektörü sıfır `chain_zero` sonuçları verilir. Bunlar ayrı eğitilmiş ablation veya nedensel kazanç kanıtı değildir; maskeli kollarda A2/kabul iddiası yoktur. Şüpheli referanslı örnekler doğruluk kanıtı sayılmaz.

Kapsam: en fazla 96 sözcük, sözcük/kökte 96 UTF-8 bayt, 48 aday, tam anahtarda 384 bayt ve 32 olay. Kesme, aday eksiltme, bilinmeyen işlevleri tek UNK'e birleştirme yok. Yeni işlev/tür görülürse bütün birim P21'e bırakılır. Aday sırası, tek/batch tutarlılığı, tam zincir gradyanı, checkpoint geri yükleme ve lossless çalışma denetimleri kullanıcı koşusunda yapılır.

## Dosyalar

`GUNLUK.log`, `status.json`, `result.json`, `SONUC.md`: en son durum. `cost.json`: ölçüm tamamlanınca süre/bellek/parametre. `LATEST_RUN.txt`: ayrıntılı `runs/.../run.log` konumu. Her koşu kendi kaynak makbuzunu, veri örneklerini, belge denetimini, ağırlıkları, A2'yi ve sonuç makbuzunu saklar. Başarısız/yarım koşu başarı olarak sunulmaz ve üretime terfi etmez.

Hazırlık denetimi: `BASLAT.cmd --check`; model eğitmez, çıkarım yapmaz, GPU açmaz. Normal çalıştırma: `BASLAT.cmd`. Bittiğinde **P160 bitti** demek yeterli.
