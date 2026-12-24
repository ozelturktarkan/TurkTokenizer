# P264 · Aynı sözcük ne zaman başka bir görev üstleniyor?

15 Aralık 2026 · Doğal örnekler (yerel kayıt) · [20 karşılaştırma](KARSITLIKLAR.md) · [Aday yolları](YOLLAR.md) · [Sayım](summary.json) · [Makbuz](receipt.json)

**İç A3’ün eğitiminde “konuşmadan” dört kez zarf-fiil, “değişmeden” dört kez adlaşma ve ayrılma hedefi olmuş.** Her iki yazılışta da aynı adaylar farklı anlam ilişkilerinde kullanılıyor. Bu iki küçük grupta, bağlam değişince hedefin de değişeceğini öğretecek karşıt etiketler yok.

## En güçlü iki karşılaştırma

| Doğal TRAIN bağlamı | Eğitim hedefi | Bağlama ilişkin ajan yorumu |
|---|---|---|
| Yolda hiç **konuşmadan** … yürürdü | Zarf-fiil | Yürürken konuşmuyor. |
| bu **konuşmadan** ders alacaklarına | Zarf-fiil | Belirli bir konuşma dersin kaynağı. |
| toplantıda yaptığı **konuşmadan** ötürü | Zarf-fiil | “Yaptığı” ve “ötürü” gerçekleşmiş bir olayı neden olarak gösteriyor. |
| iletinin özellikleri **değişmeden** kalır | Adlaşma ve ayrılma | Özellikler olduğu gibi kalıyor. |
| gelişme ve **değişmeden** kaynaklandığını | Adlaşma ve ayrılma | Değişme, gelişmeyle birlikte bir neden olarak gösteriliyor. |

**Konuşmadan** için üç yol da var. “Konuş + madan” yapılmayan eylemi, “konuş + ma + dan” adlaşmış eylemden ayrılmayı, “konuşma + dan” doğrudan addan ayrılmayı temsil ediyor. İkinci ve üçüncü örneklerde ad işlevi güçlü. İki ad yolu arasındaki kök kararı açık kaldı. Dördüncü doğal örnek “konuşmadan önce gülerdi” zaman grubunda.

**Değişmeden** daha yalın bir karşılaştırma sunuyor. Doğrudan “değişme” adı adayı bulunmuyor. Hem durumun korunduğu hem değişmenin neden olduğu cümlede aynı iki fiil yolu mevcut. Bu yüzden önce bu grupta kökü sabit tutarak işlev ayrımını inceleyebiliriz.

## Dört odak yazılış

| Biçim | TRAIN | Eğitim hedefi | Eylem yok veya koşul | Ad işlevi | Açık bırakılan |
|---|---:|---|---:|---:|---:|
| konuşmadan | 4 | 4 zarf-fiil | 1 | 2 | 1 zaman |
| ödemeden | 1 | 1 adlaşma | 1 | 0 | 0 |
| edilmeden | 2 | 2 adlaşma | 1 | 0 | 1 kalıp |
| yapmadan | 9 | 9 adlaşma | 6 | 0 | 2 zaman, 1 çift okuma |
| **Toplam** | **16** | **4 zarf-fiil, 12 adlaşma** | **9** | **2** | **5** |

Son üç sütun benim okuma taslağım. 11 belgedeki 16 konumun **10’u yeniden incelemeye değer**. İkisinde kaynak zarf-fiil seçmiş, ad işlevi güçlü. Sekizinde kaynak adlaşma seçmiş, eylemin yapılmaması veya koşul anlamı güçlü. Bir konumda işlev ve kaynak uyumlu. Beşini karara bağlamadım. Bu dağılım bir model hata oranı veya doğrulanmış etiket düzeltmesi vermiyor.

Yedi ek karşılaştırma konumunu bu 16’ya katmadım. “Değişmeden” grubunun yanında “bir iki dalaşmadan sonra” ve “işittiği paylamadan sonra” örnekleri, adı nitelenen veya sayılan gerçekleşmiş olayları gösteriyor. “Firmadan” doğrudan ad çekimi. Tek adayı olduğu için A3 seçim eğitiminde satırı yok.

## Önerilen karar sırası

1. **Önce adayları ayır.** “Firma + dan” gibi tek ad yolunu doğrudan kaydet. Fiil yollarında kökü, türü ve önceki ekleri koru. Örneğin “edilmeden”de iki yol da et fiili ve edilgenlikle başlıyor.
2. **İlişkiyi saptamaya çalış.** Yan eylem yapılmaksızın ana eylem gerçekleşebiliyor mu? Yoksa yüklem ya da “ötürü” gibi bir sözcük, “neyden?” sorusuna yanıt veren bir olaya mı bağlanıyor? Belirleyiciyi, nesneyi, nitelemeyi ve yüklemi birlikte oku.
3. **Zamanı ayrı kaydet.** “Önce” açık bir sınır verebilir. Araya “iki gün” gibi bir ölçü girebilir. “Henüz” ve “çoktan” birlikte örtük zaman okumasını destekleyebilir. Bunlar tek başlarına tam morfolojik yol seçtirmez. “Bir iki dalaşmadan sonra” örneğinde zamanla birlikte sayılabilen bir ad da var.
4. **Ad işlevi ile kök seçimini ayır.** Doğrudan ad ve fiilden adlaşma birlikte mümkünse ikisini de sakla. Eksik ad yolunu zorla başka bir köke bağlama. “Ayırt edilmeden” gibi kalıplarda ve “konutu yapmadan satmak” gibi birden fazla okumaya açık örneklerde kesin etiketi ertele.

Bu sıra bir inceleme taslağıdır. P21’e kural eklenmedi.

### “Ödemeden” için iki ayrı soru

D05’te “herhangi bir ücret ödemeden” için **öde + meden** adayı var. Eğitim hedefi **öde + me + den**. Burada incelenecek konu iki mevcut aday arasındaki tercih.

Y06 için yazdığım “Banka son ödemeden komisyon kesti” cümlesinde ödeme işlemi veya tutarı kastediliyor. D05’in P15 aday listesinde **ödeme + den** de bulunuyor. Aynı yazılışın P21 arşivinde bu doğrudan ad yolu yok. Bu durum, Y06 için seçici hatası veya D05 için eksik zarf-fiil olarak sayılmadı.

## Kapsam ve kayıtlar

- Doğal arşiv (yerel kayıt) P21’in iç eğitim belgelerinde dört odak ve dört kontrol yazılışını kapsıyor. P263’ün TRAIN kesitinden 18 kayıt alındı. Aynı kaynaklardan iki “konuşmadan” ve üç “değişmeden” eklendi. Böylece 15 belgede 23 ayrı cümle var. P263’ün kuşkulu iç değerlendirme konumları bu sayımın dışında.
- Kaynak ve yorum ayrımı (yerel kayıt) her konumun ilk etiketini, yolunu ve ajan gerekçesini ayrı tutuyor. P15’te 23 kaydın ilk ve mevcut etiketi aynı. P21’in doğal seçim eğitimine giren 22 konumda belge grubu, tam aday kümesi, eğitim maskesi ve olumlu anahtar doğrulandı. [P263](../p263_madan_train_review/SONUC.md) sonuçları korunuyor.
- 12 ajan cümlesi (yerel kayıt) doğal örneklere eklenmedi. “Ödemeden”, “edilmeden” ve “yapmadan” için bu kesitte açık bir doğal adlaşma karşılığı yok. Özellikle Y07 ve Y10’da doğallık veya anlam belirsizliği var. Çiftlerin (yerel kayıt) dokuzunda iki taraf da doğal, beşinde bir taraf yazılmış, altısında iki taraf da yazılmış. Aynı örnek birden çok çiftte geçebilir. Çift sayısı bağımsız örnek sayısı vermez.
- P262 konumları (yerel kayıt) yalnız geliştirme ve regresyon için ayrı bağlantılarda tutuldu. P264’ün doğal cümleleriyle P262’nin 49 konumu arasında ortak belge veya normalleştirilmiş tam cümle yok. Yazılmış cümlelerle iki kesit arasında da tam cümle eşleşmesi yok. Bu kontrol yalnız belirtilen kayıtları kapsar.
- Hiçbir cümle yeniden puanlanmadı. Eğitim, eşik seçimi veya bağımsız başarı ölçümü yapılmadı. Kaynak etiketleri, P21 ve üretim seçimi değişmedi. Kapalı TEST açılmadı.

## P265 önerisi

Bu ayrımı başka fiillerde kontrol edelim. Önce yalnız TRAIN’de aynı yazılış ve aynı aday kümesiyle hem yapılmayan eylem hem ad işlevi gösterebilen doğal çiftleri arayalım. İlk okuma sırasında kaynak etiketini gizleyelim. Sonra arşivdeki eğitim hedefiyle karşılaştıralım. “Konuşmadan” ve “değişmeden” ölçütü hazırlamakta kullanıldığı için yeni tanık sayılmasın.
