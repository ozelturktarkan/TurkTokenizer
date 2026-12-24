# P609 · TürkTokenizer RC2 ile iki BPE karşılaştırması

> P609 yürütülüyor. Bu dizin deney kodunu ve önceden belirlenen yöntemi içerir. Sayısal sonuçlar henüz yayımlanmadı. Aşağıdaki yollar yerel araştırma düzenine aittir.

[BAŞLAT](BASLAT.cmd) · Durum (yerel kayıt) · Sonuç (yerel kayıt)

Windows x64 üzerinde `BASLAT.cmd` dosyasını açın. İnternet veya indirme gerekmez. P200 için projedeki P145 Python ortamını, P129 için V sürücüsündeki eski Qwen GPU ortamını kullanır. İki çalışma sırayla yapılır. Yayımlanmış RC2 Rust ZIP'i, P21 ve bütün tokenizer modelleri sabittir. Dil modeli karşılaştırmaları yerel CUDA ekran kartını kullanır. Kapalı TEST açılmaz.

## Süre, günlük ve kesintiler

- Önce kısa devam tahmini yapılır. Ara sonuç SONUC.md (yerel kayıt) dosyasına yazılır. Soru bölümünde her tohumun eski graph koşusu yaklaşık 84 dakika eğitim ve 4 dakika değerlendirme sürmüştü. Üç tohumun geçmiş toplamı yaklaşık 4 saat 25 dakikadır. Yeni koşuda veri hazırlığı ve sistem yükü süreyi değiştirebilir.
- Tarihli durum bilgisi status.json (yerel kayıt) içinde. Plan özetine göre ayrılan `runs/<plan>/` klasöründe `run.log`, `worker-progress.json`, ara modeller ve ham sonuçlar bulunur. Aynı klasörde son sonuçlar `sonuclar.json` ve `receipt.json` olarak saklanır.
- Eğitim sırasında Ctrl+C’ye bir kez basın ve kayıt mesajını bekleyin. Qwen işçisi her 50 güncellemede ve kontrollü durdurmada ağırlıkları, optimizer ve rastgele sayı durumlarını yazar. Aynı başlatıcı tamamlanan aşamaları denetleyip atlar. Tamamlanmamış kısa model veya değerlendirme o tohum için baştan alınır. Aynı anda ikinci çalıştırma engellenir.
- Yalnızca dosya ve makbuz denetimi için klasörde `BASLAT.cmd --check` kullanılabilir. Bu kip GPU eğitimi veya Rust çıkarımı başlatmaz.

## P129 · Birincil soru

P129’un Qwen3-0.6B-Base için hazırladığı sabit dört seçenekli sorularda RC2 seçimi ve mevcut ilişkileri kullanan sistemin, yalnız Qwen BPE girdisi alan görev eğitimli modele göre dağılım dışı (OOD) doğruluk farkı ölçülür. Pozitif yüzde puan RC2 destekli sistem lehinedir. OOD hesabı yeni sözcük, sıra ve üç cümle bileşimi gruplarına eşit ağırlık verir. IID ayrı raporlanır.

Qwen’in giriş kimlikleri ve P129’un P128 ile çıkardığı ilişkiler korunur. RC2’ye yalnız bağlamın her cümlesi ayrı verilir. P129’un sözcük başına bütün adayların tür ve eklerini birleştirmesi yerine RC2’nin kabul ettiği tek çözümlemenin tür ve ekleri alınır. BPE’ye dönen sözcüklere ek özellik verilmez. TRAIN sözlüğü dışındaki işaretler sayılır ve modele eklenmez. Soru, seçenek, hedef ve üretici rolleri bu özelliğin çıkarımında kullanılmaz. Görünen tüm bağlam sorudan önce hazırdır.

Aynı yerel Qwen tabanı donmuş olarak kullanılır. Üç yeni görev eğitimi 12911, 12923 ve 12937 tohumlarında P129 kodu, q/v LoRA ve ilişki adaptörüyle yapılır. Her birinde 7.200 eğitim sorusu, üç epoch, 1.350 güncelleme, 21.600 örnek gösterimi vardır. Başlangıç ağırlıkları, örnek sırası, kapasite ve adımlar eski makbuzlarla karşılaştırılır. Üç son ağırlık kaydedildikten sonra değerlendirme yapılır. En iyi tohum seçilmez.

Eski plain, graph, morph ve shuffled tahminleri ve eğitim makbuzları doğrulanıp yeniden kullanılır. Sade BPE ana kontroldür. Eski graph farkı değişen morfolojik işaretler için tanısaldır. Diğer iki kontrolün özellikleri de eski aday birleşimine aittir. Bu tasarım tüm yan kolları RC2 özellikleriyle yeniden eğitmez.

4.800 değerlendirme sorusunun 3.600’ü OOD. Eşlenmiş kazanım ve kayıplar aynı soru ve tohumda sayılır. 10.000 yeniden örnekleme bağlam kümeleriyle, OOD grupları içinde, üç tohum sabitken yapılır. Eski üç kontrol için P129’un %98,33 Bonferroni aralığı kullanılır. Eski +10 puan eşiği değiştirilmez. Sade kolun %99,5926 geçmiş doğruluğu bu hedefi zaten erişilemez kılar. Fark, işaret ve belirsizlik ayrıca raporlanır.

## P200 · Token kimliklerinin doğrudan karşılaştırılması

3.072 TRAIN ve 512 DEV başlangıcı P198’den, 512 ayrı HTV-News haberi P200’den alınır. RC2 yalnız metin başlangıcını kodlar. Geri çözüm doğrulanır. Kontrol P200’deki fiziksel P21 düz BPE dizileridir. Qwen BPE ve ayrı P84 karşılaştırma sözlüğü bu ölçüme girmez.

201, 202 ve 203 tohumlarının her biri için P198’in 5.897.552 parametreli ağı iki epoch ve 384 adım eğitilir. P200’den aynı başlangıç, veri sırası ve bütçedeki düz BPE ve P185 kayıtları kullanılır. Her hedef en fazla 16 UTF-8 baytıdır. Önceden belirlenen ana panel 512 haber ve 7.868 hedef baytıdır. Düşük bit/bayt daha iyidir. Göreli kazanç `100 × (BPE − RC2) / BPE` biçimindedir. Pozitif değer RC2 lehinedir. Aralık 4.000 eşlenmiş belge örneklemesiyle hesaplanır. Güvenilir yön için üç tohumun aynı yönde olması ve farkın %95 aralığının sıfırı dışlaması aranır.

P129 ile P200’ün tabanları ve ölçü birimleri farklıdır. Aynı veriler daha önce kullanılmıştır. Sonuçlar bu iki görev için geçerlidir. Genel Türkçe üstünlüğü, bağımsız başarı veya hız ölçümü değildir.
