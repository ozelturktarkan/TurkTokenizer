# P417 · Ham metin ve mevcut adaylardan hangi işaretler çıkarılabilir?

[İnceleme](DALLAR.md) · [98 işaretin sözlüğü](ISARETLER.md) · [62 dal](DALLAR.md) · [Yöntem ve sınırlar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Mevcut A3 çağrısında doğrudan okunabilen 3 işaret var.** Aday aramasının tamamlandığını da görebilirsek 6 işaret daha, iki komşunun adayları ve ham aralıkları birlikte sağlanırsa 3 işaret daha tanımlayabiliyoruz. Bu dar ölçütlerle toplam **12 farklı işaret** için otomatik gözlem tarifi var. Bir konumda 12’sinin birden görülmesi beklenmez.

| Sınıf | Farklı işaret | Dallardaki kullanım | Gerekli girdi |
|---|---:|---:|---|
| B · Yüzey | 3 | 7 | Hedefin yazımı |
| A · Hedef adayları | 6 | 9 | Tamamlanmış aramada boş olmayan tüm kanonik yolların ortak özelliği |
| C · Komşu çifti | 3 | 4 | İki tam aday kümesi, aynı grup, sıra ve ham boşluk kontrolü |
| Y · Sözdizimsel bağ | 44 | 68 | Öbek sınırı, görev, baş, uyum veya kapsam çözümü |
| S · Anlam ve gönderge | 42 | 43 | Anlam, eylem çerçevesi, sözlüksel bilgi veya söylem |
| **Toplam** | **98** | **131** | **19 dil ailesinde 62 dal** |

Her işareti doğrulamak için eksik olan bilgiye göre bir kez sınıflandırdık. Birden fazla dal aynı işareti isteyebilir. Y ve S için ham metinden ipucu aranabilir. Mevcut giriş sözleşmesi ve bu taslak o ipuçlarından kesin görev veya anlam üretmiyor.

## Hangi 12 işaret?

| Gözlem | P416 işareti | Sınır |
|---|---|---|
| Son harfler | [İnceleme](DALLAR.md), [İnceleme](DALLAR.md), [İnceleme](DALLAR.md) | “Gece” de **ce** ile biter. Ek sınırı ve görev ayrıca gerekir. |
| Ad yolları | [İnceleme](DALLAR.md), [İnceleme](DALLAR.md), [İnceleme](DALLAR.md) | Yalın ad tabanında açık çekim olaylarına bakılır. Çoğul iyelik, adın çoğulluğunu tek başına göstermez. |
| Fiil yolları | [İnceleme](DALLAR.md), [İnceleme](DALLAR.md), [İnceleme](DALLAR.md) | Bütün yollar aynı doğrudan fiil tabanında ilgili biçimi desteklemeli. Örneğin geniş zaman denetimi K12’deki **-ken** yapısına özgü. |
| Karşıt çift | [İnceleme](DALLAR.md), [İnceleme](DALLAR.md), [İnceleme](DALLAR.md) | “Gelir gelmez” biçimindeki iki tarafta aynı taban ve karşıt geniş zaman aranır. “Gelir” için ad adayı da varsa çift doğrulanmaz. Zaman bağı ayrı kalır. |

[Salt okunur gözlem taslağı](gozlem.py) yalnız bu koşulları tanımlar. B dışındaki gözlemler için mevcut P21 teklif kayıtlarındaki tamamlanma bilgisi gerekir. A3 kendi başına bu bilgiyi almıyor. Çıktı, kaynakta doğru çözümün bulunduğunu garanti etmez.

## Bu gözlemler hangi dalları tamamlar?

**Tek başına hiçbirini.** 18 dalda en az bir B, A veya C işareti kullanılıyor. Kalan 44 dal yalnızca Y veya S istiyor. Tüm biçim koşullarını erişilebilir varsaydığımızda bile aşağıdaki dağılım çıkıyor.

| Eksik koşul | Dal |
|---|---:|
| Yalnız bir sözdizimsel bağ | 9 |
| Yalnız iki sözdizimsel bağ | 17 |
| En az bir anlam veya gönderge koşulu | 36 |
| Ek koşul gerekmiyor | 0 |

Yedi farklı bağ, ilk dokuz dalın eksik koşullarını karşılayabilir.

| Eksik bağ | İlgili dal | Ayrıca gerekli gözlem |
|---|---|---|
| Hedef tamlanan | [İnceleme](DALLAR.md) | Dış hâl yok |
| İlgi bağı hedefte başlıyor | [İnceleme](DALLAR.md) | Ad çoğulu |
| İşlem adı bağı | [İnceleme](DALLAR.md) | Hedef fiilde olumsuzluk |
| Ortak zaman sınırı | [İnceleme](DALLAR.md), [İnceleme](DALLAR.md) | Karşıt çift ve hedefin sırası |
| Eylemler arası bağ | [İnceleme](DALLAR.md) | -maksızın / -meksizin görünümü |
| Eylemin tarzı | [İnceleme](DALLAR.md) | -CA görünümü |
| Nitelik bir ada bağlı | [İnceleme](DALLAR.md), [İnceleme](DALLAR.md) | Sırasıyla -CA görünümü ve gelecek sıfat-fiil biçimi |

Bu hesap P416’nın yazılı koşullarına dayanıyor. Her konumda biçim koşulu ayrıca sağlanmalı. İstenen anahtar bulunmayabilir, birden fazla aday kalabilir veya iki dal çelişebilir. Beş dal yalnız ilişki kaydeder. Buradan doğruluk, çözülen konum sayısı veya bağımsız başarı oranı çıkarılamaz.

## İlk ortak çözüm önerisi

K03–K06 ve K18 için **16 dalda 23 farklı işaret** var. İkisi A, 14’ü Y, 7’si S. Örneğin “Evin o bölümü” ile “O bölümü veya sürücüyü” benzer yazımı paylaşır. İlkinde bir tamlayan aranır. İkincisinde iki öğenin aynı eyleme nesne olarak bağlanması önemlidir. “Tekel’in içki bölümünü” örneğinde iyelik ve belirtme birlikte görülebilir. Bu yüzden iki görevi birbirinin tersi saymıyoruz.

**P418 önerisi** tek bir tamlayan–tamlanan ilişkisini iki yönden incelemek. İlgi eki olasılığını uyumlu iyelik başlarıyla eşleştirip araya giren niteleyicileri, iç içe öbekleri ve eşgüdümü hesaba katalım. Bu ilişkiden [İnceleme](DALLAR.md), [İnceleme](DALLAR.md), [İnceleme](DALLAR.md) ve [İnceleme](DALLAR.md) işaretlerini türetmeyi inceleyebiliriz. Aynı bağın yönleri tek kanıt sayılmalı.

Bu dört işaret [İnceleme](DALLAR.md) ve [İnceleme](DALLAR.md) için gereken bağlamı, ilgili aday koşulları da sağlanırsa K04.2 ve K05.4’ün eksik bağını karşılayabilir. Nesne görevi, yerel fiilin geçişliliği ve örtük bütünün kimliği ayrıca incelenmeli. Birden çok baş olasıysa ilişki belirsiz kalır.

## Kapsam

P416’daki 1.315 kartın ortak kuralları üzerinden statik inceleme yapıldı. [Üç yazım önerisi ve 52 eski aday eksikliği](../p416_ortak_morfolojik_kurallar_archive/KONTROLLER.md) ayrı kaldı. Önceki inceleme kuyruğu kapalı. Yeni sözcük kuyruğu açılmadı. Bu ajan taslağı üzerinde çıkarım veya seçim deneyi çalıştırılmadı. P21, A3, A2, etiketler ve modeller değişmedi. Eğitim ve kapalı TEST kullanımı yok.
