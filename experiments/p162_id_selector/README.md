# P162 — Kök ve ek işlevi ID’leriyle mikro seçici

Kök `BASLAT.cmd` bu pilotu çalıştırır. Mevcut P145 yerel CUDA/Python ortamını kullanır; kurulum, indirme ve ücretli API çağrısı yapmaz. Hazırlıkta yalnız sözdizimi, saf sözleşme/sayaç, dosya yazma ve kaynak özeti denetimleri çalıştırıldı. GPU, model çıkarımı ve eğitim kullanıcı koşusuna bırakıldı.

## Görev ve P21 sınırı

P21 bölümleme, aday üretimi, kök/ek fiziksel temsili, 345.127 ID ve BPE aynen kalır. Bu model yalnız mevcut kanonik adayları puanlar. Yeni ID tablosu modelin iç sözlüğüdür: kök metni → kök ID, kanonik ek işlevi → işlev ID, sözcük türü → tür ID. Fiziksel P21 ID’lerini yeniden numaralandırmaz. `vocabulary.json` eşlemeleri saklar.

Her sözcüğün bütün mevcut adayları kök ID + kök türü + sıralı tam işlev/hedef-tür zinciri + son tür olarak kodlanır. Kök embedding, zincir BiGRU ve aday ortalaması cümle BiGRU’suna gider. Büyük harf/rakam/noktalama biçimi altı kategorilik bir ek girdidir. Cümle bağlamı ile hedef aday eşleştirilip tek puan üretilir. Bayt kodlayıcı, yeni tokenizer ve sonraki-token kaybı yoktur. Komşuların doğru etiketleri veya P21 seçimi girdi değildir.

Seçim hedefi, tüm adaylar üzerinde doğru tam zincirin çapraz entropisidir. P160’taki P21 + sınırlı düzeltme yerine **kapsam içinde bağımsız nöral toplam puan** kullanılır. A2’ye eski yerel puan delili verilir; bağlam bileşeni yeni toplam eksi eski yerel puandır. A2 değişen puan dağılımı için yeniden eğitilir.

İç kök sözlüğü en çok 8.192 TRAIN kökü taşır; padding/UNK ayrı. Parametre sayısı gerçek TRAIN işlev/tür sayısıyla hesaplanır, 200–500 bin aralığı koşuda doğrulanır (P160 işlev/tür sayısıyla formül 284.937 verir; bu koşunun ölçümü değildir). Herhangi bir **hedef adayın** kök/işlev/türü sözlük dışında ise aday silinmez: tüm örnek P21 puanlarına döner. Komşularda bilinmeyen kimlik açık UNK olarak kodlanır; tam zincir sırası korunur. Cümle veya aday sınırı aşılırsa yine tüm örnek geri döner. Bu pilot görülmemiş kökleri ayırt etme başarısı iddia etmez.

## Veri ve “temiz” sözcüğünün kapsamı

Tek mevcut kaynak korpustan en çok 4.096 TRAIN ve 512 doğrulama örneği seçilir. Üç ana görev görünümü `train-root-ids`, `train-root_pos-ids`, `train-affix_chain-ids` olarak ayrı gzip JSONL dosyalarına yazılır. Bunlar bağımsız korpuslar değildir; örnekler eğitimde bir kez kullanılır. `other` varsa ayrıca kaydedilir. Yeni/sentetik veya ajan önerisinden türetilmiş eğitim etiketi yoktur.

Filtreler: eski TRAIN belge planı, EXACT_WORD, ORIGINAL, gold/original_gold/p12_gold eşitliği, kanonik kaynak eşleşmesi, doğru adayın mevcut olması, tekil hedefler, çelişen bağlam/hedeflerin dışlanması, belge/kök çeşitliliği sınırları. P154–P156 inceleme belgeleri ve P161’de şüpheli `yastık` etiketi bulunan **3.158 belgesinin tamamı** yalnız tanı için ayrılır. Eski kaynaklar ve etiketler değiştirilmez.

Bu filtreler **dilsel doğruluk garantisi veya bağımsız insan goldü değildir**. “Temiz TRAIN”, kayıt tutarlılığı denetlenmiş ve bilinen şüpheleri ayrılmış TRAIN anlamındadır. Kaynak hataları hâlâ bulunabilir; sonuçlar kaynak referansıyla uyum olarak raporlanır. Her örnekte kaynak ID, cümle, kanonik adaylar, hedef ve model ID girdileri korunur. `dataset-manifest.json` sayıları ve dışlamaları gösterir. Hiçbir ajan değerlendirmesi sessizce doğru etikete çevrilmez.

Eğitim iç grup 0, doğrulama iç grup 1 belgelerinden gelir. Doğrulama **checkpoint seçiminde kullanılır**, bağımsız değerlendirme değildir. Tanı, A2 fit, A2 eşik ve DEV belgeleri bunlardan ayrıdır. Roller arasındaki gözlenen tam bağlam imzaları ve eski örtüşme listeleri dışlanır; anlamsal yakın kopya denetimi iddiası yoktur. P21 geçmişte özgün TRAIN’i görmüştür; belge ayrımı yeni mikro bileşene aittir. Kapalı TEST ve 84 metin açılmaz.

## Best ve iki durdurma sayacı

Her tamamlanmış epoch sonunda aynı ağırlıklar ve `eval/no_grad` ile bütün seçilmiş TRAIN ve doğrulamanın ortalama, düzenlileştirme cezası içermeyen aday CE kaybı ölçülür. Eğitim sırasında farklı ağırlıklardan toplanan batch kaybı bu oranda kullanılmaz.

- Best ölçütü: doğrulamada tam doğru zincir sayısı; eşitlikte kayıpta en az `0.0001` düşüş.
- Yeni best → `best.pt` kaydedilir, iyileşmeme sayacı **0/9** olur. Aksi halde artar; dokuz ardışık epoch sonunda `best.pt` seçilir.
- Oran `validation_loss / max(train_loss, 1e-8)` olarak hesaplanır. **1,5’in kesin üstü** risk sayılır; eşitlik sayılmaz. Üç ardışık risk epoch’unda yeni best gelse bile durulur. Risk kesilirse yalnız risk sayacı sıfırlanır.
- `safe-best.pt`, oranı ≤1,5 olan epoch’lar arasındaki en iyi kayıttır. Joker bunu seçer. Güvenli kayıt hiç oluşmadıysa koşu açıkça hata verir; güvenli model uydurulmaz.
- Süre/epoch bütçesi de bağımsız durdurma sebebidir; bu sınırlarda güvenli best seçilir. Kısmi epoch kullanılmaz. `safe` burada bu deney kuralına uygunluk demektir; gerçek hata/ezber garantisi değildir. Aday sayısı ve örnek zorluğu farkı da kayıp oranını etkileyebilir.

`epochs.json` her epoch’un iki kaybını, oranını, doğruluğunu, 0/9 ve 0/3 sayaçlarını saklar. `training-result.json` tam durma sebebini ve seçilen epoch’u bildirir. Checkpoint geri yüklenince doğrulama ölçümü yeniden üretilir.

## Maliyet ve çıktı

Tek tohum, tek model, en fazla 40 epoch. Önce sekiz ağır TRAIN adımıyla eğitim ve değerlendirme maliyeti ölçülür; profil ağırlıkları/optimizer atılır ve başlangıca dönülür. Muhafazakâr epoch tahminiyle 10 epoch bütçesi dahi sığmıyorsa gerçek eğitim başlamaz. Eğitim+epoch değerlendirmesi bütçesi 600 saniye, tüm koşu 1.200 saniye, GPU ayırma sınırı 4 GiB. Profilden türetilen epoch sınırı ve gerçek maliyet `cost.json` içindedir; sınır erken dolarsa bunu 9/3 tetiklendi diye raporlamaz.

Seçilen checkpoint’ten sonra A2 yalnız bir kez, mevcut sabit CALIB fit/eşik ayrımıyla hazırlanır. Eski P21 frekans tablosu kalibrasyon delili olarak korunur; yeni mikro model girdisi değildir. Yeniden kullanılan DEV’de seçim kazancı/kaybı, doğru/yanlış/belirsiz kabuller, eski doğru kabul kaybı ve kapsam dışı örnekler tam paydada raporlanır. Doğru adayın yokluğu seçici hatası sayılmaz. Kapsam dışında A3 P21 puanını korusa da yeni A2 kabulü değiştirebilir.

Çıktılar: `status.json`, `result.json`, `SONUC.md`, `GUNLUK.log`, `LATEST_RUN.txt`; her koşuda `run.log`, veri/ID dosyaları, epoch ve checkpoint kayıtları, `diagnostics.json`, `comparison.json`, `checks.json`, kaynak/çıktı SHA-256 makbuzları. Windows geçici dosya erişim sorunu için benzersiz geçici dosya ve sınırlı yeniden deneme vardır; ilerleme dosyası hatası eğitimi bozmaz. Model/sonuç yazma hatası gizlenmez.

Başarılı tamamlanan aynı paket tekrar tıklanınca eğitilmez. Hata alan koşu korunur; tekrar başlatmak yeni koşuda yeniden eğitim yapar. Bu sürümde otomatik checkpoint devamı yoktur. `--force` tamamlanmış paketi bilinçli tekrar çalıştırır. `--check` yalnız hızlı saf denetimdir.

P160’ın kök başlatıcısı `previous-root-BASLAT-P160.cmd` içinde baytlarıyla korundu. P160’ın eski hazırlık makbuzundaki kök başlatıcı özeti artık bu arşivle doğrulanır; eski makbuz değiştirilmedi. P21 kararlı seçimi otomatik değiştirilmez.
