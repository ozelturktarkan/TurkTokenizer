# P439 · Kişi uyumunun etkisi

18 Aralık 2026 · Koşu (yerel kayıt) · Karşılaştırma (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**“Benim suç duyurum” örneğinde beklenen tek çift korundu.** Sol uçta ilgi hâlli `ben` zamiri, sağ uçta `duyuru` adı ve birinci tekil iyelik var. İki aday da P21’de zaten vardı. K04.2’nin kişi kısıtı bu çifti eliyordu.

## TRAIN’de hangi kayıplar giderildi?

18.376 kayıtlı bağın 3.532’si karşılaştırmaya açıktı. K04.2 bu bağların 184’ünde etkinleşti. Bunlar içerik ve konumla tekilleştirildiğinde 183 bağ ediyor. 177’sinde her iki kaynak anahtarı da adaylarda mevcuttu. Bunların 161’inde iki anahtar daha önceki uyumlu çiftler arasında birlikte bulunuyordu.

| K04.2 etkin ve kaynak çifti önceki adımda mevcut | Önce | Sonra |
|---|---:|---:|
| Birinci tekil | 0/9 | 8/9 |
| İkinci tekil | 0/2 | 2/2 |
| Üçüncü tekil | 150/150 | 150/150 |
| Toplam | 150/161 | 160/161 |

Bu kesitte çoğul iyelikli karşılaştırılabilir kaynak çifti yok. Tasarımda “Bizim suç duyurumuz” ve “Sizin suç duyurunuz” için istenen çiftler iki kolda da kaldı. Başlarda fiil rakipleri olduğu için K04.2 etkinleşmedi. Bu örnekler yeni çoğul izninin etkisini ölçmüyor.

**On ayrı bağın her birinde kaynakla eşleşen tek çift geri geldi.** Aşağıdaki satırlar TRAIN izinde (yerel kayıt) bulunabilir. Hepsi önceden varsayım durumundaydı.

| Kişi | Tamlayan ve baş | Cümle kimlikleri |
|---|---|---|
| 1. tekil | Benim → teorim | 1.1.252 |
| 1. tekil | benim → annem | 1.9.70 |
| 1. tekil | benim → oğlum | 1.15.630, 3.138.30 |
| 1. tekil | benim → korkum | 3.133.34, 3.133.37 |
| 1. tekil | Benim → makinem | 3.198.51 |
| 1. tekil | benim → maskem | 3.294.49 |
| 2. tekil | Senin → annen | 1.9.196 |
| 2. tekil | Senin → kafan | 3.79.52 |

Önceden korunan hiçbir kaynak çifti kaybolmadı. Kaynaktan farklı yeni çift eklenmedi. P419 RF’deki 22 eski baş tercihi korundu. Genel karşılaştırmada uyumlu 2.779 kaynak çiftinin 2.768’i korunurken bu sayı 2.778’e çıktı. 625 bağda iki kaynak anahtarı mevcutken aynı uyumlu çiftte yer almıyordu. Başka 117 bağda en az bir kaynak yolu eksikti ve 11 bağ karşılaştırılamadı. K04.2 bu grupları çözmüyor.

## Kalan tek K04.2 kaybı

`1.2.401/8 → 1.2.401/9` · “benim Zina’m gibi güzel”

Kaynak defterinde (yerel kayıt) “Zina’m” için tek aday var. Bu aday `zina / PROPN / POSS_1_SING / PROPN` ve kaynakla aynı. İlgi hâlindeki zamirle çift de kurulmuş. [P439 kişi koşulu](kisi.py) başın ilk ve son türünde yalnız `NOUN` kabul ettiği için özel ad dışarıda kalmış. Bu kayıt aday eksikliği sayılmaz.

## Üç eski yanlış bağ riski

44 tasarım metninde (yerel kayıt) 45 ilişki incelendi. 20 olumlu ilişkide korunan çift sayısı 17’den 18’e yükseldi. Bunların 12’sinde tek çift, altısında rakipler var. “Evin kapısı” önceki bağ kararında ertelendi. “Benim → bulunmamı” kapsam engelinde kaldı.

25 olumsuz kontroldeki üç risk iki kolda da aynı. “Benim / Senin / Bizim suç duyurusu” örneklerinde sol sözcüğün `ben`, `se` veya `biz` ad okuması üçüncü tekil iyelikle eşleşiyor. “Senin” için iki ad yolu olduğundan toplam dört rakip çift var. Yeni zamir izni bu çiftleri üretmedi. Bir adayı korumak veya tek çift bırakmak otomatik kabul garantisi vermez.

Doğal metinde benzer bir durum `3.92.46` cümlesinde görülüyor. “Benim Türkiye Büyükelçisi olarak duyduğum lafları…” içinde kaynak “Benim” sözcüğünü zamir olarak kaydetmiş. Açık kalan yakın bağ ise onu ad olarak “Büyükelçisi” ile eşleştiriyor. P424 kaydında (yerel kayıt) “duyduğum”a uzanan bağ kapalı. Burada uzak fiilimsiyle kurulan ilişki, incelemeye değer bir dilbilgisel yorum.

## Karar ve sıradaki denetim

K04.2 için tekil kişi kapsamını genişletme önerisini koruyalım. Dal kısmen doğrulandı. Çoğul iyelik ve özel adlar açık kalıyor. Bu karşılaştırma geliştirme verisinde aday korumayı ölçtü. P21, üretim seçimi, eğitim ve kalibrasyon değişmedi. Kapalı TEST kullanılmadı.

P440’ta açık zamirle kişi uyumu olan özel ad başlarını “benim Zina’m” üzerinden sınayalım. K04.2 öncesinde özel ad adayı görülen beş bağda yedi çift var. “BM’si” ve “Nadya’sı” üçüncü kişi kontrolleri. “Cumhurbaşkanı” için kaynak türü ortak ad. “Soyadı” için kaynak kökü adaylarda eksik. Bunları ayrı tutalım. Çoğul izni doğrudan sınamak için K04.2’nin gerçekten etkinleştiği olumlu ve uyumsuz örnekler ekleyelim. Ad ve zamir rekabeti ile uzak fiilimsi sorununu ayrıca ölçelim.

[Koşu denetimi](kosu_denetimi.py) ve altı çıktının özeti doğrulandı. Başarısız ilk denemeden korunan 44 tasarım kaydının dosya özeti aynı. Koşu yeniden başlatılmadı.
