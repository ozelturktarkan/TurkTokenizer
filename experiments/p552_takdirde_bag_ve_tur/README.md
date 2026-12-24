# P552 · Koşulun bağlandığı eylem, yüklem ve sözcük türü

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Plan](plan.json) · [P551 incelemesi](../p551_sayi_obegi_ve_yuklem/KOSU-INCELEMESI.md)

**BASLAT.cmd** tek yerel CPU koşusu açar. Koşu dizininde run.log ve status.json bulunur. Kapanışta bu klasöre SONUC.md ve BAGLANTILAR.md yazılır. Aynı hazırlıkta ikinci açılışta makbuzla kapanan öneriler yeniden hesaplanmaz.

## 21 koşul, 20 cümle

P547’nin kayıtlı 18 kaybını P551’in üç örneğiyle birlikte incele. Önce seçimleri kapat, sonra dilsel bağ taslağı ve kaynak yollarıyla karşılaştır. Üç ayrı soruya cevap ara.

1. Koşul hangi yerel eylemi sınırlıyor? “Kredi eksik geldiği takdirde üstünü tamamlayabileceklerini de bildirmişler” örneğinde koşul tamamlamaya bağlanıyor.
2. İlgili yargının çekimli yüklemi hangisi? Aynı örnekte dış yüklem “bildirmişler”. “İçin mi?” ile biten soruda açık çekimli yüklem beklenmiyor. Bu sorunun ertelemesi ayrı, yüklem konumu için payda 20. İki koşul aynı cümlede iki ayrı “ulaşması” konumuna ve ortak “anlaşılıyor” yüklemine bağlanıyor.
3. Hedefin ad veya sıfat-fiil türü ve tam çözümleme yolu kaynakla uyumlu mu? Çekimli yüklemi bulmak otomatik olarak hedef türünü belirlemez.

Bağ taslağı (yerel kayıt) 12 doğrudan, sekiz iç içe ve bir eksiltili bağlantı içerir. Kapsamı yoruma açık üç kayıt ayrıca işaretlendi. Tam grubun yanında bunlar dışarıda bırakıldığında oluşan ölçümler de saklanır. Sözdizimsel referans ajan yorumudur. Aynı yüzeyin farklı konumları karıştırılmaz. Kaynak çekiminin adaylar arasında bulunması ayrıca ölçülür. Yüklemde birden çok uygun yol varsa tek morfolojik yol seçilmiş sayılmaz.

## Yöntem ve karşılaştırma

- Tüm konumlarda P551’in kısa araması karşılaştırma olarak kalır. P552 aynı ham bağlam grubunda en çok 32 sağ birime bakar. Sonraki birim yalnız sınır kontrolü içindir. P551’in sayı ve koşul işaretleri korunur. Ek fiilli adlar, iyelikli fiilimsiler, eylem adları, iç virgül, alıntı ve özel adlar arasındaki kısa çizgi ayrıca incelenir. Arama, çekimli adayı cümle veya yargı sınırında arar. İçteki ilk uygun eylemi ayrı kaydeder. Bu sınırlı bir bağlam kuralıdır.
- Koşulda yalnız açık virgül ve aynı yerel ve dış yüklem, ara virgül ve çözülmemiş aday sorunu yokken, rakip kök bulunmazsa ad yoluna geçişi destekler. Diğer koşullarda ilk seçim saklanır. P551’deki diğer kurallar aynıdır.
- 18 ek kaydın hepsi daha önce doğru ad yolundan sıfat-fiile dönmüş örneklerdir. Eski iki adayın fiziksel dizileri aynı. İlk ve son seçim iki ayrı başlangıç olarak P551 ile P552’ye verilir. İlk doğrunun korunması ve eski yanlışın geri kazanılması iki farklı sayıdır. Girdiler adres, belge, yüzey ve başlangıç anahtarlarıyla sınırlı. Seçiciye adres, kaynak etiketi, grup ya da beklenen yüklem verilmez.
- 18 kayıt içinde 16 ranker_fit ve iki fit kaydı var. Geliştirmede kullanılmış, kayıplar üzerinden seçilmiş bu küme genel başarıyı ölçmez. Üç önceki örnek P543 A’nın 146 ayrılmış kontrolü içindedir. Toplam 164 farklı TRAIN konumu vardır.
- P551’in 142 eşleşmesinin aynı tam yolda korunmasını ölç. Dört eski uyuşmazlığı ayrıca raporla. 515 konumluk panelde önce önceki karardan devam et, ayrıca -DIK karşılaştırmasını P185 başlangıcından yeniden kur. Önceki 390 DEV ve 99 P225 web eşleşmesini hem anahtar hem fiziksel kimlik dizisiyle denetle. Doğru adayın bulunmadığı 15 konumu seçici hatası sayma.

## Kayıtlar

Koşu dizinindeki takdirde_21.tsv bağları, aday_izleri.tsv aday ve sınır izlerini, tur_18.tsv iki başlangıcı, kontrol_146.tsv ve ayri_4.tsv kontrolü, panel_515.tsv panel yollarını gösterir. oneriler.json, oneri_makbuzu.json, sonuclar.json ve receipt.json önerileri ve sonuç bütünlüğünü kaydeder. COMPLETE durumuna gelmek eşleşmelerin korunduğu anlamına gelmez. Kayıp varsa sonuçta ayrıca gösterilir.

P21 kararlı sürüm. P185 mevcut A2’siyle deney tabanı. P543 A iç karşılaştırma. Yeniden eğitim, puanlama, kalibrasyon, etiket değişikliği, üretime aktarım ve kapalı TEST kullanımı yok.
