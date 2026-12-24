# P269 · “Çözmeden çıkamaz” ile “fazla para harcamadan” arasındaki fark

15 Aralık 2026 · [Altı inceleme kartı](INCELEME.md) · Öneriler (yerel kayıt) · [Özet](summary.json) · [Makbuz](receipt.json)

**Altı TRAIN konumunun beşinde olumsuz zarf-fiil yolunu öneriyorum.** “367 oy bulunmadan” örneğinde koşul anlamı güçlü, ancak iki farklı taban mümkün. Bu konum için tam çözümleme önermedim.

## Olumsuzluğun kapsamı

“Çakışmayı çözmeden listeden çıkamazsınız” cümlesinde çıkarabildiğimiz sonuç, çözüm yoksa çıkışın da mümkün olmadığı. Çakışmanın gerçekten çözüldüğünü veya çözümün tek başına yeterli olduğunu bilmiyoruz.

“Fazla para harcamadan yapabilirsiniz” cümlesi ise küçük bir ödemeyle bağdaşır. “Hiç yağ koymadan” ifadesindeki gibi işlemin bütünüyle atlandığını varsayarsak anlamı daraltırız. **Aynı zarf-fiil çözümlemesi farklı anlam ilişkilerini taşıyabiliyor.**

| Konum | Birlikte okunan öğeler | Öneri | Yorumun sınırı |
|---|---|---|---|
| B27 | Bir söz **söylemeden gitmeyin** | Zarf-fiil | Rica, o söz söylenmeksizin ayrılmayı engellemeye yönelik. “Biraz” hak vermenin derecesiyle ilgili. |
| R023 | 367 oy **bulunmadan** gündeme bile **alınamaz** | Açık | Aktarılan tezde bir ön koşul var. “Destek bulmadı” tezin gördüğü tepkiyi anlatıyor. |
| R128 | Çakışmayı **çözmeden** çıkamaz, yenileyemez veya değişiklik yapamazsınız | Zarf-fiil | Üç işlem için çözüm gerekli. Kutuyu kapatmaya izin veren ilk bölüm ayrı. |
| R068 | **Fazla para harcamadan** yapabilirsiniz | Zarf-fiil | Büyük bir harcama gerekmiyor. Az harcama mümkün. |
| R069 | **Fazla para harcamadan** kolayca yapabilirsiniz | Zarf-fiil | “Kolayca” kontrollerin yapılmasına bağlanıyor. Ücretsiz olma şartı getirmiyor. |
| R110 | Lafı **fazla uzatmadan** paylaşmak istiyorum | Zarf-fiil | Sözün uzunluğu sınırlanıyor. Kısa bir giriş mümkün. |

## Sonraki incelemeler için üç soru

1. **Hangi yüklem hangi eylemi sınırlıyor?** “X olmazsa Y yapılamaz” veya “X olmadan Y yapmayın” anlamı korunuyorsa X bir ön koşul olabilir. Zaman sırası bu koşuldan doğabilir. “Önce” eklenebilmesi tek başına adlaşma kararı vermeye yetmiyor. B10’daki “dönüştürmeden etkilenmez” örneğinde ise “neyden etkilenmez?” sorusunun yanıtı bir işlem. Olumsuz yüklemi görünce otomatik zarf-fiil seçmemek gerekiyor.
2. **Azı mümkün mü?** R068 ve R069’da “fazla” para miktarını, R110’da uzatma derecesini sınırlıyor. R091’de “hiç yağ” o pişirme adımında yağ eklemeyi bütünüyle dışlıyor. Bir miktar harcamayı veya kısa bir girişi mümkün görmek, bunların gerçekleştiğini göstermez.
3. **İşlevi belirlemek tam yolu seçmeye yetiyor mu?** R023’te “oylar mevcut değilse” yorumu `bulun` fiiline, “oylar sağlanmadıysa” yorumu `bul + VOICE_PASS` yoluna uyuyor. İki tabanın da hem adlaşma hem zarf-fiil adayı var. R110’da ise P15’in iki adayı da `uza + VOICE_CAUS` ile başlıyor. Öneride bu tabanı korudum. P21’in sunduğu doğrudan `uzat` köküne geçmedim.

Bu sorular birer inceleme ölçütü. Modele bir kural eklenmedi.

## Tekrar ve konum denetimi

**R068 ve R069** aynı belgenin 5. ve 10. cümleleri. Başlangıçları farklı. “Kontrollerin bir çoğunu fazla para harcamadan” dizisi ve “siz de yapabilirsiniz” sonu ortak. İkincide araya “kolayca” giriyor. Bağlam imzaları ayrı olsa da iki konumu tek yakın tekrar grubunda tuttum. Beş öneri dört ayrı belgeden geliyor.

**R022 ve R128** aynı cümlenin 5 ve 10 numaralı sözcükleri. R022’de “herhangi bir eylemde bulunmadan” kutu kapatılabiliyor. R128’de çakışma çözülmedikçe diğer üç işlem engelleniyor. İkisinde de zarf-fiil önerisi var ama biri izin, diğeri zorunluluk bildiriyor. R022’nin kaydı [P268’de](../p268_madan_second_review/SONUC.md) kaldı. Başka bir belgedeki R129’da ise “çözmeden” ile “üretmeden” eleştirilen davranışta atlanan iki işi gösteriyor.

## Kayıt ve sonraki adım

Karşı okumalar (yerel kayıt) kararlardan önce yazıldı. Önceki etiketler biliniyordu. İnceleme verisi (yerel kayıt) altı konumu, ilk notları, gerekçeleri, karşılaştırma için kullanılan dokuz konumu ve örtüşen metni içeriyor. Beş öneride de P15 ve P21’de kayıtlı iki yol mevcut. Kök, tür, kök kimliği, önceki ekler ve yazılış korunarak `VN_MA + CASE_ABL` yerine `CONV_MADAN` önerildi.

[P267’deki dört](../p267_madan_label_draft/SONUC.md) ve P268’deki on bir öneriyle birlikte ilk 50 konumun **20’si için ajan taslağı** var. Kalan 30 konumun 20’sinde anlam, altısında taban veya çatı, ikisinde ortak bağlam, birinde kök, birinde özne sorusu açık. Bu sayılar başarı ölçümü sağlamıyor. İnsan doğrulaması, eğitim, yeni puanlama ve deney yapılmadı. Kaynak etiketleri, P21, A1 sözleşmesi, A2/A3 ve üretim seçimi değişmedi. Kapalı TEST açılmadı.

**P270 için** daha önce ayrılan beş taban ve çatı örneğine bakalım. B35, R046, R099, R123 ve R124’te zarf-fiil seçerken kayıttaki kök ve önceki ekler korunabiliyor mu? R110 ile R023, tabanı koruyabildiğimiz ve açık bıraktığımız iki karşılaştırma örneği.
