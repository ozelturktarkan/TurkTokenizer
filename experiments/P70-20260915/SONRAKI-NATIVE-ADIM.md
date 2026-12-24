# 10 MiB hedefi için sonraki yürütme yolu

P70 ölçüm hedefi toplam çalışan süreç RSS'idir. Yalnız modelin ek yükünü, bir istemciyi veya BPE parçasını ölçmek hedefi karşılamaz. P70 sonuçlarının sayısal özeti kapanışta summary.json dosyasına yazılır.

## Ölçülmüş engel

Bu makinedeki P70 tanı sürecinde Python, NumPy ve ölçüm için kullanılan standart kitaplıklar tokenizer yüklenmeden yaklaşık 30,1 MiB RSS tuttu. Bu evrensel Python alt sınırı değildir. Mevcut çalışma yolunda önbellekleri azaltarak 10 MiB sağlandığı söylenemez.

Büyük nesne grupları özgün yüklemede sağlayıcı/sözlük ve güven kapısı frekanslarıydı. P70 bunları V: üzerindeki doğrulanmış veri dosyasından okuyor. Böylece sonraki bir yürütücünün kullanabileceği, bütün değerleri kontrol edilmiş bir veri sınırı elde edildi; SQLite/pickle dosyası taşınabilir native dağıtım formatı olarak kabul edilmedi.

## İlk native dikey kesit

Bir sonraki ayrı deney, tam bir Türkçe cümlenin bütün yolunu Python veya NumPy çalışan bir alt sürece başvurmadan yürütmelidir. Dil seçimi ve araç zinciri bu deney başlamadan yerel ortamla doğrulanır; burada henüz native motor yazıldığı iddia edilmez.

1. Ham metni ve korunmuş URL/kod/aralık sınırlarını P21 ile aynı tut.
2. Sözlükte aynı kökleri, tohum sırasını, kayıt dizilerini ve arama sınırlarını kullan.
3. Aynı kanonik adayları aynı fiziksel yollarla üret.
4. A3 özelliklerini aynı CRC32 değerleriyle çıkar. float32 ağırlık toplaması NumPy'nin kullandığı sırayla bit düzeyinde eşleşmeli; sıradan float64 toplama veya keyfi float32 toplama eşdeğer sayılmaz.
5. A2 özellikleri, eşikler ve kararlar aynı olmalı; model yeniden eğitilmez.
6. Aynı 345.127 ID evreni, morfolojik kodlama ve byte BPE ile aynı sonucu üret.
7. UTF-8 geri dönüşünü, tam sonuç özetini ve bütün aday/puan izini mühürlü referansla doğrula.

Önce birkaç mevcut regresyon/özel durum üzerinde çalışan bu kesit tamamlanır. Sadece ev sözcüğünü veya seçilmiş bir adayın skorunu hesaplayan bileşen, tam tokenizer olarak sunulmaz. Tam kapsam genişledikçe mevcut 2.084 metin/67.594 aday çağrısının regresyon referansı kullanılabilir; kapalı TEST açılmaz.

## Bellek doğrulaması

- Başlangıç, yükleme, analiz ve uzun akış sonunda süreç RSS'i, özel bellek ve süreç tepe RSS'i kaydedilir.
- Girdi büyüklüğü ve dönen çıktıların belleği açıkça belirtilir; 10 MiB'nin her uzunlukta sınırsız metin için garanti edildiği söylenmez.
- Model verileri veya hesap bir başka süreçte saklanarak hedefin dışında bırakılmaz.
- Dosya sayfaları, disk okuması ve işletim sistemi dosya önbelleği kullanımı açıklanır; yalnız süreç RSS ölçülüyorsa bütün makinenin RAM tasarrufu gibi sunulmaz.
- Çalışma kümesi zorla boşaltılmaz. Dilsel doğruluk, yanlış kabulü gizleyerek veya adayları budayarak korunmuş sayılmaz.

Yeni deneylerin tamamı V:/TurkTokenizer/Deneyler altında kalır. P21 kilidi, P67 paketi, P68/P69/P70 kayıtları korunur.

